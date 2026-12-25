# 가계부 (expense-tracker)

수입/지출을 기록하고 월별·카테고리별 요약과 CSV 내보내기를 제공합니다. 기본 저장 위치는 `~/.local/share/expense-tracker/expenses.json`이며 `--data`로 바꿀 수 있습니다.

## 사용법

```bash
python3 main.py add 12000 식비 --memo 점심
python3 main.py add 3000000 월급 --income --date 2026-12-25
python3 main.py list --month 2026-12
python3 main.py summary               # 전체 + 월별 + 카테고리별
python3 main.py summary --month 2026-12
python3 main.py export ~/가계부.csv
python3 main.py remove 1
```
