#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CSV 요약 통계 도구.

행/열 수, 열별 결측 개수, 숫자 열의 평균·최소·최대·합·표준편차를 보여준다.
"""
__author__ = "?"

import argparse
import csv
import statistics
import sys
from pathlib import Path


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="csv-stats",
        description="CSV 파일의 요약 통계를 보여주는 도구입니다.",
        epilog="작성자: ?  예) python main.py sales.csv / python main.py data.tsv --delimiter '\\t'",
    )
    parser.add_argument("file", help="분석할 CSV 파일")
    parser.add_argument("-d", "--delimiter", default=",",
                        help="구분자 (기본값: 쉼표, 탭은 '\\t')")
    parser.add_argument("--encoding", default="utf-8-sig",
                        help="파일 인코딩 (기본값: utf-8-sig, 엑셀 한글 파일은 cp949 시도)")
    parser.add_argument("--no-header", action="store_true",
                        help="첫 줄을 헤더가 아닌 데이터로 취급")
    return parser.parse_args(argv)


def to_number(value):
    try:
        return float(value.replace(",", ""))
    except (ValueError, AttributeError):
        return None


def fmt(number):
    if number == int(number) and abs(number) < 1e15:
        return f"{int(number):,}"
    return f"{number:,.4g}"


def main(argv=None):
    args = parse_args(argv)
    delimiter = "\t" if args.delimiter == r"\t" else args.delimiter
    if len(delimiter) != 1:
        print("오류: 구분자는 한 글자여야 합니다.", file=sys.stderr)
        return 2

    path = Path(args.file)
    if not path.is_file():
        print(f"오류: 파일을 찾을 수 없습니다: {path}", file=sys.stderr)
        return 1

    try:
        with path.open(newline="", encoding=args.encoding) as fh:
            rows = [row for row in csv.reader(fh, delimiter=delimiter) if row]
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        print(f"오류: CSV를 읽지 못했습니다: {exc}", file=sys.stderr)
        print("힌트: 인코딩 문제라면 --encoding cp949 를 시도해 보세요.", file=sys.stderr)
        return 1

    if not rows:
        print("오류: CSV 파일이 비어 있습니다.", file=sys.stderr)
        return 1

    if args.no_header:
        width = max(len(row) for row in rows)
        headers = [f"열{i + 1}" for i in range(width)]
        data_rows = rows
    else:
        headers = rows[0]
        data_rows = rows[1:]
        width = len(headers)

    print(f"파일: {path}")
    print(f"행 수: 데이터 {len(data_rows)}행 / 열 수: {width}열")
    print("=" * 72)

    for idx, header in enumerate(headers):
        values = [(row[idx].strip() if idx < len(row) else "") for row in data_rows]
        missing = sum(1 for v in values if v == "")
        present = [v for v in values if v != ""]
        numbers = [n for n in (to_number(v) for v in present) if n is not None]
        unique = len(set(present))

        print(f"\n[{idx + 1}] {header or '(이름 없음)'}")
        print(f"    값 {len(present)}개 · 결측 {missing}개 · 서로 다른 값 {unique}개")
        if numbers and len(numbers) == len(present):
            print(f"    숫자 열: 합 {fmt(sum(numbers))} · 평균 {fmt(statistics.fmean(numbers))} · "
                  f"중앙값 {fmt(statistics.median(numbers))}")
            print(f"             최소 {fmt(min(numbers))} · 최대 {fmt(max(numbers))}", end="")
            if len(numbers) > 1:
                print(f" · 표준편차 {fmt(statistics.pstdev(numbers))}")
            else:
                print()
        elif numbers:
            print(f"    숫자 {len(numbers)}개 / 문자 {len(present) - len(numbers)}개 (혼합 열)")
            print(f"    예시 값: {', '.join(present[:3])}")
        elif present:
            print(f"    문자 열 · 예시 값: {', '.join(present[:3])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
