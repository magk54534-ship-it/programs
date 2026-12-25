#!/usr/bin/env python3
"""이미지를 아스키 아트로 변환. 작성자: ?"""
import argparse, sys
from pathlib import Path

CHARSETS = {
    "standard": "@%#*+=-:. ",
    "detailed": "$@B%8&WM#*oahkbdpqwmZO0QLCJUYXzcvunxrjft/\\|()1{}[]?-_+~<>i!lI;:,\"^`'. ",
    "blocks": "█▓▒░ ",
    "simple": "#. ",
}

def main():
    ap = argparse.ArgumentParser(description="이미지를 밝기 기반 아스키 아트로 변환합니다.", epilog="작성자: ?")
    ap.add_argument("input", help="입력 이미지 파일")
    ap.add_argument("--width", type=int, default=80, help="출력 너비(문자 수, 기본 80)")
    ap.add_argument("--charset", choices=sorted(CHARSETS), default="standard", help="문자 집합 (기본 standard)")
    ap.add_argument("--invert", action="store_true", help="밝기 반전 (밝은 배경/어두운 터미널용 조정)")
    ap.add_argument("-o", "--output", help="파일로 저장 (생략 시 화면 출력)")
    args = ap.parse_args()
    if args.width <= 0:
        ap.error("--width는 양수여야 합니다.")
    try:
        from PIL import Image
    except ImportError:
        print("오류: Pillow가 필요합니다. 설치: pip install Pillow", file=sys.stderr); return 1
    src = Path(args.input)
    if not src.is_file():
        print(f"오류: 파일이 없습니다: {src}", file=sys.stderr); return 1
    try:
        with Image.open(src) as im:
            gray = im.convert("L")
            # 터미널 문자는 세로가 약 2배 길므로 높이를 절반으로 보정
            height = max(1, round(gray.height / gray.width * args.width * 0.5))
            small = gray.resize((args.width, height))
            pixels = list(small.getdata())
    except Exception as e:
        print(f"오류: 이미지를 읽을 수 없습니다: {e}", file=sys.stderr); return 1
    chars = CHARSETS[args.charset]
    if args.invert:
        chars = chars[::-1]
    lines = []
    for y in range(height):
        row = pixels[y * args.width:(y + 1) * args.width]
        lines.append("".join(chars[min(len(chars) - 1, p * len(chars) // 256)] for p in row).rstrip())
    art = "\n".join(lines)
    if args.output:
        try:
            Path(args.output).write_text(art + "\n", encoding="utf-8")
        except OSError as e:
            print(f"오류: 저장 실패: {e}", file=sys.stderr); return 1
        print(f"저장 완료: {args.output} ({args.width}x{height})")
    else:
        print(art)
    return 0

if __name__ == "__main__":
    sys.exit(main())
