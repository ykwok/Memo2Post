from fastapi import Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.config import get_settings

SettingsDep = Depends(get_settings)
DbDep = Depends(get_db)


def get_pagination_params(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(20, ge=1, le=100, description="Items per page"),
):
    return {"page": page, "per_page": per_page}
