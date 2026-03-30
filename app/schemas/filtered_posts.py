"""Схемы для представления отфильтрованных новостей в API."""

from pydantic import BaseModel, HttpUrl
from datetime import datetime


class NewsItemOut(BaseModel):
    """Схема одного отфильтрованного элемента новости."""
    title: str
    url: HttpUrl | None = None
    summary: str | None = None
    source: str
    published_at: datetime
