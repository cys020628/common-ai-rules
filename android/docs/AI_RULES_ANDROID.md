<!-- common-ai-rules:android v0.2.0 -->
# 안드로이드(Kotlin·Compose) 규칙

[AI_RULES.md](AI_RULES.md)(공통 규칙)에 **더해서** 안드로이드 프로젝트에서 지키는 규칙입니다. 원본은 `common-ai-rules` 저장소의 `android/` 폴더이고, 프로젝트에는 복사본이 있습니다.

- **이 파일은 프로젝트에서 고치지 않습니다.** 프로젝트 전용 규칙은 `AGENTS.md` 에 적습니다. 다르게 정한 부분은 `AGENTS.md` 가 우선합니다.
- 아래 "기본값"(기술 선택, 모듈 구조, 이름)은 시작점입니다. 프로젝트가 정하면 그것을 따릅니다. **주석 규칙(8장)과 비밀 값 규칙(11장)은 기본값이 아니라 규칙**입니다.

## 1. 기본 기술

Kotlin, Jetpack Compose, Hilt, Coroutines·Flow, ktlint(`.editorconfig`), 단위 테스트. 최소 SDK, 서버 주소 같은 값은 프로젝트의 `AGENTS.md` 에 적습니다.

## 2. 모듈과 의존 방향 (기본값)

```
app ─▶ feature ─▶ domain ─▶ core:model, core:common
app ─▶ data ─▶ domain
feature ─▶ core, core:designsystem
```

| 모듈 | 담는 것 |
|---|---|
| `app` | 시작점, 의존성 주입 연결(Hilt), 내비게이션, 앱 설정값(서버 주소 등) |
| `feature` | 화면(Route·Screen·ViewModel·Contract), 화면 전용 컴포넌트 |
| `domain` | 모델(`XxxModel`), Repository 인터페이스, UseCase. **안드로이드 프레임워크에 의존하지 않음** |
| `data` | API, DTO, DB(Room), Repository 구현, 매퍼 |
| `core` | `model`, `common`(ViewModel 기본 클래스 등), `designsystem`(공용 컴포저블·테마·문자열) |

- **`feature` 는 `data` 를 의존하지 않습니다.** `domain` 의 인터페이스만 씁니다.
- `domain` 은 다른 모듈(`core` 제외)에 의존하지 않고, `data` 가 `domain` 의 인터페이스를 구현합니다.
- 패키지 루트는 프로젝트가 정합니다(예: `com.회사.앱`).

## 3. 화면 구성

한 화면은 다음 파일로 만듭니다.

| 파일 | 역할 |
|---|---|
| `XxxContract` | `UiState`(화면에 보이는 값), `UiAction`(사용자 동작·진입), `UiEffect`(한 번만 처리하는 이벤트: 이동, 토스트) |
| `XxxRoute` | ViewModel 과 연결, 상태 수집, 효과 처리, 내비게이션 콜백 전달. 보조 컴포저블은 이 파일의 `private` |
| `XxxScreen` | 상태와 콜백만 받는 순수 화면. ViewModel 을 모름 |
| `XxxViewModel` | 기본 클래스를 상속, 모든 이벤트를 `onAction` 한 곳에서 처리 |
| `component/` | 화면 전용 컴포넌트 (여러 화면이 쓰면 `core:designsystem` 으로) |

```kotlin
//
// 게시글 상세 화면 계약
//
object PostDetailContract {
    //  화면 상태
    data class UiState(
        val title: String = "",
        val isLoading: Boolean = false
    ) : BaseUiState

    //  화면 동작
    sealed interface UiAction : BaseUiAction {
        //  화면 진입
        data class OnEnter(val postId: String) : UiAction

        //  뒤로가기 버튼
        data object OnClickBack : UiAction
    }

    //  한 번만 처리하는 효과
    sealed interface UiEffect : BaseUiEffect {
        //  이전 화면으로 이동
        data object NavigateBack : UiEffect
    }
}
```

