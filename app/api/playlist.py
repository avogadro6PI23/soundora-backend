from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Header, status
from sqlalchemy.orm import Session
from app.db.deps import get_db
import app.repositories.playlist as playlist_repository
from app.schemas.playlist import (
    PlaylistCreate,
    PlaylistAddSong,
    PlaylistResponse,
    PlaylistSongResponse,
)

router = APIRouter(prefix="/playlists", tags=["Playlists"])


# Helper to get user_id from headers (or default guest ID)
def get_user_id(x_user_id: str = Header(default="guest_user")):
    return x_user_id


@router.post("/", response_model=PlaylistResponse, status_code=status.HTTP_201_CREATED)
def create_playlist(
    payload: PlaylistCreate,
    db: Session = Depends(get_db),
    user_id: str = Depends(get_user_id),
):
    """
    Create a new playlist.
    """
    return playlist_repository.create_playlist(
        db=db,
        user_id=user_id,
        title=payload.title,
        description=payload.description,
    )


@router.get("/", response_model=List[PlaylistResponse])
def list_user_playlists(
    db: Session = Depends(get_db),
    user_id: str = Depends(get_user_id),
):
    """
    Get all playlists owned by the current user.
    """
    return playlist_repository.get_user_playlists(db=db, user_id=user_id)


@router.get("/{playlist_id}/songs", response_model=List[PlaylistSongResponse])
def get_playlist_songs(
    playlist_id: UUID,
    db: Session = Depends(get_db),
):
    """
    Get all songs inside a playlist, ordered by position.
    """
    return playlist_repository.get_playlist_songs(db=db, playlist_id=str(playlist_id))


@router.post("/{playlist_id}/songs", status_code=status.HTTP_201_CREATED)
def add_song_to_playlist(
    playlist_id: UUID,
    payload: PlaylistAddSong,
    db: Session = Depends(get_db),
):
    """
    Add a song to a playlist.
    """
    return playlist_repository.add_song_to_playlist(
        db=db,
        playlist_id=str(playlist_id),
        song_id=str(payload.song_id),
    )


@router.delete("/{playlist_id}/songs/{song_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_song_from_playlist(
    playlist_id: UUID,
    song_id: UUID,
    db: Session = Depends(get_db),
):
    """
    Remove a song from a playlist.
    """
    playlist_repository.remove_song_from_playlist(
        db=db,
        playlist_id=str(playlist_id),
        song_id=str(song_id),
    )
    return None