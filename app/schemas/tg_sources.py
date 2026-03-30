"""Pydantic-схемы для представления Telegram-источников."""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field


class TgSourceBase(BaseModel):
    """Базовая схема Telegram-источника (имя канала)."""
    name: Annotated[str, Field(..., min_length=1, max_length=100)]


class TgSourceCreate(TgSourceBase):
    """Схема для создания нового Telegram-источника."""
    pass


class TgSourceUpdate(BaseModel):
    """Схема для частичного обновления Telegram-источника."""
    name: str | None = Field(None, min_length=1, max_length=100)


class TgSourceOut(TgSourceBase):
    """Схема ответа для Telegram-источника с опциональной датой последнего поста."""
    last_post_at: datetime | None = None