- ViewModel 의 기본 클래스(`BaseViewModel`, `BaseEffectViewModel`)는 `core:common` 에 두고 다음을 제공합니다: `uiState`, `updateState { copy(...) }`, 효과 전달 `sendEffect`, 첫 진입 한 번만 처리하는 `tryEnter()`.
- 화면 상태는 **`UiState` 한 곳에 두고 `updateState` 로만** 바꿉니다. 화면에 보이는 값을 ViewModel 의 `var` 로 따로 들고 있지 않습니다.
- 화면마다 **프리뷰**를 붙입니다. 화면은 여러 기기·언어를 한꺼번에 보는 프리뷰 어노테이션(프로젝트가 정의), 컴포넌트는 `@Preview(showBackground = true)` 입니다.
- 사용자에게 보이는 **문자열은 코드에 쓰지 않고** `strings.xml`(기본과 지원 언어별 폴더)에 둡니다.
- 새 화면 하나를 추가하는 순서: ① 요구와 예외(실패·권한·빈 값)를 목록으로 정리 → ② `domain`(모델, Repository, UseCase) → ③ `data`(API, DTO, 구현, 테스트) → ④ `feature`(화면, 프리뷰) → ⑤ `app` 에 내비게이션 연결 → ⑥ 검사 스크립트로 확인 → ⑦ 작업 기록(공통 규칙 3장).

## 4. 이름

| 대상 | 규칙 | 예 |
|---|---|---|
| 서버 응답 | `XxxDto` (+ `toDomain()`) | `PostDto` |
| 서버 요청 | `XxxRequest` (+ `toRequestBody()` 등) | `PostWriteRequest` |
| 도메인 모델 | `XxxModel` | `PostModel` |
| 열거형 | `XxxType` | `PostType` |
| API | 기능별로 분리 `XxxApi` (`data/remote/<기능>/`) | `AuthApi`, `PostApi` |
| Repository | 인터페이스 `XxxRepository`(domain), 구현 `XxxRepositoryImpl`(data) | |
| UseCase | `동사 + 명사 + UseCase` | `GetPostListUseCase` |
| 이미지 리소스 | 배경·9-patch·상자는 `bg_`, 안내·기본 그림은 `img_`, 아이콘·버튼 그림은 `ic_`. 상태는 `_normal` `_pressed` `_selected` `_disabled` | `ic_search_pressed` |

- DTO 의 값은 서버가 주지 않을 수 있으므로 **널 허용**으로 두고, `toDomain()` 에서 기본값을 정합니다.

## 5. 가시성과 의존성 주입

- `data` 의 구현(Impl, Api, Dto, DAO 등)은 `internal` 입니다. `app`·`feature` 에서 직접 쓰지 못하게 합니다.
- 앱 설정값(서버 주소, 디버그 여부, 토큰)과 화면 쪽 바인딩은 `app` 의 DI 모듈이 `data` 에 넘깁니다. `data` 밖에서 써야 하는 qualifier 만 public 입니다.
- API 제공은 `data/di` 의 모듈에서 합니다.

## 6. 테스트

- `domain`(UseCase)·`data`(DTO 변환, Repository)·ViewModel 은 단위 테스트를 붙입니다. 서버 응답을 흉내 낸 값은 **가짜 값**을 씁니다(실제 이름·연락처 금지, 공통 규칙 2장 2번).
- 순수 Kotlin 모듈의 테스트는 CI 설정에 따라 실행되지 않을 수 있으니, 병합 전 로컬 전체 검사(10장)로 확인합니다.

## 7. `var` 줄이기

- `var` 는 파일별 기준값(`scripts/var-baseline.txt`)보다 **늘리지 않습니다.** `python3 scripts/check-var.py` 로 검사하고, 줄였으면 `--update` 로 기준값을 낮춥니다.
- 대신 쓸 것: 화면에 보이는 값은 `UiState` + `updateState`, 첫 진입은 `tryEnter()`, 진행 중 작업과 중복 요청 방지는 작은 도우미 클래스(프로젝트가 만듦).
- Compose 의 `by remember` 는 말단 컴포넌트 안에서만 쓰고, 둘 이상이 같은 상태를 쓰면 `rememberXxxState` 홀더로 묶습니다.

