# calculator-plus — 안전한 계산기

작성자: ?

`eval`을 쓰지 않고 `ast` 모듈로 파싱해 허용된 연산·함수·변수만 평가합니다.

지원: `+ - * / // % **`, 괄호, 상수 `pi`/`e`/`tau`,
함수 `sqrt log log10 log2 exp sin cos tan asin acos atan abs round floor ceil min max`,
`--var`로 지정하는 변수.

## 사용법

```bash
python3 main.py "2 + 3 * 4"
python3 main.py "sqrt(x) + log10(100)" --var x=16
python3 main.py "sin(pi / 2) + 2 ** 10"
python3 main.py --help
```

## 옵션

- `수식`: 계산할 수식 (따옴표로 감싸기)
- `--var 이름=값`: 변수 지정, 여러 번 사용 가능
