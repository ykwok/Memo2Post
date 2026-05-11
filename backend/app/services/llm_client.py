import json
import time
from typing import Any, Dict, List, Optional, Type, TypeVar
from pydantic import BaseModel
from openai import AsyncOpenAI, RateLimitError, APIError
from app.config import get_settings

T = TypeVar("T", bound=BaseModel)

_settings = get_settings()

_client: Optional[AsyncOpenAI] = None


def get_openai_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=_settings.OPENAI_API_KEY)
    return _client


class TokenUsage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class LLMResponse(BaseModel):
    content: str
    usage: TokenUsage
    model: str
    latency_ms: float


async def chat_completion(
    messages: List[Dict[str, str]],
    model: Optional[str] = None,
    temperature: float = 0.7,
    max_retries: int = 3,
    response_format: Optional[Dict[str, Any]] = None,
) -> LLMResponse:
    client = get_openai_client()
    model = model or _settings.OPENAI_MODEL

    last_exception: Optional[Exception] = None
    for attempt in range(max_retries):
        start = time.perf_counter()
        try:
            kwargs = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
            }
            if response_format:
                kwargs["response_format"] = response_format

            resp = await client.chat.completions.create(**kwargs)
            latency_ms = (time.perf_counter() - start) * 1000

            content = resp.choices[0].message.content or ""
            usage = TokenUsage(
                prompt_tokens=resp.usage.prompt_tokens if resp.usage else 0,
                completion_tokens=resp.usage.completion_tokens if resp.usage else 0,
                total_tokens=resp.usage.total_tokens if resp.usage else 0,
            )
            return LLMResponse(
                content=content,
                usage=usage,
                model=model,
                latency_ms=latency_ms,
            )
        except RateLimitError as e:
            last_exception = e
            wait = 2 ** attempt
            time.sleep(wait)
        except APIError as e:
            last_exception = e
            if attempt < max_retries - 1:
                time.sleep(1)
            else:
                raise

    raise last_exception or RuntimeError("LLM request failed after retries")


async def chat_completion_json(
    messages: List[Dict[str, str]],
    model: Optional[str] = None,
    temperature: float = 0.7,
    max_retries: int = 3,
) -> Dict[str, Any]:
    response = await chat_completion(
        messages=messages,
        model=model,
        temperature=temperature,
        max_retries=max_retries,
        response_format={"type": "json_object"},
    )
    try:
        return json.loads(response.content)
    except json.JSONDecodeError as e:
        raise ValueError(f"LLM returned invalid JSON: {e}") from e


async def get_embedding(text: str, model: Optional[str] = None) -> List[float]:
    client = get_openai_client()
    model = model or _settings.OPENAI_EMBEDDING_MODEL
    text = text.replace("\n", " ")
    resp = await client.embeddings.create(input=[text], model=model)
    return resp.data[0].embedding
