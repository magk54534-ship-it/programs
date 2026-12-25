---
name: docker-helper
description: 작고 재현 가능한 Dockerfile과 docker compose 구성을 만들고 빌드·실행 문제를 진단한다
author: "?"
---

# Docker Helper — Dockerfile·Compose

작고 재현 가능한 Dockerfile과 docker compose 구성을 만들고 빌드·실행 문제를 진단한다.

## 언제 쓰는가
- 앱을 컨테이너 이미지로 만들 때
- 로컬 개발용 compose(앱+DB+캐시)를 구성할 때
- 이미지가 크거나 빌드가 느리거나 캐시가 안 먹을 때

## 입력으로 받을 것
- 언어/런타임과 버전, 빌드·실행 명령
- 필요한 환경 변수와 포트, 볼륨
- 외부 서비스(DB, Redis 등)와 헬스체크 요구
- 배포 환경(단일 서버, CI 등)

정보가 부족하면 가정으로 메우지 말고, 결과에 영향을 주는 항목만 골라 먼저 묻는다.

## 진행 방법
1. 베이스 이미지를 공식·슬림 태그로 고정한다(latest 금지).
2. 의존성 파일을 먼저 복사해 레이어 캐시를 살린다.
3. 멀티스테이지 빌드로 빌드 도구와 런타임을 분리한다.
4. 비루트 사용자를 만들고 작업 디렉터리 권한을 맞춘다.
5. .dockerignore로 node_modules, .git, 비밀 파일을 제외한다.
6. compose에는 서비스별 healthcheck와 depends_on condition을 둔다.
7. 환경 변수는 .env.example로 문서화하고 실제 비밀은 넣지 않는다.
8. docker compose config와 빌드 후 이미지 크기로 검증한다.

## 출력 형식

아래 구조를 기본으로 하되, 질문이 좁으면 해당 부분만 답한다.

## Dockerfile
```dockerfile
FROM ...
```
## compose.yaml
```yaml
services: ...
```
## 실행 방법
빌드/기동/로그/종료 명령
## 설계 메모
캐시, 보안, 볼륨, 네트워크
## 트러블슈팅
흔한 오류와 확인 명령

## 원칙
- 이미지 안에 비밀을 굽지 않는다.
- 한 컨테이너에 한 프로세스를 원칙으로 한다.
- 태그는 재현 가능하게 고정하고 정기적으로 갱신한다.
- 루트 실행은 피한다.

## 예시

### 입력 예시

Node 20 API + PostgreSQL 로컬 개발 환경

### 출력 예시 (요약)

node:20-alpine 멀티스테이지, npm ci 캐시 레이어, compose에 db healthcheck(pg_isready)와 api depends_on: condition: service_healthy.

## 주의 / 한계
- 볼륨 삭제(down -v)는 데이터 소실임을 경고한다.
- 호스트 포트 충돌 시 매핑 변경 방법을 안내한다.

## 마무리 체크리스트

- [ ] 입력 전제와 가정을 명시했는가
- [ ] 출력 형식을 지켰는가
- [ ] 예시나 검증 방법으로 결과를 확인할 수 있는가
- [ ] 위험하거나 되돌리기 어려운 조치는 경고했는가
