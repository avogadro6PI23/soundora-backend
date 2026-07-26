from pydantic import BaseModel
from uuid import UUID


class RecommendationResponse(BaseModel):
    id: UUID
    title: str
    artist: str | None = None
    album: str | None = None
    genre: str | None = None
    similarity: float

    class Config:
        from_attributes = True