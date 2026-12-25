#!/usr/bin/env python3
"""폴더 백업 동기화 (변경분만 복사, 삭제 안 함)
author: ?
"""
import argparse, hashlib, shutil, sys
from pathlib import Path

def sha256(p: Path):
    h = hashlib.sha256()
    with p.open("rb") as f:
        while (b := f.read(1024*1024)): h.update(b)
    return h.hexdigest()

def needs_copy(src: Path, dst: Path, verify: bool) -> bool:
    if not dst.exists(): return True
    s, d = src.stat(), dst.stat()
    if s.st_size != d.st_size: return True
    if verify: return sha256(src) != sha256(dst)
    return s.st_mtime > d.st_mtime + 1  # 1초 오차 허용

def main():
    ap = argparse.ArgumentParser(description="폴더 백업 동기화: 새 파일과 바뀐 파일만 복사합니다. 대상의 파일은 삭제하지 않습니다.")
    ap.add_argument("source", help="원본 폴더")
    ap.add_argument("dest", help="백업(대상) 폴더")
    ap.add_argument("--dry-run", action="store_true", help="복사하지 않고 계획만 표시")
    ap.add_argument("--verify", action="store_true", help="해시로 내용까지 비교 (느리지만 정확)")
    ap.add_argument("--exclude", nargs="+", default=[], metavar="패턴", help="제외 패턴 (예: '*.tmp' '__pycache__')")
    args = ap.parse_args()
    src, dst = Path(args.source).expanduser(), Path(args.dest).expanduser()
    if not src.is_dir(): print(f"오류: 원본 폴더가 아닙니다: {src}", file=sys.stderr); return 2
    if dst.exists() and not dst.is_dir(): print(f"오류: 대상이 폴더가 아닙니다: {dst}", file=sys.stderr); return 2
    try:
        if dst.resolve() == src.resolve() or src.resolve() in dst.resolve().parents:
            print("오류: 백업 폴더가 원본 안에 있으면 무한 복사가 됩니다.", file=sys.stderr); return 2
    except OSError: pass
    copied = skipped = failed = 0; copied_bytes = 0
    for p in sorted(src.rglob("*")):
        if not p.is_file() or p.is_symlink(): continue
        rel = p.relative_to(src)
        if any(rel.match(pat) or pat in rel.parts for pat in args.exclude):
            skipped += 1; continue
        target = dst / rel
        try:
            if not needs_copy(p, target, args.verify): skipped += 1; continue
            print(f"{'[미리보기] ' if args.dry_run else ''}복사: {rel} ({p.stat().st_size:,} 바이트)")
            if not args.dry_run:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, target)
            copied += 1; copied_bytes += p.stat().st_size
        except OSError as e: failed += 1; print(f"실패: {rel}: {e}", file=sys.stderr)
    verb = "복사 예정" if args.dry_run else "복사 완료"
    print(f"\n{verb}: {copied}개 ({copied_bytes:,} 바이트), 건너뜀 {skipped}개, 실패 {failed}개")
    print("참고: 대상 폴더의 파일은 삭제하지 않았습니다.")
    return 1 if failed else 0

if __name__ == "__main__":
    try: sys.exit(main())
    except KeyboardInterrupt: print("\n중단되었습니다.", file=sys.stderr); sys.exit(130)
