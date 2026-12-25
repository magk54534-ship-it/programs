# ascii-image — 이미지 아스키 아트 변환

이미지를 흑백으로 바꿔 밝기에 따라 문자로 매핑합니다. 터미널 문자 비율(세로 약 2배)을 자동 보정합니다. Pillow가 필요합니다 (`pip install Pillow`).

## 사용법

```bash
python3 main.py photo.jpg --width 100
python3 main.py photo.png --charset blocks --invert
python3 main.py photo.jpg -o art.txt
```

문자 집합: `standard`(기본), `detailed`, `blocks`, `simple`.

작성자: ?
