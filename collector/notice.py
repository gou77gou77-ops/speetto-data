"""gh-pages의 config.json을 만든다: public/config.json + 갱신 지연 안내.

실행:
    python -m collector.notice --pages .gh-pages

rounds_latest.json의 generatedAt이 24시간 넘게 지났으면 noticeMessage에 지연 안내를 넣고, 복구되면 뺀다.
public/config.json에 손으로 쓴 공지가 있으면 그것이 우선이다. 동행복권에 요청하지 않는다.
"""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from .output import KST, log, read_json, write_json_atomic

STALE_NOTICE = "데이터 갱신이 지연되고 있어요. 최신 정보는 동행복권에서 확인해 주세요."
STALE_AFTER = timedelta(hours=24)


def build_config(public: dict[str, Any], generated_at: str | None, now: datetime) -> dict[str, Any]:
    config = dict(public)
    stale = generated_at is None or now - datetime.fromisoformat(generated_at) > STALE_AFTER
    if stale and not (config.get("noticeMessage") or "").strip():
        config["noticeMessage"] = STALE_NOTICE
    return config


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="config.json + 갱신 지연 안내")
    ap.add_argument("--pages", required=True, help="gh-pages 작업 폴더")
    ap.add_argument("--public", default="public/config.json")
    args = ap.parse_args(argv)
    pages = Path(args.pages)
    public = read_json(args.public)
    if not isinstance(public, dict):
        log(f"{args.public}을 읽을 수 없다")
        return 3
    rounds = read_json(pages / "rounds_latest.json")
    generated_at = rounds.get("generatedAt") if rounds else None
    config = build_config(public, generated_at, datetime.now(KST))
    target = pages / "config.json"
    if read_json(target) == config:
        log(f"config.json 그대로 (회차 갱신 {generated_at}, 공지 {config.get('noticeMessage')!r})")
        return 0
    write_json_atomic(target, config)
    log(f"config.json 바꿈 (회차 갱신 {generated_at}, 공지 {config.get('noticeMessage')!r})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
