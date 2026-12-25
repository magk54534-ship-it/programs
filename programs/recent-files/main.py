#!/usr/bin/env python3
"""최근 수정 파일 찾기 (일수/개수, 확장자 필터)
author: ?
"""
import argparse, sys, time
from datetime import datetime
from pathlib import Path

def human(n):
    v = float(n)
    for u in ("B","KB","MB","GB"):
        if v < 1024 or u == "GB": return f"{int(v)} B" if u=="B" else f"{v:.1f} {u}"
        v /= 1024

def ago(ts, now):
    d = now - ts
    if d < 60: return "방금 전"
    if d < 3600: return f"{int(d//60)}분 전"
    if d < 86400: return f"{int(d//3600)}시간 전"
    return f"{int(d//86400)}일 전"

def main():
    ap = argparse.ArgumentParser(description="최근 수정 파일 찾기: 최근 N일 안에 바뀐 파일을 최신순으로 보여줍니다.")
    ap.add_argument("path", nargs="?", default=".", help="검사할 폴더")
    ap.add_argument("--days", type=float, default=7, help="최근 며칠 이내 (기본 7, 0이면 제한 없음)")
    ap.add_argument("-n", "--limit", type=int, default=20, help="최대 표시 개수 (기본 20)")
    ap.add_argument("--ext", nargs="+", metavar="확장자", help="확장자 필터 (예: --ext py txt)")
    ap.add_argument("--min-size", type=int, default=0, help="최소 크기(바이트)")
    ap.add_argument("--no-recursive", action="store_true", help="하위 폴더 제외")
    args = ap.parse_args()
    root = Path(args.path).expanduser()
    if not root.is_dir(): print(f"오류: 폴더가 아닙니다: {root}", file=sys.stderr); return 2
    if args.limit < 1 or args.days < 0:
        print("오류: --limit은 1 이상, --days는 0 이상이어야 합니다.", file=sys.stderr); return 2
    exts = {"." + e.lower().lstrip(".") for e in args.ext} if args.ext else None
    now = time.time(); cutoff = now - args.days*86400 if args.days else 0
    found = []
    for p in (root.iterdir() if args.no_recursive else root.rglob("*")):
        try:
            if not p.is_file(): continue
            if exts and p.suffix.lower() not in exts: continue
            st = p.stat()
            if st.st_mtime >= cutoff and st.st_size >= args.min_size:
                found.append((st.st_mtime, st.st_size, p))
        except OSError: continue
    found.sort(reverse=True, key=lambda x: x[0])
    shown = found[:args.limit]
    label = f"최근 {args.days:g}일" if args.days else "전체 기간"
    print(f"{root.resolve()} 에서 {label} 수정된 파일: {len(found)}개 (상위 {len(shown)}개 표시)")
    for mtime, size, p in shown:
        when = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M")
        print(f"  {when} ({ago(mtime, now):>7})  {human(size):>9}  {p}")
    if not shown: print("  해당 파일이 없습니다.")
    return 0

if __name__ == "__main__":
    try: sys.exit(main())
    except KeyboardInterrupt: print("\n중단되었습니다.", file=sys.stderr); sys.exit(130)
