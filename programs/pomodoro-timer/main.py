#!/usr/bin/env python3
"""뽀모도로 타이머: 작업/휴식 사이클을 카운트다운으로 표시합니다."""
__author__ = "?"

import argparse
import sys
import time


def countdown(label: str, seconds: int, bell: bool = True) -> bool:
    """초 단위 카운트다운. 중단되면 False를 반환합니다."""
    print(f"\n▶ {label} 시작 ({seconds // 60}분 {seconds % 60}초)")
    try:
        for remain in range(seconds, -1, -1):
            m, s = divmod(remain, 60)
            bar_len = 20
            done = bar_len if seconds == 0 else int(bar_len * (seconds - remain) / seconds)
            bar = "█" * done + "░" * (bar_len - done)
            print(f"\r  [{bar}] 남은 시간 {m:02d}:{s:02d}  ", end="", flush=True)
            if remain > 0:
                time.sleep(1)
    except KeyboardInterrupt:
        print("\n⏸  사용자가 중단했습니다.")
        return False
    print(f"\n✔ {label} 완료!")
    if bell:
        print("\a", end="", flush=True)  # 터미널 벨
    return True


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="pomodoro-timer",
        description="뽀모도로 타이머: 작업과 휴식을 번갈아 진행합니다.",
        epilog="작성자: ?  |  테스트 예시: main.py --short --cycles 2",
    )
    p.add_argument("--work", type=float, default=25, help="작업 시간(분, 기본 25)")
    p.add_argument("--break", dest="rest", type=float, default=5, help="짧은 휴식 시간(분, 기본 5)")
    p.add_argument("--long-break", type=float, default=15, help="긴 휴식 시간(분, 기본 15)")
    p.add_argument("--cycles", type=int, default=4, help="작업 사이클 수 (기본 4)")
    p.add_argument("--short", action="store_true",
                   help="테스트 모드: 분 단위를 초 단위로 바꿔 빠르게 실행 (예: 25분→25초가 아닌 --work 값 초)")
    p.add_argument("--work-seconds", type=int, default=None, help="작업 시간을 초로 직접 지정")
    p.add_argument("--break-seconds", type=int, default=None, help="휴식 시간을 초로 직접 지정")
    p.add_argument("--no-bell", action="store_true", help="완료 벨 소리 끄기")
    args = p.parse_args(argv)

    if args.cycles < 1:
        print("오류: --cycles는 1 이상이어야 합니다.", file=sys.stderr)
        return 2
    if args.work <= 0 or args.rest < 0 or args.long_break < 0:
        print("오류: 시간은 0보다 커야 합니다 (휴식은 0 가능).", file=sys.stderr)
        return 2

    if args.short:
        # 빠른 테스트: 지정한 분 숫자를 그대로 초로 사용하되, 기본값이면 짧게 줄입니다.
        work_s = args.work_seconds if args.work_seconds is not None else (3 if args.work == 25 else int(args.work))
        rest_s = args.break_seconds if args.break_seconds is not None else (2 if args.rest == 5 else int(args.rest))
        long_s = 3 if args.long_break == 15 else int(args.long_break)
    else:
        work_s = args.work_seconds if args.work_seconds is not None else int(args.work * 60)
        rest_s = args.break_seconds if args.break_seconds is not None else int(args.rest * 60)
        long_s = int(args.long_break * 60)

    print(f"🍅 뽀모도로 시작: 작업 {work_s}초 / 휴식 {rest_s}초 / {args.cycles}사이클")
    print("중단하려면 Ctrl+C를 누르세요.")
    completed = 0
    for i in range(1, args.cycles + 1):
        if not countdown(f"{i}/{args.cycles} 작업", work_s, bell=not args.no_bell):
            break
        completed += 1
        if i < args.cycles and rest_s > 0:
            if not countdown(f"{i}번째 휴식", rest_s, bell=not args.no_bell):
                break
    else:
        if long_s > 0 and args.cycles > 1:
            countdown("긴 휴식", long_s, bell=not args.no_bell)

    print(f"\n🎉 종료: 작업 {completed}/{args.cycles}사이클 완료, 총 집중 {completed * work_s // 60}분 {completed * work_s % 60}초")
    return 0 if completed == args.cycles else 130


if __name__ == "__main__":
    raise SystemExit(main())
