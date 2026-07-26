from pathlib import Path

CHUNK_SIZE = 1024 * 1024  # 1 MB


def iter_file(path: Path, start: int = 0, end: int | None = None):
    with open(path, "rb") as file:
        file.seek(start)

        remaining = None if end is None else end - start + 1

        while True:
            if remaining is not None:
                chunk_size = min(CHUNK_SIZE, remaining)
            else:
                chunk_size = CHUNK_SIZE

            data = file.read(chunk_size)

            if not data:
                break

            yield data

            if remaining is not None:
                remaining -= len(data)

                if remaining <= 0:
                    break