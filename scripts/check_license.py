import pandas as pd

tracks = pd.read_csv(
    "./fma_metadata/tracks.csv",
    index_col=0,
    header=[0, 1],
)

licenses = (
    tracks[("license", "license_title")]
    .value_counts(dropna=False)
)

print(licenses)