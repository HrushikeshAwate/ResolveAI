from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ConversationCreate(BaseModel):
    title: str | None = None
    document_ids: list[int] = Field(default_factory=list)


class ConversationDocumentsUpdate(BaseModel):
    document_ids: list[int]


class ConversationResponse(BaseModel):
    id: int
    title: str | None
    document_ids: list[int]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
