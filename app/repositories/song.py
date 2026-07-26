from uuid import UUID

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.models.song import Song
from app.schemas.song import SongCreate, SongUpdate


def create_song(db: Session, song: SongCreate):
    db_song = Song(
        track_id=song.track_id,
        title=song.title,
        artist=song.artist,
        album=song.album,
        genre=song.genre,
        duration=song.duration,
        audio_path=song.audio_path,
    )

    db.add(db_song)
    db.commit()
    db.refresh(db_song)

    return db_song


def get_all_songs(db: Session, skip: int = 0, limit: int = 20):
    return (
        db.query(Song)
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_song_by_id(db: Session, song_id: UUID):
    return (
        db.query(Song)
        .filter(Song.id == song_id)
        .first()
    )


def update_song(db: Session, song_id: UUID, song_data: SongUpdate):
    song = get_song_by_id(db, song_id)

    if song is None:
        return None

    update_data = song_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(song, key, value)

    db.commit()
    db.refresh(song)

    return song


def search_songs(db: Session, q: str):
    return (
        db.query(Song)
        .filter(
            or_(
                Song.title.ilike(f"%{q}%"),
                Song.artist.ilike(f"%{q}%"),
                Song.album.ilike(f"%{q}%"),
            )
        )
        .all()
    )


def delete_song(db: Session, song_id: UUID):
    song = get_song_by_id(db, song_id)

    if song is None:
        return None

    db.delete(song)
    db.commit()

    return song