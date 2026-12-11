from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class DeckCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None


class DeckRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    description: str | None
    created_at: datetime
    updated_at: datetime
