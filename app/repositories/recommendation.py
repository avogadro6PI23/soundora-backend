from sqlalchemy.orm import Session

from app.models.song import Song
from app.models.audio_feature import AudioFeature


def get_song_features(db: Session):
    """
    Returns every song along with its audio features.
    """

    return (
        db.query(
            Song.id,
            Song.title,
            Song.artist,
            Song.album,
            Song.genre,
            AudioFeature.tempo,
            AudioFeature.rms,
            AudioFeature.zero_crossing_rate,
            AudioFeature.spectral_centroid,
            AudioFeature.spectral_contrast,
        )
        .join(
            AudioFeature,
            Song.id == AudioFeature.song_id,
        )
        .all()
    )