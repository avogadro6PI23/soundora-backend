import numpy as np

from sqlalchemy.orm import Session
from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import cosine_similarity

from app.repositories.recommendation import get_song_features


def get_recommendations(
    db: Session,
    song_id,
    limit: int = 10,
):
    # Step 1: Fetch all songs with their features
    songs = get_song_features(db)

    if not songs:
        return []

    # Step 2: Build the feature matrix
    feature_matrix = np.array([
        [
            song.tempo,
            song.rms,
            song.zero_crossing_rate,
            song.spectral_centroid,
            song.spectral_contrast,
        ]
        for song in songs
    ])

    # Step 3: Normalize the features
    scaler = StandardScaler()
    normalized_features = scaler.fit_transform(feature_matrix)

    # Step 4: Compute cosine similarity
    similarity_matrix = cosine_similarity(normalized_features)

    # Step 5: Find the requested song
    song_index = None

    for index, song in enumerate(songs):
        if song.id == song_id:
            song_index = index
            break

    if song_index is None:
        return []

    similarity_scores = similarity_matrix[song_index]
    sorted_indices = np.argsort(similarity_scores)[::-1]
    recommendations = []

    for index in sorted_indices:

        # Skip the song itself
        if index == song_index:
            continue

        song = songs[index]

        recommendations.append(
            {
                "id": song.id,
                "title": song.title,
                "artist": song.artist,
                "album": song.album,
                "genre": song.genre,
                "similarity": round(float(similarity_scores[index]), 4),
            }
        )

        if len(recommendations) == limit:
            break

    return recommendations