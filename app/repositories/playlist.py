from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.song import Song
from app.models.playlist import Playlist, PlaylistSong


def create_playlist(db: Session, user_id: str, title: str, description: str = None):
    """
    Creates a new playlist for a user.
    """
    playlist = Playlist(user_id=user_id, title=title, description=description)
    db.add(playlist)
    db.commit()
    db.refresh(playlist)
    return playlist


def add_song_to_playlist(db: Session, playlist_id: str, song_id: str):
    """
    Adds a song to a playlist, auto-incrementing the position.
    """
    max_pos = (
        db.query(func.coalesce(func.max(PlaylistSong.position), 0))
        .filter(PlaylistSong.playlist_id == playlist_id)
        .scalar()
    )

    playlist_entry = PlaylistSong(
        playlist_id=playlist_id,
        song_id=song_id,
        position=max_pos + 1,
    )
    db.add(playlist_entry)
    db.commit()
    db.refresh(playlist_entry)
    return playlist_entry


def remove_song_from_playlist(db: Session, playlist_id: str, song_id: str):
    """
    Removes a song from a playlist.
    """
    db.query(PlaylistSong).filter(
        PlaylistSong.playlist_id == playlist_id,
        PlaylistSong.song_id == song_id,
    ).delete()
    db.commit()


def get_user_playlists(db: Session, user_id: str):
    """
    Returns metadata for all playlists created by a specific user.
    """
    return (
        db.query(
            Playlist.id,
            Playlist.title,
            Playlist.description,
            Playlist.created_at,
        )
        .filter(Playlist.user_id == user_id)
        .all()
    )


def get_playlist_songs(db: Session, playlist_id: str):
    """
    Returns every song in a playlist along with its track position,
    ordered by position.
    """
    return (
        db.query(
            Song.id,
            Song.title,
            Song.artist,
            Song.album,
            Song.genre,
            PlaylistSong.position,
            PlaylistSong.added_at,
        )
        .join(
            PlaylistSong,
            Song.id == PlaylistSong.song_id,
        )
        .filter(PlaylistSong.playlist_id == playlist_id)
        .order_by(PlaylistSong.position.asc())
        .all()
    )