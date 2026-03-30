"""Схемы для представления отфильтрованных новостей в API."""

from datetime import datetime

from pydantic import BaseModel, HttpUrl


class NewsItemOut(BaseModel):
    """Схема одного отфильтрованного элемента новости."""
    title: str
    url: HttpUrl | None = None
    summary: str | None = None
    source: str
    published_at: datetime