## 8. 코드 주석 (KDoc·`//`·명사형)

공통 규칙 7장의 "주석은 명사형"을 안드로이드 코드에 구체화한 것입니다. **`scripts/check-comments.py` 가 이 규칙을 검사**합니다.

```kotlin
//
// 클래스 설명
//
class Sample(
    // 속성 설명
    val value: String
) {
    /**
     *  함수 설명 (명사형)
     */
    fun run() {
        //  분기나 값에 대한 설명 (공백 두 칸)
    }
}
```

| 대상 | 주석 |
|---|---|
| 클래스·객체·인터페이스 | 바로 위에 `//` 한 줄, 또는 앞뒤 빈 `//` 로 감싼 블록 |
| 함수 | 바로 위에 KDoc(`/** */`). `override`, 프리뷰, 테스트, `@Provides`·`@Binds`, 함수 안의 함수는 예외 |
| 기본 생성자 속성(`val`·`var`) | 바로 위에 `// 설명`. `private` 속성, `@Inject` 생성자, `enum`·`value class` 는 예외 |
| 함수 안의 설명 | `//` 뒤에 **공백 두 칸** (`//  설명`) |
| KDoc 본문 | 별표 뒤에 **공백 두 칸** (` *  설명`) |

- **한 줄 KDoc(`/** 설명 */`)은 쓰지 않습니다.** 한 줄이어도 세 줄로 씁니다.
- 문장은 **명사형**입니다. `/** 로그인 요청 처리 */` (O) — "로그인합니다", "~해 주세요", "~하는 중" (X)
- 검사 스크립트의 한계: 클래스와 기본 생성자를 **한 줄에** 쓴 경우 생성자 속성의 `// 설명` 은 검사하지 않습니다(여러 줄로 쓴 생성자만 검사). 프로젝트가 만든 프리뷰 어노테이션은 스크립트의 `SKIP_FUN_ANNOTATIONS` 에 추가합니다.
- 같은 종류의 선언이 빈 줄 없이 이어지면(예: `data object` 여러 개) 묶음 맨 위 주석 하나로 설명해도 됩니다.
- 파일이 길면 큰 덩어리(`의존성 주입`, `상태 정의`, `이벤트 처리`, `화면 렌더링`)를 클래스 주석과 같은 블록 `//` 로 나눠도 됩니다. 제목도 명사형으로 짧게 씁니다.
- "무엇"이 코드에서 보이면 쓰지 않고, **왜**(이상해 보이는 동작, 우회한 이유, 서버 제약)를 적습니다.

## 9. 포맷

- `.editorconfig` 를 그대로 씁니다: UTF-8, 공백 4칸, 줄 끝 공백 제거, 마지막 줄 개행, `ktlint_code_style = android_studio`, 줄 길이 제한 없음, `import` 정렬, `@Composable` 함수의 PascalCase 허용.
- 로컬 빌드가 컴파일 전에 `ktlintFormat` 을 자동으로 돌리도록 설정한 프로젝트는 **파일이 바뀔 수 있습니다.** `CI` 환경 변수가 있으면 `ktlintCheck` 만 합니다.
- 쓰지 않는 `import` 는 `ktlintFormat` 이 지우지 않을 수 있으니 직접 지웁니다.

## 10. 빌드와 검사

병합 전에 **전체 검사 스크립트**(`scripts/full-check.sh`)를 통과시킵니다. 프로젝트의 빌드 명령은 `AGENTS.md` 에 적고 이 스크립트에 맞춥니다.

```bash
JAVA_HOME=<JDK 17 이상 경로> bash scripts/full-check.sh
```

