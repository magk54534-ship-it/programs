#!/usr/bin/env python3
"""폴더 용량 분석 - 하위 폴더/확장자별, 상위 N
author: ?
"""
import argparse, json, sys
from collections import defaultdict
from pathlib import Path

def human(n):
    v = float(n)
    for u in ("B","KB","MB","GB","TB"):
        if v < 1024 or u == "TB": return f"{int(v)} B" if u=="B" else f"{v:.1f} {u}"
        v /= 1024

def bar(ratio, width=24):
    filled = int(round(ratio * width)); return "█"*filled + "░"*(width-filled)

def main():
    ap = argparse.ArgumentParser(description="폴더 용량 분석: 하위 폴더별·확장자별 용량과 큰 파일을 보여줍니다.")
    ap.add_argument("path", nargs="?", default=".", help="분석할 폴더")
    ap.add_argument("-n", "--top", type=int, default=10, help="상위 몇 개까지 표시 (기본 10)")
    ap.add_argument("--json", action="store_true", help="JSON 출력")
    args = ap.parse_args()
    root = Path(args.path).expanduser()
    if not root.is_dir(): print(f"오류: 폴더가 아닙니다: {root}", file=sys.stderr); return 2
    if args.top < 1: print("오류: --top은 1 이상이어야 합니다.", file=sys.stderr); return 2
    sub, ext, files = defaultdict(int), defaultdict(int), []
    total = count = 0; errors = []
    for p in root.rglob("*"):
        try:
            if not p.is_file() or p.is_symlink(): continue
            s = p.stat().st_size; total += s; count += 1; files.append((s, p))
            rel = p.relative_to(root)
            sub[rel.parts[0] if len(rel.parts) > 1 else "(루트 파일)"] += s
            ext[p.suffix.lower() or "(확장자 없음)"] += s
        except OSError as e: errors.append(str(e))
    files.sort(reverse=True, key=lambda x: x[0])
    data = {"root": str(root.resolve()), "total_bytes": total, "file_count": count,
            "by_subfolder": sorted(sub.items(), key=lambda x:-x[1])[:args.top],
            "by_extension": sorted(ext.items(), key=lambda x:-x[1])[:args.top],
            "largest_files": [(s, str(p)) for s,p in files[:args.top]]}
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2)); return 0
    print(f"폴더: {root.resolve()}\n전체: {human(total)} ({total:,} 바이트), 파일 {count}개")
    for title, items in (("하위 폴더별", data["by_subfolder"]), ("확장자별", data["by_extension"])):
        print(f"\n[{title} 상위 {args.top}]")
        if not items: print("  (없음)")
        for name, s in items:
            r = s/total if total else 0
            print(f"  {name:<24} {human(s):>10}  {r*100:5.1f}%  {bar(r)}")
    print(f"\n[가장 큰 파일 상위 {args.top}]")
    for s, p in files[:args.top]: print(f"  {human(s):>10}  {p}")
    for e in errors: print(f"경고: {e}", file=sys.stderr)
    return 0

if __name__ == "__main__":
    try: sys.exit(main())
    except KeyboardInterrupt: print("\n중단되었습니다.", file=sys.stderr); sys.exit(130)
