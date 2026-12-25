#!/usr/bin/env python3
"""대출 이자 계산기 (원리금균등 / 원금균등 상환)."""

import argparse
import sys

__author__ = "?"


def schedule(principal: float, annual_rate: float, months: int,
             method: str) -> list[dict[str, float]]:
    """월별 상환 내역 목록을 만든다. 각 항목: 회차/납입액/원금/이자/잔액."""
    monthly_rate = annual_rate / 100 / 12
    rows: list[dict[str, float]] = []
    balance = principal
    if method == "원리금균등":
        if monthly_rate == 0:
            fixed_payment = principal / months
        else:
            fixed_payment = principal * monthly_rate / (1 - (1 + monthly_rate) ** -months)
    for month in range(1, months + 1):
        interest = balance * monthly_rate
        if method == "원리금균등":
            payment = fixed_payment
            principal_part = payment - interest
        else:  # 원금균등
            principal_part = principal / months
            payment = principal_part + interest
        if month == months:  # 마지막 회차는 잔액을 정확히 정리
            principal_part = balance
            payment = principal_part + interest
        balance -= principal_part
        rows.append({
            "month": month, "payment": payment, "principal": principal_part,
            "interest": interest, "balance": max(balance, 0.0),
        })
    return rows


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="loan-calculator",
        description="원리금균등/원금균등 방식의 대출 월별 상환표와 총이자를 계산합니다.",
        epilog="작성자: ?  예시: python3 main.py --principal 10000000 --annual-rate 5 --months 12",
    )
    parser.add_argument("--principal", type=float, required=True, metavar="원금",
                        help="대출 원금 (원)")
    parser.add_argument("--annual-rate", type=float, required=True, metavar="연이율",
                        help="연이율 %% (예: 5는 연 5%%)")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--months", type=int, metavar="개월", help="상환 기간 (개월)")
    group.add_argument("--years", type=float, metavar="년", help="상환 기간 (년)")
    parser.add_argument(
        "--method", choices=["원리금균등", "원금균등"], default="원리금균등",
        help="상환 방식 (기본값: 원리금균등)",
    )
    parser.add_argument("--summary-only", action="store_true",
                        help="월별 표를 생략하고 요약만 출력합니다")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    months = args.months if args.months is not None else round(args.years * 12)
    try:
        if args.principal <= 0:
            raise ValueError("원금은 0보다 커야 합니다.")
        if not 0 <= args.annual_rate <= 100:
            raise ValueError("연이율은 0~100% 사이여야 합니다.")
        if not 1 <= months <= 1200:
            raise ValueError("상환 기간은 1~1200개월 사이여야 합니다.")
    except ValueError as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1

    rows = schedule(args.principal, args.annual_rate, months, args.method)
    total_interest = sum(r["interest"] for r in rows)
    total_payment = sum(r["payment"] for r in rows)

    print(f"원금 {args.principal:,.0f}원, 연이율 {args.annual_rate:g}%, "
          f"{months}개월, {args.method} 상환")
    if not args.summary_only:
        print(f"{'회차':>4} {'납입액':>14} {'원금':>14} {'이자':>12} {'잔액':>16}")
        print("-" * 64)
        for r in rows:
            print(f"{int(r['month']):>4} {r['payment']:>14,.0f} {r['principal']:>14,.0f} "
                  f"{r['interest']:>12,.0f} {r['balance']:>16,.0f}")
        print("-" * 64)
    print(f"총 납입액: {total_payment:,.0f}원")
    print(f"총 이자:   {total_interest:,.0f}원")
    if args.method == "원리금균등":
        print(f"월 납입액: {rows[0]['payment']:,.0f}원 (마지막 회차 제외 동일)")
    else:
        print(f"첫 회차 납입액: {rows[0]['payment']:,.0f}원, "
              f"마지막 회차: {rows[-1]['payment']:,.0f}원")
    print("※ 실제 금융기관의 이자 계산 방식(일수 계산 등)과 다를 수 있는 참고용 계산입니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
