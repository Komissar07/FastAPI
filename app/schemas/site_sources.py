"""Pydantic-схемы для представления источников сайтов.

Включает базовую модель, схемы для создания/обновления и выводную схему
с полем `last_post_at`.
"""

from datetime import datetime

from typing import Annotated

from pydantic import BaseModel, Field, HttpUrl


class SiteSourceBase(BaseModel):
    """Базовая схема сайта-источника: имя и URL."""
    name: Annotated[str, Field(..., min_length=1, max_length=100)]
    url: HttpUrl = Field(..., max_length=500)


class SiteSourceCreate(SiteSourceBase):
    """Схема для создания нового источника."""
    pass


class SiteSourceUpdate(BaseModel):
    """Схема для обновления полей источника (частичные данные)."""
    name: str | None = Field(None, min_length=1, max_length=100)
    url: HttpUrl | None = Field(None, max_length=500)


class SiteSourceOut(SiteSourceBase):
    """Схема, возвращаемая API при запросе источника.

    Поле `last_post_at` содержит ISO-строку/дату последней известной публикации.
    """
    last_post_at: datetime | None = None
