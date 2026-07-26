from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.schemas.recommendation import RecommendationResponse
from app.services.recommendation import get_recommendations

router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"],
)


@router.get(
    "/{song_id}",
    response_model=List[RecommendationResponse],
)
def recommend_songs(
    song_id: UUID,
    limit: int = 10,
    db: Session = Depends(get_db),
):
    return get_recommendations(
        db=db,
        song_id=song_id,
        limit=limit,
    )