# 할일 관리 (todo-manager)

우선순위(높음/보통/낮음)와 마감일을 지원하는 할일 목록입니다. 데이터는 기본적으로 `~/.local/share/todo-manager/todos.json`에 저장되며, `--data`로 경로를 바꿀 수 있습니다.

## 사용법

```bash
python3 main.py add "보고서 제출" --priority 높음 --due 2026-12-31
python3 main.py add "장보기"
python3 main.py list              # 미완료만, 우선순위순
python3 main.py list --all --sort due
python3 main.py done 1            # 완료 (--undo 로 취소)
python3 main.py remove 2
python3 main.py clear-done
python3 main.py --data /tmp/my.json list   # 데이터 파일 지정
```
