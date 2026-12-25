# loan-calculator — 대출 이자 계산

작성자: ?

원리금균등/원금균등 상환 방식의 월별 상환표와 총이자를 계산합니다.
실제 금융기관의 일수 계산 방식과 다를 수 있는 참고용 계산입니다.

## 사용법

```bash
python3 main.py --principal 10000000 --annual-rate 5 --months 12
python3 main.py --principal 50000000 --annual-rate 4.5 --years 5 --method 원금균등
python3 main.py --principal 10000000 --annual-rate 5 --months 12 --summary-only
python3 main.py --help
```

## 옵션

- `--principal 원금`: 대출 원금 (필수)
- `--annual-rate 연이율`: 연이율 % (필수)
- `--months 개월` / `--years 년`: 상환 기간 (둘 중 하나 필수)
- `--method 원리금균등|원금균등`: 상환 방식 (기본 원리금균등)
- `--summary-only`: 월별 표 생략
