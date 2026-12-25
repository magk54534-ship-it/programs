#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""JSON 배열 <-> CSV 변환 도구.

입력 파일 확장자(.json/.csv)로 변환 방향을 자동 감지한다.
JSON→CSV: 객체 배열을 표로 바꾸며, 중첩 객체는 점 표기(user.name)로
평탄화하고, 없는 키는 빈칸으로 둔다.
CSV→JSON: 점 표기 열을 다시 중첩 객체로 복원한다(값은 문자열).
"""
__author__ = "?"

import argparse
import csv
import json
import sys
from pathlib import Path


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="json-csv-convert",
        description="JSON 배열과 CSV를 서로 변환하는 도구입니다. "
                    "입력 확장자로 방향을 자동 감지합니다 (.json→CSV, .csv→JSON).",
        epilog="작성자: ?  예) python main.py data.json "
               "/ python main.py data.csv -o out.json "
               "/ python main.py data.json --to csv",
    )
    parser.add_argument("input", help="입력 파일 (.json 또는 .csv)")
    parser.add_argument("-o", "--output", default=None, metavar="출력파일",
                        help="출력 파일 경로 (기본값: 입력이름에 반대 확장자)")
    parser.add_argument("--to", choices=["csv", "json"], default=None,
                        help="변환 방향 강제 지정 (기본값: 확장자로 자동 감지)")
    parser.add_argument("--encoding", default=None, metavar="인코딩",
                        help="입력 인코딩 강제 지정 (기본값: utf-8-sig, cp949 순으로 자동 시도)")
    return parser.parse_args(argv)


def read_text(path, encoding):
    raw = path.read_bytes()
    candidates = [encoding] if encoding else ["utf-8-sig", "cp949"]
    last_exc = None
    for enc in candidates:
        try:
            return raw.decode(enc), enc
        except (UnicodeDecodeError, LookupError) as exc:
            last_exc = exc
    raise last_exc


def flatten(obj, prefix="", out=None):
    """중첩 dict를 점 표기 키로 평탄화한다. list는 JSON 문자열로 담는다."""
    if out is None:
        out = {}
    if isinstance(obj, dict):
        if not obj and prefix:
            out[prefix] = ""
        for key, value in obj.items():
            new_key = f"{prefix}.{key}" if prefix else str(key)
            flatten(value, new_key, out)
    elif isinstance(obj, list):
        out[prefix] = json.dumps(obj, ensure_ascii=False)
    elif obj is None:
        out[prefix] = ""
    elif isinstance(obj, bool):
        out[prefix] = "true" if obj else "false"
    else:
        out[prefix] = obj
    return out


def unflatten(flat):
    """점 표기 키 dict를 중첩 dict로 복원한다. 빈칸 값은 건너뛴다."""
    result = {}
    for key, value in flat.items():
        if value == "" or value is None:
            continue
        parts = key.split(".")
        node = result
        for part in parts[:-1]:
            node = node.setdefault(part, {})
            if not isinstance(node, dict):
                break
        else:
            node[parts[-1]] = value
    return result


def json_to_csv(text, dst):
    """JSON 텍스트를 CSV 파일로 쓴다. (행 수, 열 목록) 반환."""
    data = json.loads(text)
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        raise ValueError("JSON 최상위가 배열(또는 객체)이어야 합니다.")
    if not data:
        raise ValueError("빈 JSON 배열이라 변환할 데이터가 없습니다.")

    flat_rows = []
    columns = []
    for index, item in enumerate(data):
        if not isinstance(item, dict):
            raise ValueError(f"배열의 {index + 1}번째 항목이 객체가 아닙니다: {item!r}")
        flat = flatten(item)
        flat_rows.append(flat)
        for key in flat:
            if key not in columns:
                columns.append(key)

    with dst.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for flat in flat_rows:
            writer.writerow({col: flat.get(col, "") for col in columns})
    return len(flat_rows), columns


def csv_to_json(text, dst):
    """CSV 텍스트를 JSON 파일로 쓴다. (행 수, 열 목록) 반환."""
    lines = text.splitlines()
    reader = csv.DictReader(lines)
    if not reader.fieldnames:
        raise ValueError("CSV 헤더를 찾을 수 없습니다 (빈 파일인지 확인하세요).")
    columns = [name.strip() for name in reader.fieldnames if name]
    records = []
    for row in reader:
        if row is None or all(v is None or v == "" for v in row.values()):
            continue
        flat = {key.strip(): value for key, value in row.items() if key}
        records.append(unflatten(flat))

    dst.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    return len(records), columns


def main(argv=None):
    args = parse_args(argv)
    src = Path(args.input)
    if not src.is_file():
        print(f"오류: 입력 파일을 찾을 수 없습니다: {src}", file=sys.stderr)
        return 1

    suffix = src.suffix.lower()
    if args.to:
        target = args.to
    elif suffix == ".json":
        target = "csv"
    elif suffix == ".csv":
        target = "json"
    else:
        print(f"오류: 확장자로 방향을 알 수 없습니다: {src} "
              f"(.json/.csv 파일이거나 --to csv|json 을 지정하세요)", file=sys.stderr)
        return 1

    if args.output:
        dst = Path(args.output)
    else:
        dst = src.with_suffix("." + target)
    if dst.resolve() == src.resolve():
        print("오류: 출력 파일이 입력 파일과 같습니다. -o 로 다른 이름을 지정해 주세요.",
              file=sys.stderr)
        return 1

    try:
        text, used_encoding = read_text(src, args.encoding)
    except (OSError, UnicodeDecodeError, LookupError) as exc:
        print(f"오류: 파일을 읽을 수 없습니다: {src} ({exc})", file=sys.stderr)
        return 1

    try:
        if target == "csv":
            count, columns = json_to_csv(text, dst)
        else:
            count, columns = csv_to_json(text, dst)
    except (ValueError, json.JSONDecodeError, csv.Error) as exc:
        print(f"오류: 변환할 수 없습니다: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"오류: 출력 파일을 쓸 수 없습니다: {dst} ({exc})", file=sys.stderr)
        return 1

    direction = "JSON → CSV" if target == "csv" else "CSV → JSON"
    print(f"변환 완료 ({direction}): {count:,}행, {len(columns)}열 {columns}")
    print(f"입력 인코딩: {used_encoding}, 출력 파일: {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
