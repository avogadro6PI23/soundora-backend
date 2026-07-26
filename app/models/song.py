import uuid

from sqlalchemy import Column, String, Integer, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.db.base import Base


class Song(Base):
    __tablename__ = "songs"
    __table_args__ = {"schema": "music"}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    track_id = Column(Integer, unique=True, nullable=False)

    title = Column(String, nullable=False)
    artist = Column(String)
    album = Column(String)
    genre = Column(String)

    duration = Column(Integer)
    audio_path = Column(String, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())