# dice-roller — 주사위 굴리기

작성자: ?

NdM 표기(예: `2d6`, `1d20+3`)로 주사위를 굴려 개별 결과와 합계를 출력합니다.

## 사용법

```bash
python3 main.py              # 1d6
python3 main.py 2d6+3        # 6면체 2개 + 보정 3
python3 main.py 1d20 --bonus 5 --repeat 3
python3 main.py --help
```

## 옵션

- `표기`: NdM[+/-보정치] (기본 1d6, 개수 1~1000, 면수 2~10000)
- `-b, --bonus 보너스`: 추가 보너스
- `-r, --repeat 횟수`: 반복 횟수 (1~100)
- `--seed 시드`: 난수 시드
