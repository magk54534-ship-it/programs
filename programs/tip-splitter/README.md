# tip-splitter — 더치페이 계산

작성자: ?

팁을 포함한 총액을 인원수대로 나누고, 1인당 금액을 지정 단위로 올림해 부족하지 않게 계산합니다.

## 사용법

```bash
python3 main.py 85000 --people 4 --tip-percent 10 --round-unit 100
python3 main.py 30000 --people 3
python3 main.py --help
```

## 옵션

- `금액`: 팁 전 총 금액 (원)
- `-p, --people 인원`: 인원수 (기본 2)
- `-t, --tip-percent 퍼센트`: 팁 비율 % (기본 0)
- `-r, --round-unit 단위`: 1인당 올림 단위, 원 (기본 100)
