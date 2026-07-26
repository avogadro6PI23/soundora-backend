from uuid import UUID

from sqlalchemy.orm import Session

from app.repositories.song import (
    create_song,
    get_all_songs,
    get_song_by_id,
    search_songs,
    update_song,
    delete_song
)


def create_song_service(db: Session, song):
    return create_song(db, song)


def fetch_songs(db: Session, page: int = 1, limit: int = 20):
    skip = (page - 1) * limit
    return get_all_songs(db, skip, limit)


def fetch_song(db: Session, song_id: UUID):
    return get_song_by_id(db, song_id)


def search_songs_service(db: Session, q: str):
    return search_songs(db, q)


def update_song_service(db: Session, song_id: UUID, song_data):
    return update_song(db, song_id, song_data)



def delete_song_service(db: Session, song_id: UUID):
    return delete_song(db, song_id)


