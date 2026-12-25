#!/usr/bin/env python3
"""폴더 변경 감시 (폴링 방식, 추가/삭제/수정 로그)
author: ?
"""
import argparse, sys, time
from datetime import datetime
from pathlib import Path

def snapshot(root: Path):
    snap = {}
    for p in root.rglob("*"):
        try:
            if p.is_file():
                st = p.stat(); snap[str(p.relative_to(root))] = (st.st_mtime, st.st_size)
        except OSError: continue
    return snap

def log(msg):
    print(f"[{datetime.now():%H:%M:%S}] {msg}", flush=True)

def main():
    ap = argparse.ArgumentParser(description="폴더 변경 감시: 일정 간격으로 확인(폴링)해 추가/삭제/수정을 로그로 남깁니다.")
    ap.add_argument("path", nargs="?", default=".", help="감시할 폴더")
    ap.add_argument("--interval", type=float, default=2.0, help="확인 간격(초, 기본 2)")
    ap.add_argument("--duration", type=float, default=0, help="감시 시간(초, 0이면 Ctrl+C까지 계속)")
    ap.add_argument("--log-file", help="로그를 파일에도 기록")
    args = ap.parse_args()
    root = Path(args.path).expanduser()
    if not root.is_dir(): print(f"오류: 폴더가 아닙니다: {root}", file=sys.stderr); return 2
    if args.interval <= 0: print("오류: --interval은 0보다 커야 합니다.", file=sys.stderr); return 2
    fh = open(args.log_file, "a", encoding="utf-8") if args.log_file else None
    def emit(msg):
        line = f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {msg}"
        print(line, flush=True)
        if fh: fh.write(line + "\n"); fh.flush()
    prev = snapshot(root)
    emit(f"감시 시작: {root.resolve()} (파일 {len(prev)}개, 간격 {args.interval}초"
         + (f", {args.duration}초 동안)" if args.duration else ", Ctrl+C로 종료)"))
    start = time.monotonic(); changes = 0
    try:
        while True:
            time.sleep(args.interval)
            cur = snapshot(root)
            for name in sorted(cur.keys() - prev.keys()):
                emit(f"추가됨: {name} ({cur[name][1]:,} 바이트)"); changes += 1
            for name in sorted(prev.keys() - cur.keys()):
                emit(f"삭제됨: {name}"); changes += 1
            for name in sorted(cur.keys() & prev.keys()):
                if cur[name] != prev[name]:
                    emit(f"수정됨: {name} ({prev[name][1]:,} -> {cur[name][1]:,} 바이트)"); changes += 1
            prev = cur
            if args.duration and time.monotonic() - start >= args.duration: break
    except KeyboardInterrupt:
        emit("사용자가 중단했습니다.")
    finally:
        if fh: fh.close()
    print(f"감시 종료: 총 {changes}건의 변경을 감지했습니다.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
