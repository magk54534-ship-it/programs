#!/usr/bin/env python3
"""BMI / 기초대사량(BMR) / 권장 칼로리 계산기."""
__author__ = "?"

import argparse
import sys

ACTIVITY = {
    "sedentary": (1.2, "거의 운동 안 함 (좌식 생활)"),
    "light": (1.375, "가벼운 운동 (주 1~3회)"),
    "moderate": (1.55, "보통 운동 (주 3~5회)"),
    "active": (1.725, "활발한 운동 (주 6~7회)"),
    "very": (1.9, "매우 활발함 (육체노동/선수)"),
    "적음": (1.2, "거의 운동 안 함"), "가벼움": (1.375, "가벼운 운동"),
    "보통": (1.55, "보통 운동"), "많음": (1.725, "활발한 운동"),
    "매우많음": (1.9, "매우 활발함"),
}
SEX = {"male": "남성", "m": "남성", "남": "남성", "남성": "남성",
       "female": "여성", "f": "여성", "여": "여성", "여성": "여성"}


def bmi_category(bmi: float) -> str:
    # 대한비만학회 기준
    if bmi < 18.5:
        return "저체중"
    if bmi < 23:
        return "정상"
    if bmi < 25:
        return "과체중 (비만 전단계)"
    if bmi < 30:
        return "1단계 비만"
    if bmi < 35:
        return "2단계 비만"
    return "3단계 비만 (고도비만)"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="bmi-calculator",
        description="BMI, 기초대사량(BMR), 활동량별 권장 칼로리를 계산합니다.",
        epilog="작성자: ?  |  예시: main.py --height 170 --weight 65 --age 30 --sex 남 --activity 보통",
    )
    p.add_argument("--height", type=float, required=True, help="키(cm)")
    p.add_argument("--weight", type=float, required=True, help="몸무게(kg)")
    p.add_argument("--age", type=int, default=None, help="나이(세) — 기초대사량 계산에 필요")
    p.add_argument("--sex", choices=list(SEX), default=None,
                   help="성별: 남/여 또는 male/female — 기초대사량 계산에 필요")
    p.add_argument("--activity", choices=list(ACTIVITY), default="moderate",
                   help="활동량: sedentary/light/moderate/active/very 또는 적음/가벼움/보통/많음/매우많음 (기본 보통)")
    args = p.parse_args(argv)

    if not (50 <= args.height <= 280):
        print("오류: 키는 cm 단위로 입력하세요 (예: 170).", file=sys.stderr)
        return 2
    if not (10 <= args.weight <= 500):
        print("오류: 몸무게는 kg 단위로 입력하세요 (예: 65).", file=sys.stderr)
        return 2
    if args.age is not None and not (1 <= args.age <= 120):
        print("오류: 나이가 올바르지 않습니다.", file=sys.stderr)
        return 2

    height_m = args.height / 100
    bmi = args.weight / (height_m ** 2)
    low, high = 18.5 * height_m ** 2, 22.9 * height_m ** 2

    print(f"키 {args.height:g}cm / 몸무게 {args.weight:g}kg")
    print(f"BMI: {bmi:.1f} — {bmi_category(bmi)} (대한비만학회 기준)")
    print(f"정상 체중 범위: {low:.1f} ~ {high:.1f}kg")

    if args.age is None or args.sex is None:
        print("\n기초대사량과 권장 칼로리를 보려면 --age와 --sex를 함께 입력하세요.")
        return 0

    sex = SEX[args.sex]
    # Mifflin-St Jeor 공식
    bmr = 10 * args.weight + 6.25 * args.height - 5 * args.age + (5 if sex == "남성" else -161)
    factor, label = ACTIVITY[args.activity]
    tdee = bmr * factor
    print(f"\n{sex} / {args.age}세 / 활동량: {label} (계수 {factor})")
    print(f"기초대사량(BMR) : {bmr:,.0f} kcal/일")
    print(f"하루 총 소비량(TDEE): {tdee:,.0f} kcal/일")
    print(f"권장 섭취 칼로리:")
    print(f"  체중 유지 : {tdee:,.0f} kcal")
    print(f"  체중 감량 : {tdee - 500:,.0f} kcal (주 약 0.5kg 감량 목표)")
    print(f"  체중 증가 : {tdee + 300:,.0f} kcal (주 약 0.3kg 증가 목표)")
    print("\n※ 참고용 추정치입니다. 건강 상태에 따라 전문가 상담을 권장합니다.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
