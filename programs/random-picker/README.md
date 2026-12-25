# random-picker — 랜덤 추첨

작성자: ?

항목 목록에서 가중치를 적용해 무작위로 뽑습니다. 항목은 명령행이나 파일(한 줄에 하나)로 줄 수 있습니다.

## 사용법

```bash
python3 main.py 사과 바나나 포도 --count 2
python3 main.py A B C --weights 3,1,1          # A가 3배 확률
python3 main.py --file items.txt --count 3
python3 main.py 동전 앞 뒤 --count 5 --allow-duplicates
python3 main.py --help
```

## 옵션

- `-f, --file 파일`: 항목 파일 (한 줄에 하나)
- `-w, --weights 가중치`: 항목 순서대로 쉼표 구분, 모두 양수
- `-n, --count 개수`: 뽑을 개수 (기본 1)
- `--allow-duplicates`: 중복 뽑기 허용 (기본은 중복 없음)
- `--seed 시드`: 난수 시드
