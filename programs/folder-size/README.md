# 폴더 용량 분석

author: ?

## 설명

하위 폴더별·확장자별 용량 비율과 가장 큰 파일 상위 N개를 막대 그래프와 함께 보여줍니다.

표준 라이브러리만 사용하며 Python 3.8 이상에서 동작합니다. 자세한 옵션은 `python3 main.py --help`를 참고하세요.

## 사용법 예시

```bash
python3 main.py ~/Downloads
python3 main.py . -n 20
python3 main.py . --json
```
