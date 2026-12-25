# 대량 이름변경

author: ?

## 설명

접두사/접미사/번호/문자열·정규식 치환으로 파일 이름을 한꺼번에 바꿉니다. 기본은 미리보기이며 --apply를 줘야 실행됩니다. 충돌 시 건너뜁니다.

표준 라이브러리만 사용하며 Python 3.8 이상에서 동작합니다. 자세한 옵션은 `python3 main.py --help`를 참고하세요.

## 사용법 예시

```bash
python3 main.py ./photos --pattern '*.jpg' --prefix 여행_ --number
python3 main.py . --replace old new --apply
python3 main.py . --regex '\s+' '_' --lower --apply
```
