"""Pydantic-схемы для работы с ключевыми словами фильтрации."""

from typing import Annotated

from pydantic import BaseModel, Field


class KeywordBase(BaseModel):
    """Базовая схема ключевого слова."""
    keyword: Annotated[str, Field(..., min_length=1, max_length=200)]


class KeywordCreate(KeywordBase):
    """Схема для создания нового ключевого слова."""
    pass


class KeywordUpdate(BaseModel):
    """Схема для частичного обновления ключевого слова."""
    keyword: str | None = Field(None, min_length=1, max_length=200)


class KeywordOut(KeywordBase):
    """Схема ответа при запросе ключевого слова."""
    pass  # временная метка убрана
