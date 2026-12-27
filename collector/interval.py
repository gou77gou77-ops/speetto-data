"""실제 요청 간격을 알려 준다. run_collector_local.ps1이 수집 전에 부르고 로그 첫 줄에 찍는다.

실행:
    python -m collector.interval --mode stores     # "5 코드 기본값" 같은 한 줄, 종료 코드 0

COLLECTOR_INTERVAL이 숫자가 아니거나 1초보다 짧으면 이유를 찍고 종료 코드 5로 끝난다(수집 거부).
"""

from __future__ import annotations

import argparse
import sys

from .dhlottery import INTERVALS, interval_for

REFUSED = 5


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="요청 간격 확인")
    ap.add_argument("--mode", choices=sorted(INTERVALS), required=True)
    args = ap.parse_args(argv)
    try:
        value, source = interval_for(args.mode)
    except ValueError as e:
        print(f"요청 간격 설정 거부: {e}", flush=True)
        return REFUSED
    print(f"{value:g} {source}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
