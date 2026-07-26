import uuid
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
import os

import librosa
import numpy as np

from app.db.session import SessionLocal
from app.models.song import Song
from app.models.audio_feature import AudioFeature

BASE_DIR = Path(__file__).resolve().parents[1]

def extract_features_for_song(song_id: str, song_title: str, audio_path_str: str):
    """Worker function: runs in a separate process on its own CPU core."""
    try:
        audio_path = BASE_DIR / Path(audio_path_str.replace("\\", "/"))

        if not audio_path.exists():
            return None, f"Missing file: {audio_path}"

        # OPTIMIZATION: Load as mono at 22.05kHz (much faster FFT calculations)
        y, sr = librosa.load(audio_path, sr=22050, mono=True)

        tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
        tempo = float(np.ravel(tempo)[0])

        rms = float(np.mean(librosa.feature.rms(y=y)))
        zcr = float(np.mean(librosa.feature.zero_crossing_rate(y)))
        spectral_centroid = float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr)))
        spectral_contrast = float(np.mean(librosa.feature.spectral_contrast(y=y, sr=sr)))

        feature_dict = {
            "id": uuid.uuid4(),
            "song_id": song_id,
            "tempo": tempo,
            "rms": rms,
            "zero_crossing_rate": zcr,
            "spectral_centroid": spectral_centroid,
            "spectral_contrast": spectral_contrast,
            "title": song_title
        }
        return feature_dict, None

    except Exception as e:
        return None, f"Error processing {song_title}: {str(e)}"


def main():
    db = SessionLocal()
    try:
        # 1. Get processed IDs to skip
        existing_song_ids = set(
            row[0] for row in db.query(AudioFeature.song_id).all()
        )

        all_songs = db.query(Song).all()
        # Filter out songs that already have extracted features
        songs_to_process = [s for s in all_songs if s.id not in existing_song_ids]

        total = len(songs_to_process)
        print(f"\nFound {len(all_songs)} total songs. Processing {total} remaining songs...\n")

        if total == 0:
            print("All songs have already been processed!")
            return

        # Prepare arguments for multiprocessing
        tasks = [
            (song.id, song.title, song.audio_path)
            for song in songs_to_process
        ]

        # Use 80% of available CPU cores (leaves room for system stability)
        max_workers = max(1, os.cpu_count() - 2)
        print(f"Running audio extraction on {max_workers} CPU cores simultaneously...\n")

        batch = []
        completed = 0

        with ProcessPoolExecutor(max_workers=max_workers) as executor:
            # Submit tasks to process pool
            futures = {
                executor.submit(extract_features_for_song, s_id, title, path): title
                for s_id, title, path in tasks
            }

            for future in as_completed(futures):
                completed += 1
                result, error = future.result()

                if error:
                    print(f"[{completed}/{total}] ✗ {error}")
                elif result:
                    title = result.pop("title")
                    feature = AudioFeature(**result)
                    batch.append(feature)
                    print(f"[{completed}/{total}] ✓ {title}")

                # Batch commit every 50 songs to minimize database connection overhead
                if len(batch) >= 50:
                    db.add_all(batch)
                    db.commit()
                    batch.clear()

            # Final commit for remaining items
            if batch:
                db.add_all(batch)
                db.commit()

        print("\nFeature extraction completed successfully!")

    finally:
        db.close()


if __name__ == "__main__":
    main()