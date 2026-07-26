import uuid
from sqlalchemy import Column, DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.db.base import Base

class Favorite(Base):
    __tablename__ = "user_favorites"
    __table_args__ = (
        UniqueConstraint("user_id", "song_id", name="uq_user_song_favorite"),
        {"schema": "music"},
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Simple String/UUID column so you don't need a FK to a users table yet
    user_id = Column(String, nullable=False, index=True)
    
    song_id = Column(
        UUID(as_uuid=True),
        ForeignKey("music.songs.id", ondelete="CASCADE", name="fk_favorites_song"),
        nullable=False,
    )
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())