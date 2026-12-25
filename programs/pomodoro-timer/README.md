# 뽀모도로 타이머 (pomodoro-timer)

작업/휴식 사이클을 진행률 막대와 카운트다운으로 보여줍니다. Ctrl+C로 중단할 수 있습니다.

## 사용법

```bash
python3 main.py                          # 25분 작업 / 5분 휴식 / 4사이클
python3 main.py --work 50 --break 10 --cycles 3
python3 main.py --short --cycles 2       # 테스트 모드 (몇 초 만에 완료)
python3 main.py --work-seconds 10 --break-seconds 3 --cycles 2 --no-bell
python3 main.py --help
```

`--short`는 동작 확인용으로 작업 3초/휴식 2초(기본값 기준)로 줄여 실행합니다.
