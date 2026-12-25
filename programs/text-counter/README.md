# 글자수 세기 (text-counter)

글자수(공백 포함/제외), 단어수, 문장수, 문단수, 줄수, 예상 읽는 시간을 계산합니다.

## 사용법

```bash
python3 main.py 문서.txt
python3 main.py 문서.txt --top 10          # 자주 나온 단어
python3 main.py --text "안녕하세요. 반갑습니다!"
echo "긴 글..." | python3 main.py --stdin
```

읽는 시간은 한국어 약 500자/분 기준으로 추정합니다.
