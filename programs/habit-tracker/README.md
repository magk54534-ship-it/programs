# 습관 트래커 (habit-tracker)

습관을 추가하고 매일 체크인하면 현재/최장 연속일수와 최근 7일 달성률을 보여줍니다. 기본 저장 위치는 `~/.local/share/habit-tracker/habits.json`이며 `--data`로 바꿀 수 있습니다.

## 사용법

```bash
python3 main.py add 운동
python3 main.py add 독서
python3 main.py check 운동
python3 main.py check 2 --date 2026-12-24   # 지난 날짜 체크
python3 main.py check 운동 --undo           # 체크 취소
python3 main.py list
python3 main.py stats
python3 main.py remove 운동
```
