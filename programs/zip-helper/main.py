#!/usr/bin/env python3
"""ZIP 압축/해제/목록 (경로 탈출 방지)
author: ?
"""
import argparse, sys, zipfile
from pathlib import Path

def cmd_zip(args):
    out = Path(args.output).expanduser()
    if out.exists() and not args.force:
        print(f"오류: 이미 있습니다: {out} (--force로 덮어쓰기)", file=sys.stderr); return 2
    files = []
    for item in args.inputs:
        p = Path(item).expanduser()
        if not p.exists(): print(f"오류: 없습니다: {p}", file=sys.stderr); return 2
        if p.is_dir(): files += [(f, f.relative_to(p.parent)) for f in sorted(p.rglob("*")) if f.is_file()]
        else: files.append((p, Path(p.name)))
    if not files: print("오류: 압축할 파일이 없습니다.", file=sys.stderr); return 2
    comp = zipfile.ZIP_DEFLATED
    with zipfile.ZipFile(out, "w", comp, compresslevel=args.level) as z:
        for f, arc in files: z.write(f, arc)
    print(f"압축 완료: {out} (파일 {len(files)}개, {out.stat().st_size:,} 바이트)")
    return 0

def safe_target(base: Path, name: str):
    """zip-slip 방지: 대상 폴더 밖으로 나가는 경로는 거부"""
    target = (base / name).resolve()
    if base.resolve() not in target.parents and target != base.resolve():
        return None
    return target

def cmd_unzip(args):
    src = Path(args.archive).expanduser()
    if not zipfile.is_zipfile(src): print(f"오류: ZIP 파일이 아닙니다: {src}", file=sys.stderr); return 2
    dest = Path(args.dest).expanduser(); dest.mkdir(parents=True, exist_ok=True)
    done = skipped = 0
    with zipfile.ZipFile(src) as z:
        for info in z.infolist():
            target = safe_target(dest, info.filename)
            if target is None:
                print(f"건너뜀(위험한 경로): {info.filename}", file=sys.stderr); skipped += 1; continue
            if info.is_dir(): target.mkdir(parents=True, exist_ok=True); continue
            if target.exists() and not args.force:
                print(f"건너뜀(이미 있음): {info.filename}", file=sys.stderr); skipped += 1; continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(z.read(info)); done += 1
    print(f"해제 완료: {done}개 파일 -> {dest} (건너뜀 {skipped}개)")
    return 0

def cmd_list(args):
    src = Path(args.archive).expanduser()
    if not zipfile.is_zipfile(src): print(f"오류: ZIP 파일이 아닙니다: {src}", file=sys.stderr); return 2
    with zipfile.ZipFile(src) as z:
        infos = z.infolist(); total = sum(i.file_size for i in infos)
        for i in infos:
            ratio = (1 - i.compress_size/i.file_size)*100 if i.file_size else 0
            print(f"  {i.filename:<50} {i.file_size:>12,} B  (압축률 {ratio:.0f}%)")
        print(f"총 {len(infos)}개 항목, 원본 합계 {total:,} 바이트")
    return 0

def main():
    ap = argparse.ArgumentParser(description="ZIP 도우미: 압축(zip)/해제(unzip)/목록(list). 해제 시 경로 탈출(zip-slip)을 막습니다.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    z = sub.add_parser("zip", help="ZIP 압축")
    z.add_argument("output", help="만들 ZIP 파일"); z.add_argument("inputs", nargs="+", help="압축할 파일/폴더")
    z.add_argument("--level", type=int, default=6, choices=range(0,10), help="압축 수준 0~9")
    z.add_argument("--force", action="store_true", help="덮어쓰기"); z.set_defaults(func=cmd_zip)
    u = sub.add_parser("unzip", help="ZIP 해제")
    u.add_argument("archive", help="ZIP 파일"); u.add_argument("-d","--dest", default=".", help="해제할 폴더")
    u.add_argument("--force", action="store_true", help="기존 파일 덮어쓰기"); u.set_defaults(func=cmd_unzip)
    l = sub.add_parser("list", help="ZIP 내용 목록"); l.add_argument("archive", help="ZIP 파일"); l.set_defaults(func=cmd_list)
    args = ap.parse_args()
    try: return args.func(args)
    except (OSError, zipfile.BadZipFile) as e: print(f"오류: {e}", file=sys.stderr); return 1

if __name__ == "__main__":
    try: sys.exit(main())
    except KeyboardInterrupt: print("\n중단되었습니다.", file=sys.stderr); sys.exit(130)
