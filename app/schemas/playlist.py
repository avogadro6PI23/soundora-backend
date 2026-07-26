from datetime import datetime
from typing import List, Optional
from uuid import UUID
from pydantic import BaseModel


# Request schemas
class PlaylistCreate(BaseModel):
    title: str
    description: Optional[str] = None


class PlaylistAddSong(BaseModel):
    song_id: UUID


# Response schemas
class PlaylistSongResponse(BaseModel):
    id: UUID
    title: str
    artist: str
    album: str
    genre: str
    position: int
    added_at: datetime

    class Config:
        from_attributes = True


class PlaylistResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class PlaylistDetailResponse(PlaylistResponse):
    songs: List[PlaylistSongResponse] = []