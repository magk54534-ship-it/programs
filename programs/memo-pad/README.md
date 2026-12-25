# 메모 관리 (memo-pad)

제목·본문·태그가 있는 메모를 JSON으로 저장하고 검색합니다. 기본 저장 위치는 `~/.local/share/memo-pad/memos.json`이며 `--data`로 바꿀 수 있습니다.

## 사용법

```bash
python3 main.py add "회의 메모" --body "내일 오전 10시, 안건은 예산" --tag 업무
python3 main.py add "아이디어"          # 본문은 표준입력으로 입력
python3 main.py list
python3 main.py list --tag 업무
python3 main.py search 예산
python3 main.py show 1
python3 main.py delete 1
```