- 포함: `ktlintFormat`, `clean`, `ktlintCheck test lintDebug :app:assembleDebug :app:assembleRelease`, `scripts/check-comments.py --strict`, `scripts/check-var.py`
- `test` 가 오래 걸리면 다른 Gradle 작업과 함께 돌리지 않습니다.
- 직렬화·화면 키(Navigation key)·리플렉션을 건드렸으면 **release(R8) 빌드에서도** 확인합니다. debug 에서만 되고 release 에서 깨지는 일이 있습니다.
- 로컬에서 확인하지 못한 검사(CI 가 꺼져 있음 등)는 "확인하지 못한 것"에 적습니다.
- `docs/ENVIRONMENT.md` 에는 새 PC 준비물(JDK 17 이상, Android Studio, Android SDK, `adb`)과 기기·에뮬레이터 사용 규칙(12장)을 적습니다.

## 11. 안드로이드의 비밀 값

공통 규칙 2장 1번에 더해, 다음은 **절대 커밋하지 않습니다.**

- `local.properties`(서버 주소, 서명 값, 토큰), `*.keystore`, `*.jks`, `*.p12`, `keystore.properties`, `google-services.json`, 서비스 계정 키(`*.json`), `.env`
- `.gitignore` 에 아래 줄이 들어 있는지 먼저 확인하고, 없으면 추가합니다.

```gitignore
local.properties
*.keystore
*.jks
*.p12
keystore/
keystore.properties
**/google-services.json
.env
.env.*
*.apk
*.aab
```

- 값의 **키 이름만** 적은 `local.properties.example` 을 두고 실제 값은 `local.properties` 에만 둡니다.
- 서명 값이 없으면 release 도 debug 키로 서명하게 하면 빌드가 막히지 않습니다. 그래도 **스토어 배포용 서명은 사용자가 직접** 합니다.
- 다른 저장소의 `application`·`google-services`·키 파일을 복사하기 전에 평문 비밀 값이 있는지 봅니다.

## 12. 기기와 에뮬레이터

공통 규칙 2장 4·5번(외부 영향·되돌리기 어려운 작업)을 기기에 적용한 것입니다.

- **그 세션에서 사용자가 지정한 기기에만** 설치·실행합니다. 연결된 다른 기기는 사용자가 쓰고 있을 수 있습니다. 기기 목록은 `adb devices` 로 보고, 어느 기기를 쓸지 먼저 묻습니다.
- `adb` 는 항상 `-s <시리얼>`, 설치는 `ANDROID_SERIAL=<시리얼> ./gradlew :app:installDebug` 로 합니다 (그냥 실행하면 연결된 **모든** 기기에 설치됩니다).
- **같은 `applicationId` 로 이미 설치된 앱**(이전 버전, 다른 빌드)이 있으면 덮어쓰기·삭제가 그 앱의 데이터에 영향을 줍니다. 서명이 달라 `INSTALL_FAILED_UPDATE_INCOMPATIBLE` 가 나면 삭제 후 설치해야 하는데, **삭제는 앱 데이터가 사라지므로 먼저 묻습니다.** (debug 서명은 PC 마다 달라 다른 PC 에서 만든 APK 와 서명이 다를 수 있습니다.)
- **잠금 화면은 우회하지 않습니다.** 화면이 꺼져 있거나 잠겨 있으면 캡처가 검게 나오므로 사용자에게 풀어 달라고 합니다.
- 이 프로젝트의 앱만 실행합니다. 다른 앱이나 프로젝트를 실행하지 않습니다.
- `pm clear` 는 앱의 Keystore 키까지 지워 로그인 정보를 복구할 수 없게 만들 수 있으니 쓰기 전에 묻습니다.
- 한글 키보드가 켜져 있으면 `adb shell input text` 의 영문이 한글로 바뀝니다. 에뮬레이터 입력은 다른 방법을 씁니다.
- 기기의 전역 프록시를 바꿨으면(`settings put global http_proxy`) 끝난 뒤 반드시 되돌립니다. 남으면 앱이 네트워크 오류를 냅니다.
- 화면 캡처·로그에 **실제 이름·연락처가 보일 수 있습니다.** 저장소에 올리지 않고, 문서에도 적지 않습니다.
