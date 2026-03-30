"""Схемы для представления сырых постов (news:raw) в API."""

from datetime import datetime

from pydantic import BaseModel


class PostsItemOut(BaseModel):
    """Схема одного сырого поста."""
    title: str
    url: str | None = None
    summary: str | None = None
    source: str
    published_at: datetime
