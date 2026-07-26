import uuid

from sqlalchemy import Column, Float, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.db.base import Base


class AudioFeature(Base):
    __tablename__ = "audio_features"
    __table_args__ = {"schema": "music"}

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    song_id = Column(
        UUID(as_uuid=True),
        ForeignKey(
            "music.songs.id", 
            ondelete="CASCADE", 
            name="fk_audio_features_song"
        ),
        nullable=False,
        unique=True,
    )

    tempo = Column(Float)
    rms = Column(Float)
    zero_crossing_rate = Column(Float)
    spectral_centroid = Column(Float)
    spectral_contrast = Column(Float)

    created_at = Column(DateTime(timezone=True), server_default=func.now())