"""Схемы для просмотра истории дедупликации."""

from pydantic import BaseModel
from datetime import datetime


class DupHistoryOut(BaseModel):
    """Схема элемента истории дедупликации."""
    hash: str
    title: str
    summary: str
    source: str
    published_at: datetime
