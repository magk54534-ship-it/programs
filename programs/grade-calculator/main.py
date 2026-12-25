#!/usr/bin/env python3
"""학점(GPA) 계산기.

과목별 등급과 학점으로 가중 평균 평점을 계산하고,
목표 평점에 도달하기 위해 남은 학점에서 필요한 평균을 역산한다.
"""

import argparse
import sys

__author__ = "?"

GRADE_POINTS = {
    "A+": 4.5, "A": 4.0, "A0": 4.0, "B+": 3.5, "B": 3.0, "B0": 3.0,
    "C+": 2.5, "C": 2.0, "C0": 2.0, "D+": 1.5, "D": 1.0, "D0": 1.0,
    "F": 0.0,
}


def parse_grades(text: str) -> list[tuple[str, str, float]]:
    """'수학:A+:3,영어:B:2' 형식을 (과목, 등급, 학점) 목록으로 변환한다."""
    courses: list[tuple[str, str, float]] = []
    for chunk in text.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        parts = [p.strip() for p in chunk.split(":")]
        if len(parts) != 3:
            raise ValueError(f"과목 형식이 잘못됐습니다: '{chunk}' (예: 수학:A+:3)")
        name, grade, credits_text = parts
        grade = grade.upper()
        if grade not in GRADE_POINTS:
            allowed = ", ".join(GRADE_POINTS)
            raise ValueError(f"알 수 없는 등급 '{grade}'입니다. 사용 가능: {allowed}")
        try:
            credits = float(credits_text)
        except ValueError:
            raise ValueError(f"학점 '{credits_text}'는 숫자가 아닙니다.") from None
        if credits <= 0:
            raise ValueError(f"{name}의 학점은 0보다 커야 합니다.")
        courses.append((name, grade, credits))
    if not courses:
        raise ValueError("과목이 하나도 입력되지 않았습니다.")
    return courses


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="grade-calculator",
        description="학점 가중 평균 평점(GPA)을 계산하고 목표 학점을 역산합니다. (4.5 만점)",
        epilog="작성자: ?  예시: python3 main.py --grades \"수학:A+:3,영어:B+:2\" --target-gpa 4.0 --remaining-credits 18",
    )
    parser.add_argument(
        "--grades", required=True, metavar="과목목록",
        help="쉼표로 구분한 '과목:등급:학점' 목록 (예: 수학:A+:3,영어:B:2)",
    )
    parser.add_argument("--target-gpa", type=float, default=None, metavar="목표",
                        help="목표 평점 (역산하려면 --remaining-credits도 필요)")
    parser.add_argument("--remaining-credits", type=float, default=None, metavar="학점",
                        help="남은 수강 예정 학점 (목표 역산용)")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        courses = parse_grades(args.grades)
        if (args.target_gpa is None) != (args.remaining_credits is None):
            raise ValueError("--target-gpa와 --remaining-credits는 함께 지정해야 합니다.")
        if args.target_gpa is not None:
            if not 0 <= args.target_gpa <= 4.5:
                raise ValueError("목표 평점은 0~4.5 사이여야 합니다.")
            if args.remaining_credits <= 0:
                raise ValueError("남은 학점은 0보다 커야 합니다.")
    except ValueError as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1

    total_credits = sum(c for _, _, c in courses)
    weighted = sum(GRADE_POINTS[g] * c for _, g, c in courses)
    gpa = weighted / total_credits

    print(f"{'과목':<16} {'등급':<5} {'학점':>6} {'평점':>6}")
    print("-" * 38)
    for name, grade, credits in courses:
        print(f"{name:<16} {grade:<5} {credits:>6g} {GRADE_POINTS[grade]:>6.1f}")
    print("-" * 38)
    print(f"총 학점: {total_credits:g}, 가중 평균 평점(GPA): {gpa:.2f} / 4.5")

    if args.target_gpa is not None:
        needed_total = args.target_gpa * (total_credits + args.remaining_credits)
        needed_avg = (needed_total - weighted) / args.remaining_credits
        print(f"\n목표 평점 {args.target_gpa:.2f} 도달 역산 "
              f"(남은 {args.remaining_credits:g}학점):")
        if needed_avg <= 0:
            print("  이미 목표를 달성했습니다. 남은 과목을 모두 F 받아도 목표를 유지합니다.")
        elif needed_avg > 4.5:
            max_gpa = (weighted + 4.5 * args.remaining_credits) / (
                total_credits + args.remaining_credits)
            print(f"  필요한 평균 {needed_avg:.2f}는 4.5를 넘어 도달할 수 없습니다. "
                  f"최대 가능 평점은 {max_gpa:.2f}입니다.")
        else:
            print(f"  남은 과목에서 평균 {needed_avg:.2f} 이상을 받아야 합니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
