#!/usr/bin/env python3
"""로그 파일 분석 도구. 작성자: ?"""
import argparse, re, sys
from collections import Counter
from pathlib import Path

LEVELS = ["TRACE", "DEBUG", "INFO", "WARN", "WARNING", "ERROR", "CRITICAL", "FATAL"]
LEVEL_RE = re.compile(r"\b(" + "|".join(LEVELS) + r")\b", re.IGNORECASE)
TIME_RE = re.compile(r"\b([01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?\b")

def normalize(msg):
    msg = re.sub(r"\d+", "#", msg)          # 숫자( id, 시간 등) 일반화
    msg = re.sub(r"\s+", " ", msg).strip()
    return msg[:120]

def main():
    ap = argparse.ArgumentParser(description="로그의 레벨별 개수, 시간대별 분포, 키워드, 상위 에러를 분석합니다.", epilog="작성자: ?")
    ap.add_argument("file", help="로그 파일 경로")
    ap.add_argument("--keyword", action="append", default=[], help="셀 키워드 (여러 번 지정 가능, 대소문자 무시)")
    ap.add_argument("--top", type=int, default=5, help="상위 에러 메시지 개수 (기본 5)")
    ap.add_argument("--encoding", default="utf-8", help="파일 인코딩 (기본 utf-8)")
    args = ap.parse_args()
    if args.top <= 0:
        ap.error("--top은 양수여야 합니다.")
    path = Path(args.file)
    if not path.is_file():
        print(f"오류: 파일이 없습니다: {path}", file=sys.stderr); return 1
    level_count, hour_count, keyword_count = Counter(), Counter(), Counter()
    error_msgs, total, no_level = Counter(), 0, 0
    try:
        with path.open(encoding=args.encoding, errors="replace") as f:
            for line in f:
                total += 1
                m = LEVEL_RE.search(line)
                if m:
                    lvl = m.group(1).upper()
                    if lvl == "WARNING": lvl = "WARN"
                    if lvl == "FATAL": lvl = "CRITICAL"
                    level_count[lvl] += 1
                    if lvl in ("ERROR", "CRITICAL"):
                        error_msgs[normalize(line[m.end():].strip(" :|-"))] += 1
                else:
                    no_level += 1
                t = TIME_RE.search(line)
                if t:
                    hour_count[int(t.group(1))] += 1
                low = line.lower()
                for kw in args.keyword:
                    if kw.lower() in low:
                        keyword_count[kw] += 1
    except OSError as e:
        print(f"오류: 파일을 읽을 수 없습니다: {e}", file=sys.stderr); return 1
    print(f"파일: {path}  총 {total}줄 (레벨 없음 {no_level}줄)\n")
    print("[레벨별 개수]")
    for lvl in ["TRACE", "DEBUG", "INFO", "WARN", "ERROR", "CRITICAL"]:
        if level_count[lvl]:
            bar = "█" * min(40, level_count[lvl])
            print(f"  {lvl:<9} {level_count[lvl]:>6}  {bar}")
    if hour_count:
        print("\n[시간대별 개수]")
        peak = max(hour_count.values())
        for h in sorted(hour_count):
            bar = "█" * max(1, round(hour_count[h] / peak * 40))
            print(f"  {h:02d}시 {hour_count[h]:>6}  {bar}")
    if args.keyword:
        print("\n[키워드 개수]")
        for kw in args.keyword:
            print(f"  {kw}: {keyword_count[kw]}줄")
    if error_msgs:
        print(f"\n[상위 에러 메시지 Top {args.top}] (숫자는 #로 일반화)")
        for msg, cnt in error_msgs.most_common(args.top):
            print(f"  {cnt:>5}회  {msg}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
