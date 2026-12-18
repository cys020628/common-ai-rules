#!/usr/bin/env bash
#
# 프로젝트에 공통 AI 규칙을 처음 적용합니다.
#   bash scripts/install.sh <프로젝트 경로> [프로젝트 이름]
# 이미 있는 파일은 덮어쓰지 않고 건너뜁니다. 기존 AGENTS.md 에는 가져오기 한 줄만 안내합니다.
# 공통 규칙 파일(docs/AI_RULES.md)을 최신으로 바꾸는 것은 update.sh 입니다.
set -euo pipefail

if [ $# -lt 1 ]; then
    echo "사용법: bash scripts/install.sh <프로젝트 경로> [프로젝트 이름]" >&2
    exit 2
fi

root="$(cd "$(dirname "$0")/.." && pwd)"
target="$1"
name="${2:-$(basename "$(cd "$target" && pwd)")}"

if [ ! -d "$target" ]; then
    echo "폴더가 없습니다: $target" >&2
    exit 1
fi
target="$(cd "$target" && pwd)"
mkdir -p "$target/docs"

copied=()
skipped=()

copy_new() {
    # 인자: 원본 경로, 대상 경로
    if [ -e "$2" ]; then
        skipped+=("${2#"$target"/}")
    else
        cp "$1" "$2"
        copied+=("${2#"$target"/}")
    fi
}

copy_new "$root/core/CLAUDE.md" "$target/CLAUDE.md"
copy_new "$root/core/docs/AI_RULES.md" "$target/docs/AI_RULES.md"
copy_new "$root/core/docs/HANDOFF.md" "$target/docs/HANDOFF.md"
copy_new "$root/core/docs/WORK_LOG.md" "$target/docs/WORK_LOG.md"
copy_new "$root/core/docs/ENVIRONMENT.md" "$target/docs/ENVIRONMENT.md"

#  AGENTS.md 는 빈칸(프로젝트 이름)을 채워 만들고, 이미 있으면 건드리지 않음
if [ -e "$target/AGENTS.md" ]; then
    skipped+=("AGENTS.md")
    if ! grep -q "docs/AI_RULES.md" "$target/AGENTS.md"; then
        echo "안내: 기존 AGENTS.md 맨 위에 다음 한 줄을 직접 넣어 주세요 (공통 규칙 가져오기)."
        echo "      @docs/AI_RULES.md"
    fi
else
    #  이름에 특수 문자가 있어도 안전하도록 python 으로 치환
    python3 -I - "$root/core/AGENTS.md.template" "$target/AGENTS.md" "$name" <<'PY'
import sys
src, dst, name = sys.argv[1:4]
text = open(src, encoding="utf-8").read().replace("{{PROJECT_NAME}}", name)
open(dst, "w", encoding="utf-8").write(text)
PY
    copied+=("AGENTS.md")
fi

#  기존 CLAUDE.md 가 AGENTS.md 를 가져오지 않으면 안내
if [ -e "$target/CLAUDE.md" ] && ! grep -q "@AGENTS.md" "$target/CLAUDE.md"; then
    echo "안내: 기존 CLAUDE.md 에 '@AGENTS.md' 한 줄이 없습니다. 필요하면 넣어 주세요."
fi

echo "공통 규칙 버전: $(cat "$root/VERSION")"
echo "복사함: ${copied[*]:-없음}"
echo "건너뜀(이미 있음): ${skipped[*]:-없음}"
echo "다음: AGENTS.md 의 빈칸을 채우고 docs/HANDOFF.md 의 기준일을 적습니다."
