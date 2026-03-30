"""Схемы для просмотра истории дедупликации."""

from datetime import datetime

from pydantic import BaseModel


class DupHistoryOut(BaseModel):
    """Схема элемента истории дедупликации."""
    hash: str
    title: str
    summary: str
    source: str
    published_at: datetime
