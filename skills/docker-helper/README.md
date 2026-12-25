# Docker Helper — Dockerfile·Compose

## 설명

작고 재현 가능한 Dockerfile과 docker compose 구성을 만들고 빌드·실행 문제를 진단한다.

이 스킬은 AI 에이전트가 해당 작업을 일관된 절차로 수행하도록 돕는 지침 문서입니다.
진행 방법, 출력 형식, 원칙, 예시를 포함하며, 특정 개인이나 조직에 종속되지 않습니다.

## 포함 파일

- `SKILL.md` — 스킬 본문 (프론트매터: name, description, author)
- `README.md` — 이 문서

## 설치법

1. 이 폴더(`docker-helper/`)를 사용하는 에이전트의 스킬 디렉터리에 복사합니다.
   예: `cp -r docker-helper ~/.config/agent/skills/` (경로는 사용하는 도구에 맞게 조정)
2. 에이전트를 다시 시작하거나 스킬 목록을 새로고침합니다.
3. 스킬 목록에 `docker-helper`가 보이는지 확인합니다.

복사 대신 심볼릭 링크를 써도 됩니다: `ln -s "$PWD/docker-helper" <스킬-디렉터리>/docker-helper`

## 사용법

작업 요청 시 스킬 이름을 언급하거나, 아래처럼 자연어로 요청하면 됩니다.

> Node 20 API + PostgreSQL 로컬 개발 환경

에이전트는 `SKILL.md`의 진행 방법과 출력 형식을 따라 답합니다.
입력 정보가 부족하면 결과에 영향을 주는 항목부터 되묻습니다.

## 라이선스 / 주의

- 자유롭게 수정해 자기 환경에 맞게 쓰세요.
- 보안·법률·운영 관련 판단은 최종적으로 담당자가 검토해야 합니다.
