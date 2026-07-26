import uuid
from pathlib import Path

import librosa
import numpy as np

from app.db.session import SessionLocal
from app.models.song import Song
from app.models.audio_feature import AudioFeature

BASE_DIR = Path(__file__).resolve().parents[2]

db = SessionLocal()

try:
    songs = db.query(Song).all()

    total = len(songs)

    print(f"\nFound {total} songs.\n")

    for index, song in enumerate(songs, start=1):

        # Skip if features already exist
        existing = (
            db.query(AudioFeature)
            .filter(AudioFeature.song_id == song.id)
            .first()
        )

        if existing:
            print(f"[{index}/{total}] Skipped - {song.title}")
            continue

        try:
            audio_path = BASE_DIR / Path(song.audio_path.replace("\\", "/"))

            if not audio_path.exists():
                print(f"[{index}/{total}] Missing file: {audio_path}")
                continue

            y, sr = librosa.load(audio_path, sr=None)

            tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
            tempo = float(np.ravel(tempo)[0])

            rms = float(np.mean(librosa.feature.rms(y=y)))

            zcr = float(
                np.mean(
                    librosa.feature.zero_crossing_rate(y)
                )
            )

            spectral_centroid = float(
                np.mean(
                    librosa.feature.spectral_centroid(
                        y=y,
                        sr=sr,
                    )
                )
            )

            spectral_contrast = float(
                np.mean(
                    librosa.feature.spectral_contrast(
                        y=y,
                        sr=sr,
                    )
                )
            )

            feature = AudioFeature(
                id=uuid.uuid4(),
                song_id=song.id,
                tempo=tempo,
                rms=rms,
                zero_crossing_rate=zcr,
                spectral_centroid=spectral_centroid,
                spectral_contrast=spectral_contrast,
            )

            db.add(feature)
            db.commit()

            print(f"[{index}/{total}] ✓ {song.title}")

        except Exception as e:
            db.rollback()
            print(f"[{index}/{total}] ✗ {song.title}")
            print(e)

    print("\nFeature extraction completed!")

finally:
    db.close()