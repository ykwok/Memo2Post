import re
from typing import List
from app.config import get_settings

_settings = get_settings()

# Common Chinese filler words / meaningless interjections
FILLER_WORDS = [
    "嗯", "啊", "哦", "呢", "吧", "嘛", "哈", "哼", "哎", "哎呀",
    "那个", "这个", "就是", "然后", "那么", "所以", "对吧", "是吧",
    "嗯嗯", "啊啊", "哦哦", "对对对", "是是是",
]

FILLER_PATTERN = re.compile(
    r"[\s]*[" + "".join(FILLER_WORDS) + r"]+[\s]*",
    re.IGNORECASE,
)

# Timestamp patterns like [00:12:34] or 00:12:34
TIMESTAMP_PATTERN = re.compile(r"\[?\d{1,2}:\d{2}:\d{2}\]?\s*")

# Repeated punctuation cleanup
REPEAT_PUNCT_PATTERN = re.compile(r"([。，！？、；：])\1+")

# Approximate tokens: 1 Chinese char ≈ 1 token, English word ≈ 1.3 tokens
APPROX_TOKENS_PER_CHAR = 1.0


def estimate_tokens(text: str) -> int:
    return int(len(text) * APPROX_TOKENS_PER_CHAR)


def clean_text(text: str) -> str:
    """Clean transcript text: remove timestamps, fillers, repeated punctuation."""
    # Remove timestamps
    text = TIMESTAMP_PATTERN.sub(" ", text)
    # Remove filler words (simple regex-based)
    for filler in FILLER_WORDS:
        text = re.sub(rf"\b{filler}\b", "", text)
    # Collapse multiple spaces
    text = re.sub(r"\s+", " ", text)
    # Remove repeated punctuation
    text = REPEAT_PUNCT_PATTERN.sub(r"\1", text)
    return text.strip()


def sliding_window_split(text: str, max_tokens: int = None, overlap: int = None) -> List[str]:
    """Split long text into overlapping chunks."""
    max_tokens = max_tokens or _settings.MAX_TOKEN_LIMIT
    overlap = overlap or _settings.SLIDING_WINDOW_OVERLAP

    max_chars = int(max_tokens / APPROX_TOKENS_PER_CHAR)
    overlap_chars = int(overlap / APPROX_TOKENS_PER_CHAR)

    chunks = []
    start = 0
    text_len = len(text)
    while start < text_len:
        end = start + max_chars
        chunk = text[start:end]
        # Try to break at sentence boundaries
        if end < text_len:
            # Look for sentence-ending punctuation within last 20% of chunk
            search_start = max(start + int(max_chars * 0.8), start + 1)
            search_end = end
            boundary = -1
            for i in range(search_end - 1, search_start - 1, -1):
                if text[i] in "。！？\n":
                    boundary = i + 1
                    break
            if boundary > start:
                chunk = text[start:boundary]
                end = boundary
        chunks.append(chunk.strip())
        start = end - overlap_chars
        if start <= 0 or start >= text_len:
            break
    return chunks


def preprocess_transcript(text: str) -> dict:
    cleaned = clean_text(text)
    tokens = estimate_tokens(cleaned)
    chunks = sliding_window_split(cleaned) if tokens > _settings.MAX_TOKEN_LIMIT else [cleaned]
    return {
        "cleaned_text": cleaned,
        "token_count": tokens,
        "chunks": chunks,
    }
