# lotto-picker — 로또 번호 생성기

작성자: ?

1~45 중 중복 없이 6개를 뽑는 로또 번호 세트를 무작위로 생성합니다.
**통계 분석이나 당첨 예측이 아니며, 당첨을 보장하지 않습니다.**

## 사용법

```bash
python3 main.py                      # 1세트 생성
python3 main.py --sets 5             # 5세트 생성
python3 main.py --sets 3 --exclude 7,13,45   # 특정 번호 제외
python3 main.py --seed 42            # 재현 가능한 결과
python3 main.py --help               # 도움말
```

## 옵션

- `-n, --sets 개수`: 생성할 세트 수 (1~100, 기본 1)
- `-e, --exclude 번호목록`: 제외할 번호, 쉼표 구분
- `--seed 시드`: 난수 시드
