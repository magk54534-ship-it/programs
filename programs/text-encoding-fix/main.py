#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""한글 깨진 텍스트 인코딩 변환 도구.

파일 바이트를 utf-8 / cp949 / euc-kr / latin1 후보로 각각 디코딩해 보고
한글 비율·깨진 문자 등을 점수화해 가장 그럴듯한 인코딩을 추정한다.
--check 로 검사만 하거나, --to 로 지정 인코딩(기본 utf-8)으로 변환한다.
"""
__author__ = "?"

import argparse
import shutil
import sys
from pathlib import Path

CANDIDATES = ["utf-8", "cp949", "euc-kr", "latin1"]


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="text-encoding-fix",
        description="한글 텍스트 파일의 인코딩을 추정하고 변환하는 도구입니다. "
                    "깨져 보이는 파일이 어떤 인코딩인지 검사하거나 UTF-8 등으로 바꿉니다.",
        epilog="작성자: ?  예) python main.py 깨진파일.txt --check "
               "/ python main.py old.txt --to utf-8 --backup "
               "/ python main.py old.txt -o new.txt",
    )
    parser.add_argument("file", help="검사/변환할 텍스트 파일")
    parser.add_argument("--to", default="utf-8", metavar="인코딩",
                        help="변환할 대상 인코딩 (기본값: utf-8)")
    parser.add_argument("--from", dest="from_encoding", default=None, metavar="인코딩",
                        help="원본 인코딩 강제 지정 (기본값: 자동 추정)")
    parser.add_argument("--check", action="store_true",
                        help="변환하지 않고 인코딩 추정 결과만 보여줍니다")
    parser.add_argument("-o", "--output", default=None, metavar="출력파일",
                        help="출력 파일 경로 (기본값: 원본 파일을 덮어씀)")
    parser.add_argument("--backup", action="store_true",
                        help="덮어쓰기 전에 원본을 .bak 파일로 백업합니다")
    return parser.parse_args(argv)


def score_text(text):
    """디코딩된 텍스트가 '정상 한글 텍스트'일 그럴듯함을 점수화한다. 높을수록 좋음."""
    if not text:
        return 0.0
    hangul = sum(1 for ch in text if "가" <= ch <= "힣")
    jamo = sum(1 for ch in text if "ㄱ" <= ch <= "ㅣ")
    ascii_printable = sum(1 for ch in text if 32 <= ord(ch) < 127 or ch in "\n\r\t")
    replacement = text.count("�")  # 디코딩 실패 대체 문자
    control = sum(1 for ch in text if ord(ch) < 32 and ch not in "\n\r\t")
    # latin1로 잘못 읽은 한글은 À~ÿ 구간 문자가 잔뜩 생긴다
    latin_suspicious = sum(1 for ch in text if "À" <= ch <= "ÿ")
    score = hangul * 3 + jamo * 1 + ascii_printable * 0.5
    score -= replacement * 10 + control * 10 + latin_suspicious * 2
    return score / len(text)


def estimate_encoding(raw):
    """후보 인코딩별 (인코딩, 점수, 텍스트 또는 None) 목록을 점수 내림차순으로 반환."""
    results = []
    for enc in CANDIDATES:
        # UTF-8 BOM이 있으면 utf-8-sig로 읽어 BOM을 제거한다
        decode_enc = "utf-8-sig" if enc == "utf-8" and raw.startswith(b"\xef\xbb\xbf") else enc
        try:
            text = raw.decode(decode_enc)
        except (UnicodeDecodeError, LookupError):
            results.append((enc, None, None))
            continue
        results.append((enc, score_text(text), text))
    # 디코딩 성공한 후보를 점수순으로, 실패한 후보는 뒤로
    results.sort(key=lambda item: (item[1] is not None, item[1] or 0), reverse=True)
    return results


def preview(text, limit=60):
    one_line = " ".join(text.split())
    return one_line[:limit] + ("…" if len(one_line) > limit else "")


def main(argv=None):
    args = parse_args(argv)
    path = Path(args.file)
    if not path.is_file():
        print(f"오류: 파일을 찾을 수 없습니다: {path}", file=sys.stderr)
        return 1

    try:
        raw = path.read_bytes()
    except OSError as exc:
        print(f"오류: 파일을 읽을 수 없습니다: {path} ({exc})", file=sys.stderr)
        return 1

    if not raw:
        print("오류: 빈 파일이라 인코딩을 추정할 수 없습니다.", file=sys.stderr)
        return 1

    results = estimate_encoding(raw)
    best_enc, best_score, best_text = results[0]

    print(f"파일: {path} ({len(raw):,}바이트)")
    print("인코딩 후보 점수 (높을수록 그럴듯함):")
    for enc, score, text in results:
        if score is None:
            print(f"  {enc:<8} 디코딩 실패")
        else:
            mark = " ← 추정" if enc == best_enc and not args.from_encoding else ""
            print(f"  {enc:<8} 점수 {score:6.3f}  미리보기: {preview(text)!r}{mark}")

    if args.from_encoding:
        try:
            source_text = raw.decode(args.from_encoding)
            source_enc = args.from_encoding
        except (UnicodeDecodeError, LookupError) as exc:
            print(f"오류: 지정한 인코딩({args.from_encoding})으로 읽을 수 없습니다: {exc}",
                  file=sys.stderr)
            return 1
    else:
        source_enc, source_text = best_enc, best_text

    print(f"원본 인코딩: {source_enc}")

    if args.check:
        print("검사만 수행했습니다. 변환하려면 --check 없이 다시 실행하세요.")
        return 0

    # 대상 인코딩으로 인코딩 가능한지 먼저 확인
    try:
        converted = source_text.encode(args.to)
    except (UnicodeEncodeError, LookupError) as exc:
        print(f"오류: 대상 인코딩({args.to})으로 변환할 수 없습니다: {exc}", file=sys.stderr)
        return 1

    dst = Path(args.output) if args.output else path
    same_file = dst.resolve() == path.resolve()

    if same_file and source_enc.lower().replace("_", "-") == args.to.lower().replace("_", "-"):
        print(f"이미 {args.to} 인코딩으로 추정되어 변환을 건너뜁니다. "
              f"강제로 변환하려면 --from 옵션을 지정하세요.")
        return 0

    if same_file and args.backup:
        backup_path = path.with_name(path.name + ".bak")
        try:
            shutil.copy2(path, backup_path)
        except OSError as exc:
            print(f"오류: 백업 파일을 만들 수 없습니다: {backup_path} ({exc})", file=sys.stderr)
            return 1
        print(f"백업 완료: {backup_path}")

    try:
        dst.write_bytes(converted)
    except OSError as exc:
        print(f"오류: 출력 파일을 쓸 수 없습니다: {dst} ({exc})", file=sys.stderr)
        return 1

    print(f"변환 완료: {source_enc} → {args.to}, 출력 파일: {dst} ({len(converted):,}바이트)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
