# 플래시카드 (study-flashcard)

카드를 덱별로 추가하고 퀴즈를 풀면 카드별/누적 정답률이 기록됩니다. 기본 저장 위치는 `~/.local/share/study-flashcard/cards.json`이며 `--data`로 바꿀 수 있습니다.

## 사용법

```bash
python3 main.py add apple 사과 --deck 영어
python3 main.py add "대한민국의 수도는?" 서울
python3 main.py list --deck 영어
python3 main.py quiz --shuffle --count 10
python3 main.py quiz --weak       # 정답률 낮은 카드부터
python3 main.py stats
python3 main.py delete 1
```

퀴즈 중 `q`를 입력하면 종료합니다.
