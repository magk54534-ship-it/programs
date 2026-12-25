#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CSV 여러 개 합치기 도구.

헤더가 같은 CSV 파일들을 하나로 합친다. 헤더가 다르면 어떤 파일이
다른지 알려주고 중단한다. --add-source 로 출처 파일명 열을 추가할 수
있고, 출력은 엑셀에서 한글이 깨지지 않는 utf-8-sig 로 저장한다.
"""
__author__ = "?"

import argparse
import csv
import sys
from pathlib import Path


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="csv-merge",
        description="헤더가 같은 CSV 파일 여러 개를 하나로 합치는 도구입니다. "
                    "출력은 utf-8-sig 인코딩으로 저장됩니다.",
        epilog="작성자: ?  예) python main.py 1월.csv 2월.csv 3월.csv -o 전체.csv "
               "/ python main.py a.csv b.csv --add-source -o merged.csv",
    )
    parser.add_argument("files", nargs="+", metavar="CSV파일",
                        help="합칠 CSV 파일들 (2개 이상 권장, 와일드카드 사용 가능)")
    parser.add_argument("-o", "--output", default="merged.csv", metavar="출력파일",
                        help="출력 파일 경로 (기본값: merged.csv)")
    parser.add_argument("--add-source", action="store_true",
                        help="각 행이 어느 파일에서 왔는지 '_source' 열을 맨 앞에 추가")
    parser.add_argument("--encoding", default=None, metavar="인코딩",
                        help="입력 인코딩 강제 지정 (기본값: utf-8-sig, cp949 순으로 자동 시도)")
    parser.add_argument("-d", "--delimiter", default=",", metavar="구분자",
                        help="구분자 (기본값: 쉼표, 탭은 '\\t')")
    return parser.parse_args(argv)


def read_csv(path, encoding, delimiter):
    """(헤더, 데이터 행 목록, 사용한 인코딩) 반환. 실패하면 예외."""
    candidates = [encoding] if encoding else ["utf-8-sig", "cp949"]
    last_exc = None
    for enc in candidates:
        try:
            with path.open(newline="", encoding=enc) as fh:
                rows = [row for row in csv.reader(fh, delimiter=delimiter) if row]
            if not rows:
                raise ValueError("빈 파일입니다 (헤더가 없음)")
            return rows[0], rows[1:], enc
        except (UnicodeDecodeError, LookupError) as exc:
            last_exc = exc
    raise last_exc


def main(argv=None):
    args = parse_args(argv)
    delimiter = "\t" if args.delimiter == r"\t" else args.delimiter
    if len(delimiter) != 1:
        print("오류: 구분자는 한 글자여야 합니다.", file=sys.stderr)
        return 1
    if len(args.files) < 2:
        print("오류: 합칠 CSV 파일을 2개 이상 지정해 주세요.", file=sys.stderr)
        return 1

    paths = [Path(name) for name in args.files]
    for path in paths:
        if not path.is_file():
            print(f"오류: 파일을 찾을 수 없습니다: {path}", file=sys.stderr)
            return 1

    output_path = Path(args.output)
    if any(p.resolve() == output_path.resolve() for p in paths):
        print(f"오류: 출력 파일({output_path})이 입력 파일과 같습니다. "
              f"다른 이름을 지정해 주세요.", file=sys.stderr)
        return 1

    base_header = None
    base_file = None
    merged_rows = []
    summary = []  # (파일명, 행 수, 인코딩)

    for path in paths:
        try:
            header, rows, used_encoding = read_csv(path, args.encoding, delimiter)
        except (OSError, UnicodeDecodeError, LookupError, csv.Error, ValueError) as exc:
            print(f"오류: CSV 파일을 읽을 수 없습니다: {path} ({exc})", file=sys.stderr)
            return 1

        header = [col.strip() for col in header]
        if base_header is None:
            base_header, base_file = header, path
        elif header != base_header:
            print(f"오류: 헤더가 일치하지 않아 중단합니다.", file=sys.stderr)
            print(f"  기준 파일: {base_file} → {base_header}", file=sys.stderr)
            print(f"  다른 파일: {path} → {header}", file=sys.stderr)
            return 1

        for row in rows:
            # 열 수가 헤더보다 적으면 빈칸으로 채우고, 많으면 그대로 둔다
            if len(row) < len(base_header):
                row = row + [""] * (len(base_header) - len(row))
            merged_rows.append([path.name] + row if args.add_source else row)
        summary.append((path.name, len(rows), used_encoding))

    out_header = ["_source"] + base_header if args.add_source else base_header
    try:
        with output_path.open("w", newline="", encoding="utf-8-sig") as fh:
            writer = csv.writer(fh, delimiter=delimiter)
            writer.writerow(out_header)
            writer.writerows(merged_rows)
    except OSError as exc:
        print(f"오류: 출력 파일을 쓸 수 없습니다: {output_path} ({exc})", file=sys.stderr)
        return 1

    print(f"합치기 완료: 파일 {len(paths)}개, 헤더 {len(base_header)}열"
          f"{' (+출처 열)' if args.add_source else ''}")
    for name, count, enc in summary:
        print(f"  {name}: {count:,}행 (입력 인코딩 {enc})")
    print(f"전체 데이터 행: {len(merged_rows):,}행")
    print(f"출력 파일: {output_path} (utf-8-sig)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
