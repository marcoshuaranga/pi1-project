"""Persistent cache for normalized ticket-title embeddings."""

import sqlite3
import struct
from pathlib import Path


class TitleEmbeddingCache:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS title_embeddings (
                    embedding_space TEXT NOT NULL,
                    title TEXT NOT NULL,
                    vector BLOB NOT NULL,
                    PRIMARY KEY (embedding_space, title)
                )
                """
            )

    def get_many(self, embedding_space: str, titles: list[str]) -> dict[str, list[float]]:
        cached: dict[str, list[float]] = {}
        with sqlite3.connect(self.path) as connection:
            for start in range(0, len(titles), 500):
                batch = titles[start : start + 500]
                if not batch:
                    continue
                placeholders = ",".join("?" for _ in batch)
                rows = connection.execute(
                    f"""
                    SELECT title, vector FROM title_embeddings
                    WHERE embedding_space = ? AND title IN ({placeholders})
                    """,
                    [embedding_space, *batch],
                )
                for title, vector in rows:
                    dimensions = len(vector) // 4
                    cached[title] = list(struct.unpack(f"<{dimensions}f", vector))
        return cached

    def put_many(
        self,
        embedding_space: str,
        vectors: dict[str, list[float]],
    ) -> None:
        rows = [
            (
                embedding_space,
                title,
                struct.pack(f"<{len(vector)}f", *vector),
            )
            for title, vector in vectors.items()
        ]
        with sqlite3.connect(self.path) as connection:
            connection.executemany(
                """
                INSERT INTO title_embeddings (embedding_space, title, vector)
                VALUES (?, ?, ?)
                ON CONFLICT (embedding_space, title) DO UPDATE SET vector = excluded.vector
                """,
                rows,
            )
