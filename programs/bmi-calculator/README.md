# BMI 계산기 (bmi-calculator)

BMI(대한비만학회 기준), 정상 체중 범위, 기초대사량(Mifflin-St Jeor), 활동량별 하루 소비 칼로리와 권장 섭취량을 계산합니다.

## 사용법

```bash
python3 main.py --height 170 --weight 65
python3 main.py --height 170 --weight 65 --age 30 --sex 남 --activity 보통
python3 main.py --height 160 --weight 55 --age 28 --sex 여 --activity light
```

활동량: `sedentary/light/moderate/active/very` 또는 `적음/가벼움/보통/많음/매우많음`.
