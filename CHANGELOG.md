# 변경 기록

## 0.2.0

- **폴더 구조 변경**: `core/`·`stacks/` 를 없애고 `common/`(공통), `android/`, `backend/`(비어 있음)로 나눔. 각 폴더는 프로젝트 루트와 같은 모양이라 그대로 복사함
- **템플릿 제거**: `AGENTS.md.template`, 빈 `HANDOFF`·`WORK_LOG`·`ENVIRONMENT` 와 `install.sh`·`update.sh` 를 없앰. 문서 형식은 `AI_RULES.md` 4장에 설명하고 AI 가 처음 필요할 때 만듦
- 공통 규칙에 추가: 파일 전체 재작성 금지(부분 수정), UTF-8, 커밋 메시지 형식
- 안드로이드 추가: `docs/AI_RULES_ANDROID.md`, `.editorconfig`, `local.properties.example`, `check-comments.py`, `check-var.py`, `full-check.sh`
- `check-comments.py` 수정(원본 프로젝트의 검사기에서 고침): `class A(val b: String)` 처럼 클래스와 생성자를 한 줄에 쓰면 익명 객체로 오인해 검사를 건너뛰던 것, 여러 줄 `@Annotation(...)` 위의 주석을 못 찾던 것

## 0.1.0

- 첫 버전. `AI_RULES.md`(공통 규칙), `AGENTS.md` 틀, `HANDOFF`·`WORK_LOG`·`ENVIRONMENT` 틀, `install.sh`·`update.sh`·`check-docs.sh`
