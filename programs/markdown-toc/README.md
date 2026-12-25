# 마크다운 목차 생성기 (markdown-toc)

마크다운 헤딩(`#`~`######`)을 추출해 GitHub 방식 앵커 링크 목차를 만듭니다. 코드 블록 안의 `#`는 무시하고, 중복 제목에는 `-1`, `-2`를 붙입니다.

## 사용법

```bash
python3 main.py 문서.md                    # 목차만 화면에 출력
python3 main.py 문서.md --max-depth 2
python3 main.py 문서.md --in-place         # 파일에 직접 삽입/갱신
python3 main.py 문서.md --output 새문서.md  # 원본 유지하고 새 파일로
```

`--in-place`는 `<!-- TOC -->` … `<!-- /TOC -->` 마커가 있으면 그 사이를 교체하고, 없으면 첫 H1 제목 뒤에 삽입합니다. 다시 실행하면 목차가 갱신됩니다.
