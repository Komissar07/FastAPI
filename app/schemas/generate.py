"""Схемы для ручной и итоговой генерации постов (AI)."""

from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    """Входные данные для генерации поста через AI."""
    title: str = Field(..., min_length=5, max_length=300)
    summary: str = Field(..., min_length=10, max_length=2000)


class GenerateResponse(BaseModel):
    """Результат генерации: оригинальный заголовок, новый заголовок и текст поста."""
    original_title: str
    new_title: str
    generated_post: str


class GeneratedPostOut(GenerateResponse):
    """Схема представления сгенерированного поста в API-ответах."""
    key: str = Field(..., description="Redis-ключ записи")
    hash: str = Field(..., description="MD5 хеш оригинала")
    is_published: bool = False
    published_at: str | None = None
