# common-ai-rules

AI 도구(Claude Code 등)와 함께 일할 때 **프로젝트마다 반복되는 규칙과 문서 틀**을 한곳에 모은 개인 저장소입니다. 언어와 프레임워크에 상관없이 쓰는 것만 담고, 특정 프로젝트의 설정은 넣지 않습니다.

## 왜 만들었나

AI 의 대화 기록과 메모리는 PC 마다 따로라서, 이어서 일하려면 **저장소의 문서가 유일한 인수인계 수단**입니다. 이 저장소는 그 문서의 뼈대(`HANDOFF`, `WORK_LOG`, `ENVIRONMENT`)와, 어느 프로젝트에서나 지킬 규칙(`AI_RULES`)을 모아 둡니다.

## 구성

```
core/
├─ CLAUDE.md              # @AGENTS.md 한 줄
├─ AGENTS.md.template     # 프로젝트 전용 규칙 틀 (맨 위에서 AI_RULES 를 가져옴)
└─ docs/
   ├─ AI_RULES.md         # 공통 규칙 (프로젝트에서 고치지 않음, 버전 표시)
   ├─ HANDOFF.md          # 새 세션이 먼저 읽는 문서 (현재 상태만)
   ├─ WORK_LOG.md         # 날짜별 작업 기록
   └─ ENVIRONMENT.md      # 새 PC 준비
scripts/
├─ install.sh             # 프로젝트에 처음 적용
├─ update.sh              # 공통 규칙 파일만 최신으로
└─ check-docs.sh          # 문서 점검 (절대경로·비밀 값·깨진 링크·길이)
stacks/                   # 안드로이드·백엔드 등 기술별 추가 규칙 자리 (아직 비어 있음)
```

프로젝트에 적용되면 이렇게 읽힙니다: `CLAUDE.md` → `@AGENTS.md` → `@docs/AI_RULES.md`.

공통 규칙과 프로젝트 전용 규칙을 **파일로 나눈 것**이 핵심입니다. 공통 규칙이 바뀌면 `AI_RULES.md` 한 파일만 갱신하면 되고, 프로젝트 전용 내용은 `AGENTS.md` 에 남습니다.

## 쓰는 법

```bash
# 처음 적용 (이미 있는 파일은 덮어쓰지 않음)
bash scripts/install.sh <프로젝트 경로> [프로젝트 이름]

# 공통 규칙이 바뀐 뒤: 차이 확인 → 적용
bash scripts/update.sh <프로젝트 경로>
bash scripts/update.sh <프로젝트 경로> --apply

# 문서 점검 (프로젝트 폴더에서 또는 경로를 주고)
bash scripts/check-docs.sh [프로젝트 경로]
```

적용한 뒤에는 `AGENTS.md` 의 빈칸을 채우고, `docs/HANDOFF.md` 의 기준일을 적습니다. 새 세션에서는 `docs/HANDOFF.md 를 읽고 이어서 진행해 줘.` 라고 시작하면 됩니다.

## 공통 규칙 요약 (`core/docs/AI_RULES.md`)

- 대화와 문서는 한국어, 요청받은 일만 하기
- 비밀 값·실제 개인정보를 커밋·출력·문서에 쓰지 않기
- 확인하지 않은 것을 확인했다고 쓰지 않기 ("확인하지 못한 것"을 따로 적기)
- 운영 서버·외부 서비스에 허락 없이 쓰기 요청을 보내지 않기, 되돌리기 어려운 작업은 먼저 확인
- 커밋·푸시·PR 은 요청받았을 때만
- 작업한 내용은 요청이 없어도 문서에 남기기 (한 일 / 결정과 이유 / 확인한 것 / 확인하지 못한 것 / 남은 것)
- `HANDOFF` 는 현재 상태만, `WORK_LOG` 는 길어지면 월별 보관, 경로는 문서에 하드코딩하지 않기
- 브랜치·이슈·PR 기본 흐름, 코드 주석은 명사형

## 버전과 갱신

- 버전은 `VERSION` 과 `core/docs/AI_RULES.md` 첫 줄의 표시가 같아야 합니다. 변경 내용은 [CHANGELOG.md](CHANGELOG.md) 에 적습니다.
- 이 저장소에는 GitHub Actions 등 CI 를 두지 않습니다.

## 주의

- 이 저장소는 **공개**입니다. 비밀 값, 계정, 회사·고객 정보, 특정 프로젝트의 내용을 넣지 않습니다. 올리기 전에 `bash scripts/check-docs.sh` 를 돌립니다.
