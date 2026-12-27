"""시·도별로 받은 판매점을 저장해 두고, 다음 실행 때 이어받는다(state/stores/, git에 올리지 않음)."""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Iterable

from .output import KST, write_json_atomic

MAX_AGE = timedelta(days=35)  # 이보다 오래된 중간 저장은 버리고 처음부터 받는다


class StoresState:
    def __init__(self, root: Path, now: datetime | None = None) -> None:
        self.root = root
        self._now = now or datetime.now(KST)

    @property
    def _meta(self) -> Path:
        return self.root / "progress.json"

    def _path(self, sido: str) -> Path:
        return self.root / f"{sido}.json"

    @property
    def started_at(self) -> str | None:
        try:
            return json.loads(self._meta.read_text(encoding="utf-8"))["startedAt"]
        except (OSError, ValueError, KeyError, TypeError):
            return None

    def pending(self) -> bool:
        """이어받을 것이 있나. 너무 오래됐거나 깨진 저장은 없는 것으로 본다."""
        started = self.started_at
        if started is None:
            return False
        try:
            return self._now - datetime.fromisoformat(started) <= MAX_AGE
        except (ValueError, TypeError):
            return False

    def begin(self) -> bool:
        """이어받으면 True. 이어받을 것이 없으면 폴더를 비우고 새로 시작한다."""
        if self.pending():
            return True
        self.clear()
        write_json_atomic(self._meta, {"startedAt": self._now.replace(microsecond=0).isoformat()})
        return False

    def has(self, sido: str) -> bool:
        return self._path(sido).exists()

    def done(self, sidos: Iterable[str]) -> list[str]:
        return [s for s in sidos if self.has(s)]

    def save(self, sido: str, rows: list[dict[str, Any]]) -> None:
        write_json_atomic(self._path(sido), rows)

    def load(self, sido: str) -> list[dict[str, Any]]:
        return json.loads(self._path(sido).read_text(encoding="utf-8"))

    def clear(self) -> None:
        shutil.rmtree(self.root, ignore_errors=True)
