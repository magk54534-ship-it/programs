# 19. 단위 변환기 (unit-converter)

길이·무게·온도·데이터·속도 단위를 변환합니다. 한국어 단위 이름도 사용할 수 있습니다.

- 작성자: ?
- 요구 사항: Python 3.8+ (표준 라이브러리만 사용)

## 사용법

```bash
python main.py 100 km mi          # 100km → 마일
python main.py 36.5 c f           # 섭씨 → 화씨
python main.py 1 기가바이트 메가바이트
python main.py 60 km/h m/s
python main.py --list             # 지원 단위 목록
```

## 옵션 / 참고

- 길이 mm/cm/m/km/in/ft/yd/mi, 무게 mg/g/kg/t/oz/lb
- 데이터 bit/b/kb/mb/gb/tb(1024 기준), 속도 m/s·km/h·mph·kn, 온도 c/f/k

자세한 도움말은 `python main.py --help` 를 참고하세요.
