#!/usr/bin/env bash
#
# 프로젝트의 공통 규칙 파일(docs/AI_RULES.md)만 최신으로 바꿉니다.
#   bash scripts/update.sh <프로젝트 경로>          # 차이만 보여 줌
#   bash scripts/update.sh <프로젝트 경로> --apply  # 덮어씀
# AGENTS.md 와 다른 문서는 건드리지 않습니다.
set -euo pipefail

if [ $# -lt 1 ]; then
    echo "사용법: bash scripts/update.sh <프로젝트 경로> [--apply]" >&2
    exit 2
fi

root="$(cd "$(dirname "$0")/.." && pwd)"
target="$1"
apply="${2:-}"
src="$root/core/docs/AI_RULES.md"
dst="$target/docs/AI_RULES.md"

if [ ! -f "$dst" ]; then
    echo "$dst 가 없습니다. 먼저 install.sh 를 실행하세요." >&2
    exit 1
fi

version_of() {
    sed -n '1s/.*common-ai-rules v\([0-9][0-9.]*\).*/\1/p' "$1"
}

echo "프로젝트: v$(version_of "$dst")  →  최신: v$(version_of "$src")"

if diff -q "$dst" "$src" > /dev/null; then
    echo "차이 없음"
    exit 0
fi

if [ "$apply" = "--apply" ]; then
    cp "$src" "$dst"
    echo "덮어썼습니다: $dst (변경 내용은 CHANGELOG.md 참고)"
else
    diff -u "$dst" "$src" || true
    echo
    echo "적용하려면 --apply 를 붙여 다시 실행하세요."
fi
