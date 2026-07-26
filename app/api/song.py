from typing import List
from uuid import UUID
import os
from pathlib import Path

from fastapi.responses import FileResponse
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi import Header
from fastapi.responses import StreamingResponse
from app.db.deps import get_db
from app.schemas.song import SongCreate, SongResponse, SongUpdate
from app.services.song_service import (
    create_song_service,
    fetch_songs,
    fetch_song,
    search_songs_service,
    update_song_service,
    delete_song_service,
   
)



BASE_DIR = Path(__file__).resolve().parents[3]


from app.utils.streaming import iter_file, CHUNK_SIZE

router = APIRouter(
    prefix="/songs",
    tags=["Songs"]
)

@router.post("/", response_model=SongResponse)
def create(song: SongCreate, db: Session = Depends(get_db)):
    return create_song_service(db, song)


@router.get("/", response_model=List[SongResponse])
def get_songs(
    page: int = 1,
    limit: int = 20,
    db: Session = Depends(get_db),
):
    return fetch_songs(db, page, limit)



@router.get("/search", response_model=List[SongResponse])
def search_songs(
    q: str,
    db: Session = Depends(get_db),
):
    return search_songs_service(db, q)


@router.get("/{song_id}", response_model=SongResponse)
def get_song(song_id: UUID, db: Session = Depends(get_db)):
    song = fetch_song(db, song_id)

    if song is None:
        raise HTTPException(status_code=404, detail="Song not found")

    return song


@router.put("/{song_id}", response_model=SongResponse)
def update_song(
    song_id: UUID,
    song_data: SongUpdate,
    db: Session = Depends(get_db),
):
    updated_song = update_song_service(
        db,
        song_id,
        song_data,
    )

    if updated_song is None:
        raise HTTPException(status_code=404, detail="Song not found")

    return updated_song



@router.delete("/{song_id}")
def delete_song(song_id: UUID, db: Session = Depends(get_db)):
    song = delete_song_service(db, song_id)

    if song is None:
        raise HTTPException(status_code=404, detail="Song not found")

    return {"message": "Song deleted successfully"}



@router.get("/{song_id}/stream")
def stream_song(
    song_id: UUID,
    db: Session = Depends(get_db),
    range: str | None = Header(default=None),
):

    song = fetch_song(db, song_id)

    if song is None:
        raise HTTPException(status_code=404, detail="Song not found")

    relative_path = Path(song.audio_path.replace("\\", "/"))
    file_path = BASE_DIR / relative_path

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Audio file not found",
        )

    file_size = file_path.stat().st_size

    headers = {
        "Accept-Ranges": "bytes",
    }

    if range:

        start_str, end_str = range.replace("bytes=", "").split("-")

        start = int(start_str)

        end = int(end_str) if end_str else file_size - 1

        headers.update({
            "Content-Range": f"bytes {start}-{end}/{file_size}",
            "Content-Length": str(end - start + 1),
        })

        return StreamingResponse(
            iter_file(file_path, start, end),
            status_code=206,
            media_type="audio/mpeg",
            headers=headers,
        )

    headers["Content-Length"] = str(file_size)

    return StreamingResponse(
        iter_file(file_path),
        media_type="audio/mpeg",
        headers=headers,
    )