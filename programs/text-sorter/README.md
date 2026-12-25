# 11. 텍스트 줄 정렬기 (text-sorter)

파일 또는 표준 입력의 줄들을 사전순·길이순으로 정렬하고, 중복 제거와 역순 정렬을 지원합니다.

- 작성자: ?
- 요구 사항: Python 3.8+ (표준 라이브러리만 사용)

## 사용법

```bash
python main.py names.txt                 # 사전순 정렬
python main.py names.txt --unique        # 중복 줄 제거 후 정렬
python main.py names.txt --by-length -r  # 길이순 역순 정렬
printf 'b\na\nb\n' | python main.py -u -i  # 표준 입력, 중복 제거
python main.py names.txt -o sorted.txt   # 파일로 저장
```

## 옵션 / 참고

- `-r/--reverse` 역순, `-u/--unique` 중복 제거, `-l/--by-length` 길이순
- `-i/--ignore-case` 대소문자 무시, `--strip-empty` 빈 줄 제거, `--strip` 앞뒤 공백 제거

자세한 도움말은 `python main.py --help` 를 참고하세요.
