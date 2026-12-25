#!/usr/bin/env python3
"""파일 중복 찾기 - 해시 기반 중복 탐지 (삭제하지 않고 리포트만)
author: ?
"""
import argparse, hashlib, json, sys
from collections import defaultdict
from pathlib import Path

def human(n):
    for u in ("B","KB","MB","GB","TB"):
        if n < 1024 or u == "TB": return f"{n:.1f} {u}" if u!="B" else f"{n} B"
        n /= 1024

def file_hash(p: Path, algo="sha256", chunk=1024*1024):
    h = hashlib.new(algo)
    with p.open("rb") as f:
        while True:
            b = f.read(chunk)
            if not b: break
            h.update(b)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser(description="파일 중복 찾기: 같은 크기를 먼저 묶고 해시로 확인합니다. 파일은 삭제하지 않습니다.")
    ap.add_argument("path", nargs="?", default=".", help="검사할 폴더 (기본: 현재 폴더)")
    ap.add_argument("--min-size", type=int, default=1, help="최소 파일 크기(바이트, 기본 1)")
    ap.add_argument("--algo", choices=["md5","sha1","sha256"], default="sha256", help="해시 알고리즘")
    ap.add_argument("--json", action="store_true", help="JSON 형식으로 출력")
    ap.add_argument("--no-recursive", action="store_true", help="하위 폴더를 검사하지 않음")
    args = ap.parse_args()
    root = Path(args.path).expanduser()
    if not root.is_dir():
        print(f"오류: 폴더가 아닙니다: {root}", file=sys.stderr); return 2
    if args.min_size < 0:
        print("오류: --min-size는 0 이상이어야 합니다.", file=sys.stderr); return 2
    by_size = defaultdict(list); scanned = 0; errors = []
    it = root.iterdir() if args.no_recursive else root.rglob("*")
    for p in it:
        try:
            if p.is_file() and not p.is_symlink():
                s = p.stat().st_size; scanned += 1
                if s >= args.min_size: by_size[s].append(p)
        except OSError as e: errors.append(f"{p}: {e}")
    groups = []
    for size, files in by_size.items():
        if len(files) < 2: continue
        by_hash = defaultdict(list)
        for p in files:
            try: by_hash[file_hash(p, args.algo)].append(p)
            except OSError as e: errors.append(f"{p}: {e}")
        for digest, dup in by_hash.items():
            if len(dup) > 1:
                groups.append({"hash": digest, "size": size, "count": len(dup),
                               "wasted_bytes": size*(len(dup)-1),
                               "files": [str(x) for x in sorted(dup)]})
    groups.sort(key=lambda g: -g["wasted_bytes"])
    total_wasted = sum(g["wasted_bytes"] for g in groups)
    if args.json:
        print(json.dumps({"root": str(root.resolve()), "scanned": scanned,
                          "duplicate_groups": groups, "total_wasted_bytes": total_wasted,
                          "errors": errors}, ensure_ascii=False, indent=2))
    else:
        print(f"검사 폴더: {root.resolve()}\n검사한 파일: {scanned}개")
        if not groups: print("중복 파일이 없습니다.")
        for i, g in enumerate(groups, 1):
            print(f"\n[그룹 {i}] {g['count']}개, 각 {human(g['size'])}, 낭비 {human(g['wasted_bytes'])}")
            print(f"  해시({args.algo}): {g['hash']}")
            for f in g["files"]: print(f"  - {f}")
        print(f"\n요약: 중복 그룹 {len(groups)}개, 절약 가능 용량 {human(total_wasted)} (삭제는 하지 않았습니다)")
        for e in errors: print(f"경고: {e}", file=sys.stderr)
    return 0

if __name__ == "__main__":
    try: sys.exit(main())
    except KeyboardInterrupt: print("\n중단되었습니다.", file=sys.stderr); sys.exit(130)
