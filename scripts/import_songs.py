import pandas as pd

from app.db.session import SessionLocal
from app.models.song import Song

db = SessionLocal()

songs = pd.read_csv("songs.csv")

for _, row in songs.iterrows():
    song = Song(
        track_id=row["track_id"],
        title=row["title"],
        artist=row["artist"],
        album=row["album"],
        genre=row["genre"],
        duration=row["duration"],
        audio_path=row["audio_path"],
    )
    db.add(song)

db.commit()
db.close()

print("Imported successfully!")