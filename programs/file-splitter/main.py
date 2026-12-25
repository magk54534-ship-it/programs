#!/usr/bin/env python3
"""파일 분할/합치기 (split/merge, 무결성 해시)
author: ?
"""
import argparse, hashlib, json, sys
from pathlib import Path

def sha256(p: Path):
    h = hashlib.sha256()
    with p.open("rb") as f:
        while (b := f.read(1024*1024)): h.update(b)
    return h.hexdigest()

def parse_size(s: str) -> int:
    s = s.strip().upper(); mult = 1
    for suf, m in (("KB",1024),("MB",1024**2),("GB",1024**3),("B",1)):
        if s.endswith(suf): mult = m; s = s[:-len(suf)]; break
    try: v = int(float(s) * mult)
    except ValueError: raise argparse.ArgumentTypeError(f"크기 형식이 잘못되었습니다: {s} (예: 10MB)")
    if v <= 0: raise argparse.ArgumentTypeError("크기는 0보다 커야 합니다.")
    return v

def cmd_split(args):
    src = Path(args.file).expanduser()
    if not src.is_file(): print(f"오류: 파일이 없습니다: {src}", file=sys.stderr); return 2
    out = Path(args.output_dir).expanduser() if args.output_dir else src.parent
    out.mkdir(parents=True, exist_ok=True)
    parts, idx = [], 0
    with src.open("rb") as f:
        while True:
            chunk = f.read(args.size)
            if not chunk: break
            idx += 1
            part = out / f"{src.name}.part{idx:03d}"
            if part.exists() and not args.force:
                print(f"오류: 이미 있습니다: {part} (--force로 덮어쓰기)", file=sys.stderr); return 2
            part.write_bytes(chunk); parts.append(part.name)
    if not parts:  # 빈 파일도 조각 1개로
        part = out / f"{src.name}.part001"; part.write_bytes(b""); parts = [part.name]
    manifest = {"original": src.name, "size": src.stat().st_size,
                "sha256": sha256(src), "parts": parts}
    mpath = out / f"{src.name}.manifest.json"
    mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"분할 완료: {src.name} -> 조각 {len(parts)}개 (각 최대 {args.size:,} 바이트)")
    for p in parts: print(f"  {p}")
    print(f"  매니페스트: {mpath.name} (SHA-256: {manifest['sha256']})")
    return 0

def cmd_merge(args):
    mpath = Path(args.manifest).expanduser()
    if not mpath.is_file(): print(f"오류: 매니페스트가 없습니다: {mpath}", file=sys.stderr); return 2
    try: m = json.loads(mpath.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, KeyError) as e:
        print(f"오류: 매니페스트를 읽을 수 없습니다: {e}", file=sys.stderr); return 2
    out = Path(args.output).expanduser() if args.output else mpath.parent / m["original"]
    if out.exists() and not args.force:
        print(f"오류: 이미 있습니다: {out} (--force로 덮어쓰기)", file=sys.stderr); return 2
    for name in m["parts"]:
        if not (mpath.parent / name).is_file():
            print(f"오류: 조각이 없습니다: {name}", file=sys.stderr); return 2
    with out.open("wb") as dst:
        for name in m["parts"]:
            with (mpath.parent / name).open("rb") as f:
                while (b := f.read(1024*1024)): dst.write(b)
    digest = sha256(out)
    if digest != m["sha256"] or out.stat().st_size != m["size"]:
        print(f"오류: 무결성 검사 실패! 기대 {m['sha256']} / 실제 {digest}", file=sys.stderr); return 1
    print(f"합치기 완료: {out} ({out.stat().st_size:,} 바이트, SHA-256 일치 ✓)")
    return 0

def main():
    ap = argparse.ArgumentParser(description="파일 분할/합치기: 큰 파일을 조각으로 나누고, 매니페스트로 무결성을 확인하며 합칩니다.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("split", help="파일 분할")
    s.add_argument("file", help="분할할 파일")
    s.add_argument("--size", type=parse_size, default=10*1024*1024, help="조각 크기 (예: 10MB, 500KB, 기본 10MB)")
    s.add_argument("-o", "--output-dir", help="조각을 저장할 폴더")
    s.add_argument("--force", action="store_true", help="기존 조각 덮어쓰기")
    s.set_defaults(func=cmd_split)
    m = sub.add_parser("merge", help="조각 합치기")
    m.add_argument("manifest", help="*.manifest.json 파일")
    m.add_argument("-o", "--output", help="출력 파일 경로")
    m.add_argument("--force", action="store_true", help="기존 파일 덮어쓰기")
    m.set_defaults(func=cmd_merge)
    args = ap.parse_args()
    try: return args.func(args)
    except OSError as e: print(f"오류: {e}", file=sys.stderr); return 1

if __name__ == "__main__":
    try: sys.exit(main())
    except KeyboardInterrupt: print("\n중단되었습니다.", file=sys.stderr); sys.exit(130)
