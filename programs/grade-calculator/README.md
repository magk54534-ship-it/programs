# grade-calculator — 학점 계산

작성자: ?

과목별 등급(A+ 4.5 ~ F 0.0)과 학점으로 가중 평균 평점(GPA)을 계산하고,
목표 평점 도달에 필요한 남은 과목 평균을 역산합니다.

## 사용법

```bash
python3 main.py --grades "수학:A+:3,영어:B+:2,체육:A:1"
python3 main.py --grades "수학:A+:3,영어:B:2" --target-gpa 4.0 --remaining-credits 18
python3 main.py --help
```

## 옵션

- `--grades 과목목록`: 쉼표로 구분한 `과목:등급:학점` (필수)
- `--target-gpa 목표`: 목표 평점 0~4.5 (역산용)
- `--remaining-credits 학점`: 남은 학점 (역산용, 목표와 함께 지정)
