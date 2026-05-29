"""In-process short-term ring buffer keyed by user_key."""
from __future__ import annotations

from collections import defaultdict, deque
from typing import Deque, Dict, List, Tuple

from config import settings


class ShortTermMemory:
    def __init__(self, capacity: int | None = None) -> None:
        self._capacity = capacity or settings.SHORT_TERM_BUFFER
        self._store: Dict[str, Deque[Tuple[str, str]]] = defaultdict(
            lambda: deque(maxlen=self._capacity)
        )

    def append(self, user_key: str, role: str, content: str) -> None:
        self._store[user_key].append((role, content))

    def history(self, user_key: str) -> List[Tuple[str, str]]:
        return list(self._store[user_key])

    def clear(self, user_key: str) -> None:
        self._store.pop(user_key, None)


short_term_memory = ShortTermMemory()
