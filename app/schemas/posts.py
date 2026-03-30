"""Схемы для представления сырых постов (news:raw) в API."""

from pydantic import BaseModel
from datetime import datetime


class PostsItemOut(BaseModel):
    """Схема одного сырого поста."""
    title: str
    url: str | None = None
    summary: str | None = None
    source: str
    published_at: datetime
