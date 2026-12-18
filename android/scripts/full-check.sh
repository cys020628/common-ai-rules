#!/usr/bin/env bash
#
# PR 을 올리기 전에 하는 전체 검사입니다. JDK 17 이상을 JAVA_HOME 으로 주고 프로젝트 루트에서 실행합니다.
#   JAVA_HOME=<JDK 경로> bash scripts/full-check.sh
# ktlintFormat 으로 파일이 바뀔 수 있습니다. 다른 Gradle 작업과 함께 돌리지 않습니다.
# 하나라도 실패하면 마지막에 FAIL 을 출력하고 0 이 아닌 값으로 끝납니다.
#
# 프로젝트에 맞게 고칠 곳: Gradle 작업 이름(모듈·변형), ktlint 를 쓰지 않으면 해당 줄 삭제
set -uo pipefail
cd "$(dirname "$0")/.."
failed=()

./gradlew -q ktlintFormat || failed+=(ktlintFormat)
CI=true ./gradlew -q clean || failed+=(clean)
CI=true ./gradlew -q --no-build-cache ktlintCheck test lintDebug :app:assembleDebug :app:assembleRelease || failed+=(gradle)
python3 -I scripts/check-comments.py --strict || failed+=(comments)
python3 scripts/check-var.py || failed+=(var)

if [ ${#failed[@]} -gt 0 ]; then
    echo "FAIL: ${failed[*]}"
    exit 1
fi
echo "PASS"
