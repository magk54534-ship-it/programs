# typing-test — 타자 연습

작성자: ?

내장 문장(한국어·영어)을 제시하고, 입력 시간과 정확도를 측정해 분당 글자 수와 WPM을 계산합니다.

## 사용법

```bash
python3 main.py                  # 무작위 문장으로 연습
python3 main.py --list           # 내장 문장 목록
python3 main.py --index 1        # 1번 문장 선택
python3 main.py --sentence "연습할 문장"
python3 main.py --help
```

## 옵션

- `--list`: 내장 문장 목록 출력
- `--sentence 문장`: 직접 문장 지정
- `--index 번호`: 내장 문장 번호 선택
- `--seed 시드`: 무작위 선택 시드
