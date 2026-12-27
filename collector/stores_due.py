"""지금 판매점을 받을 차례인지 정한다. 동행복권에 요청하지 않는다.

실행:
    python -m collector.stores_due --stores .gh-pages/stores.json

작업 스케줄러는 일요일마다 부르지만, 실제로 받는 때는 두 가지뿐이다.
- 이번 달 첫째 일요일(03:00) 수집을 아직 못 했을 때. PC가 꺼져 있어 늦게 돌아도 받는다.
- 지난번에 중간까지 받은 것이 있을 때(이어받기).

받을 차례면 0, 아니면 10.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta
from pathlib import Path

from .output import KST, log, read_json
from .stores_state import StoresState

NOT_DUE = 10


def first_sunday(year: int, month: int) -> datetime:
    first = datetime(year, month, 1, 3, tzinfo=KST)
    return first + timedelta(days=(6 - first.weekday()) % 7)


def last_scheduled(now: datetime) -> datetime:
    """now 이전의 가장 가까운 '첫째 일요일 03:00'."""
    now = now.astimezone(KST)
    this_month = first_sunday(now.year, now.month)
    if now >= this_month:
        return this_month
    prev = now.replace(day=1) - timedelta(days=1)
    return first_sunday(prev.year, prev.month)


def due(generated_at: str | None, pending: bool, now: datetime) -> tuple[bool, str]:
    if pending:
        return True, "지난번에 중간까지 받은 것을 이어받는다"
    scheduled = last_scheduled(now)
    if generated_at is None or datetime.fromisoformat(generated_at) < scheduled:
        return True, f"{scheduled:%Y-%m-%d} 첫째 일요일 수집"
    return False, f"이번 달 수집은 끝났다(마지막 {generated_at}). 다음 첫째 일요일까지 쉰다"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="판매점을 받을 차례인지")
    ap.add_argument("--stores", required=True)
    ap.add_argument("--state-dir", default="state/stores")
    args = ap.parse_args(argv)
    now = datetime.now(KST)
    doc = read_json(args.stores)
    ok, reason = due(doc.get("generatedAt") if doc else None, StoresState(Path(args.state_dir), now).pending(), now)
    log(f"{'받는다' if ok else '건너뛴다'}: {reason}")
    return 0 if ok else NOT_DUE


if __name__ == "__main__":
    sys.exit(main())
