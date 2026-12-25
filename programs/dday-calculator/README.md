# D-day 계산기 (dday-calculator)

D-day, 두 날짜의 차이, 요일, 며칠 뒤/전 날짜를 계산합니다. 표준 라이브러리만 사용합니다.

## 사용법

```bash
python3 main.py dday 2026-12-25 --title 크리스마스
python3 main.py dday 2027-01-01 --base 2026-12-25
python3 main.py after 100                 # 오늘부터 100일 뒤
python3 main.py after -7 --base 2026-12-25 # 기준일 7일 전
python3 main.py diff 2026-01-01 2026-12-25
python3 main.py weekday 2026-12-25
python3 main.py --help
```

날짜 형식: `2026-12-25`, `2026/12/25`, `20261225`, `오늘`/`내일`/`어제`를 지원합니다.
