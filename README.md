# common-ai-rules

AI 도구(Claude Code 등)와 함께 일할 때 **프로젝트마다 반복되는 규칙**을 한곳에 모은 개인 저장소입니다. 폴더 안의 파일을 **고치지 않고 그대로 프로젝트에 복사**해서 씁니다. 특정 프로젝트의 설정은 넣지 않습니다.

## 폴더

| 폴더 | 내용 | 언제 복사하나 |
|---|---|---|
| `common/` | 모든 프로젝트 공통: `CLAUDE.md`, `AGENTS.md`, `docs/AI_RULES.md`, `scripts/check-docs.sh` | **항상 먼저** |
| `android/` | 안드로이드(Kotlin·Compose) 규칙과 검사 스크립트 | 안드로이드 프로젝트일 때 `common/` 위에 |
| `backend/` | (비어 있음) | 나중에 채움 |

다른 종류(iOS, 웹 등)는 같은 방식으로 폴더를 추가합니다. 각 폴더는 **프로젝트 루트와 같은 모양**이라 복사하면 제자리에 들어갑니다.

## 쓰는 법

```bash
# 1) 공통 (항상)
cp -R common/. <프로젝트 폴더>/

# 2) 안드로이드면 그 위에 한 번 더 (CLAUDE.md 하나를 덮어쓰는 것이 의도)
cp -R android/. <프로젝트 폴더>/
```

- 순서가 중요합니다. `android/CLAUDE.md` 가 공통 `CLAUDE.md` 를 덮어써서 안드로이드 규칙까지 읽히게 합니다 (`@AGENTS.md` 와 `@docs/AI_RULES_ANDROID.md` 를 가져옴).
- **이미 있는 파일은 덮어쓰기 전에 확인합니다.** 프로젝트에 `CLAUDE.md`, `AGENTS.md`, `.editorconfig` 가 있으면 내용을 직접 합칩니다. 합칠 때 `AGENTS.md` 맨 위에 `@docs/AI_RULES.md`, `CLAUDE.md` 에 `@AGENTS.md` 와 안드로이드는 `@docs/AI_RULES_ANDROID.md` 한 줄을 넣으면 됩니다.
- 복사하고 난 뒤 고칠 것은 없습니다. 프로젝트 전용 내용은 `AGENTS.md` 에 이어서 적으면 됩니다. `docs/HANDOFF.md`·`WORK_LOG.md`·`ENVIRONMENT.md` 는 복사하지 않고, AI 가 처음 필요할 때 `AI_RULES.md` 4장의 형식으로 만듭니다.
- 복사한 파일의 시작 줄에 버전이 있습니다 (`<!-- common-ai-rules v0.2.0 -->`). 규칙이 바뀌면 같은 폴더를 다시 복사해 덮어쓰고, 어떤 점이 달라졌는지는 [CHANGELOG.md](CHANGELOG.md) 를 봅니다.

## 안에 든 것

```
common/
├─ CLAUDE.md                 # @AGENTS.md 한 줄
├─ AGENTS.md                 # 프로젝트 전용 규칙을 적는 곳 (맨 위에서 AI_RULES 를 가져옴)
├─ docs/AI_RULES.md          # 공통 규칙 (프로젝트에서 고치지 않음)
└─ scripts/check-docs.sh     # 문서 점검: 절대경로·비밀 값·깨진 링크·문서 길이

android/
├─ CLAUDE.md                 # @AGENTS.md + @docs/AI_RULES_ANDROID.md
├─ .editorconfig             # ktlint(android_studio), UTF-8, 4칸
├─ local.properties.example  # 키 이름만 (값은 local.properties 에)
├─ docs/AI_RULES_ANDROID.md  # 모듈 구조, 화면 구성, 이름, 주석(KDoc·명사형), 비밀 값, 기기 규칙
└─ scripts/
   ├─ check-comments.py      # 주석 규칙 검사 (클래스·함수·속성 설명, KDoc 형식)
   ├─ check-var.py           # var 개수를 파일별 기준값 이하로 유지
   └─ full-check.sh          # 병합 전 전체 검사 (Gradle + 위 검사)

backend/                     # 비어 있음
```

공통 규칙과 안드로이드 규칙을 **파일로 나눈 것**이 핵심입니다. 읽히는 순서는 `CLAUDE.md` → `AGENTS.md` → `docs/AI_RULES.md`, 안드로이드는 `CLAUDE.md` → `docs/AI_RULES_ANDROID.md` 가 추가됩니다.

## 공통 규칙 요약 (`common/docs/AI_RULES.md`)

- 대화와 문서는 한국어, 요청받은 일만 하기, 파일 전체를 다시 쓰지 않고 부분 수정, UTF-8
- 비밀 값·실제 개인정보를 커밋·출력·문서에 쓰지 않기
- 확인하지 않은 것을 확인했다고 쓰지 않기 ("확인하지 못한 것"을 따로 적기)
- 운영 서버·외부 서비스에 허락 없이 쓰기 요청을 보내지 않기, 되돌리기 어려운 작업은 먼저 확인
- 커밋·푸시·PR 은 요청받았을 때만, 커밋 메시지는 `접두사: 요약` + `-` 목록
- 작업한 내용은 요청이 없어도 문서에 남기기 (한 일 / 결정과 이유 / 확인한 것 / 확인하지 못한 것 / 남은 것)
- `HANDOFF` 는 현재 상태만, `WORK_LOG` 는 길어지면 월별 보관, 경로는 문서에 하드코딩하지 않기
- 코드 주석은 명사형

## 안드로이드 규칙 요약 (`android/docs/AI_RULES_ANDROID.md`)

- 기본 모듈 구조와 의존 방향 (`feature` 는 `data` 를 모름), 화면은 `Contract`·`Route`·`Screen`·`ViewModel`
- 이름: `XxxDto`·`XxxRequest`·`XxxModel`·`XxxType`, 이미지 `bg_`·`img_`·`ic_`
- **주석: 클래스 `//`, 함수 KDoc, 속성 `//`, 모두 명사형**, 한 줄 KDoc 금지, KDoc·함수 안 주석은 공백 두 칸 (스크립트로 검사)
- `var` 는 기준값보다 늘리지 않기, 문자열은 `strings.xml`
- 비밀 값(`local.properties`, keystore, `google-services.json`)과 기기 사용 규칙(지정한 기기에만 설치, 잠금 우회 금지)

## 주의

- 이 저장소는 **공개**입니다. 비밀 값, 계정, 회사·고객 정보, 특정 프로젝트의 내용을 넣지 않습니다. 올리기 전에 `bash common/scripts/check-docs.sh .` 를 돌립니다.
- GitHub Actions 등 CI 는 두지 않습니다.
