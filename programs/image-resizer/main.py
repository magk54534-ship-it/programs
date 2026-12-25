#!/usr/bin/env python3
"""이미지 리사이즈 도구. 작성자: ?"""
import argparse, sys
from pathlib import Path

EXTS = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".tiff", ".tif"}

def target_size(w, h, args):
    if args.scale:
        return max(1, round(w * args.scale)), max(1, round(h * args.scale))
    if args.width and args.height:
        if args.no_keep_ratio:
            return args.width, args.height
        s = min(args.width / w, args.height / h)
        return max(1, round(w * s)), max(1, round(h * s))
    if args.width:
        return args.width, max(1, round(h * args.width / w))
    return max(1, round(w * args.height / h)), args.height

def main():
    ap = argparse.ArgumentParser(description="이미지 크기를 조절합니다. 기본은 비율 유지입니다.", epilog="작성자: ?")
    ap.add_argument("input", help="입력 이미지 파일 또는 폴더")
    ap.add_argument("-o", "--output", help="출력 파일 (단일 파일 입력 시)")
    ap.add_argument("--out-dir", help="출력 폴더 (기본: 입력 폴더 또는 현재 폴더)")
    ap.add_argument("--width", type=int, help="목표 너비(px)")
    ap.add_argument("--height", type=int, help="목표 높이(px)")
    ap.add_argument("--scale", type=float, help="배율 (예: 0.5 = 절반)")
    ap.add_argument("--no-keep-ratio", action="store_true", help="너비·높이를 모두 지정했을 때 비율을 무시")
    ap.add_argument("--quality", type=int, default=90, help="JPEG/WebP 품질 1~100 (기본 90)")
    ap.add_argument("--overwrite", action="store_true", help="기존 출력 파일 덮어쓰기 허용")
    args = ap.parse_args()
    if not (args.width or args.height or args.scale):
        ap.error("--width, --height, --scale 중 하나는 필요합니다.")
    if (args.width and args.width <= 0) or (args.height and args.height <= 0) or (args.scale and args.scale <= 0):
        ap.error("크기와 배율은 양수여야 합니다.")
    if not 1 <= args.quality <= 100:
        ap.error("--quality는 1~100 사이여야 합니다.")
    try:
        from PIL import Image
    except ImportError:
        print("오류: Pillow가 필요합니다. 설치: pip install Pillow", file=sys.stderr); return 1
    src = Path(args.input)
    if not src.exists():
        print(f"오류: 입력이 없습니다: {src}", file=sys.stderr); return 1
    if src.is_dir():
        files = sorted(f for f in src.glob("*") if f.is_file() and f.suffix.lower() in EXTS)
        if args.output:
            print("오류: 폴더 입력에는 -o 대신 --out-dir를 사용하세요.", file=sys.stderr); return 1
    else:
        files = [src]
    if not files:
        print("오류: 처리할 이미지가 없습니다.", file=sys.stderr); return 1
    out_dir = Path(args.out_dir) if args.out_dir else None
    if out_dir: out_dir.mkdir(parents=True, exist_ok=True)
    ok = fail = 0
    for f in files:
        try:
            with Image.open(f) as im:
                im.load()
                nw, nh = target_size(im.width, im.height, args)
                resized = im.resize((nw, nh), Image.LANCZOS)
                if args.output and len(files) == 1:
                    out = Path(args.output)
                elif out_dir:
                    out = out_dir / f.name
                else:
                    out = f.with_name(f"{f.stem}_resized{f.suffix}")
                if out.resolve() == f.resolve() and not args.overwrite:
                    print(f"건너뜀: 원본과 같은 경로입니다 (덮어쓰려면 --overwrite): {out}", file=sys.stderr); fail += 1; continue
                if out.exists() and not args.overwrite:
                    print(f"건너뜀: 이미 존재합니다 (덮어쓰려면 --overwrite): {out}", file=sys.stderr); fail += 1; continue
                out.parent.mkdir(parents=True, exist_ok=True)
                save_kw = {}
                if out.suffix.lower() in (".jpg", ".jpeg", ".webp"):
                    save_kw["quality"] = args.quality
                if out.suffix.lower() in (".jpg", ".jpeg") and resized.mode in ("RGBA", "LA", "P"):
                    resized = resized.convert("RGB")
                resized.save(out, **save_kw)
                print(f"{f} ({im.width}x{im.height}) -> {out} ({nw}x{nh})")
                ok += 1
        except Exception as e:
            print(f"오류: {f}: {e}", file=sys.stderr); fail += 1
    print(f"\n완료: {ok}개 성공, {fail}개 실패/건너뜀")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
