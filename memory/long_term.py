"""ChromaDB persistent long-term memory with safe collection naming."""
from __future__ import annotations

import re
from pathlib import Path
from typing import List

import chromadb
from chromadb.utils import embedding_functions

from config import logger, settings


def _safe_collection_name(user_key: str) -> str:
    """Chroma requires ^[a-zA-Z0-9][a-zA-Z0-9._-]{1,61}[a-zA-Z0-9]$."""
    name = re.sub(r"[^a-zA-Z0-9_.-]", "-", user_key)
    name = re.sub(r"-+", "-", name).strip("-_.")
    if not name:
        name = "user"
    if len(name) < 3:
        name = (name + "-mem").ljust(3, "x")
    return name[:60]


class LongTermMemory:
    def __init__(self) -> None:
        Path(settings.CHROMA_PERSIST_DIR).mkdir(parents=True, exist_ok=True)
        self._client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)
        try:
            self._embed = embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name="all-MiniLM-L6-v2"
            )
        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "sentence-transformers unavailable ({}), falling back to default embeddings",
                type(exc).__name__,
            )
            self._embed = embedding_functions.DefaultEmbeddingFunction()

    def _coll(self, user_key: str):
        return self._client.get_or_create_collection(
            name=_safe_collection_name(user_key),
            embedding_function=self._embed,
        )

    def remember(self, user_key: str, doc_id: str, text: str, meta: dict | None = None) -> None:
        self._coll(user_key).upsert(
            ids=[doc_id], documents=[text], metadatas=[meta or {"src": "chat"}]
        )

    def search(self, user_key: str, query: str, k: int | None = None) -> List[str]:
        k = k or settings.LONG_TERM_TOPK
        try:
            res = self._coll(user_key).query(query_texts=[query], n_results=k)
            return res.get("documents", [[]])[0] or []
        except Exception as exc:  # noqa: BLE001
            logger.warning("LTM search failed: {}", exc)
            return []

    def reset(self, user_key: str) -> None:
        try:
            self._client.delete_collection(_safe_collection_name(user_key))
        except Exception:  # noqa: BLE001
            pass


long_term_memory = LongTermMemory()
