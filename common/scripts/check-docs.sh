#!/usr/bin/env bash
#
# 문서를 점검합니다 (기본은 현재 폴더).
#   bash scripts/check-docs.sh [프로젝트 경로]   (프로젝트 루트의 scripts/ 에 복사해 쓰는 경우)
# - 절대경로 하드코딩, 비밀 값처럼 보이는 문자열
# - 마크다운의 깨진 상대 링크
# - HANDOFF 기준일과 길이, WORK_LOG 길이
# 문제가 있으면 목록을 출력하고 1 로 끝납니다. 길이는 경고만 합니다.
set -uo pipefail

dir="${1:-.}"
cd "$dir" || exit 2
problems=0

mapfile_compat() { while IFS= read -r line; do files+=("$line"); done; }
files=()
mapfile_compat < <(find . -name '*.md' -not -path './.git/*' -not -path '*/node_modules/*' -not -path '*/build/*' | sort)

if [ ${#files[@]} -eq 0 ]; then
    echo "마크다운 파일이 없습니다."
    exit 0
fi

echo "== 절대경로 하드코딩"
if grep -nE '(/Users/[A-Za-z0-9._-]+|/home/[A-Za-z0-9._-]+|[A-Za-z]:\\[A-Za-z0-9._\\-]+)' "${files[@]}"; then
    problems=1
fi

echo "== 비밀 값처럼 보이는 문자열"
if grep -nE '(AIza[0-9A-Za-z_-]{20,}|gh[pousr]_[0-9A-Za-z]{20,}|sk-[A-Za-z0-9]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY|(password|passwd|secret|token)[[:space:]]*[:=][[:space:]]*[^[:space:]<{(]{6,})' "${files[@]}"; then
    problems=1
fi

echo "== 깨진 상대 링크"
for f in "${files[@]}"; do
    #  이 저장소(원본)를 점검할 때 common/·android/·backend/ 안의 링크는 프로젝트에 복사된 뒤에야 유효하므로 건너뜀
    if [ -f common/docs/AI_RULES.md ] && [ -f README.md ] && [ -d android ]; then
        case "$f" in ./common/*|./android/*|./backend/*) continue ;; esac
    fi
    base="$(dirname "$f")"
    #  [글](경로) 형태에서 http·#·mailto 를 뺀 경로만 확인 (코드 블록 안은 구분하지 않음)
    grep -oE '\]\(([^)#]+)(#[^)]*)?\)' "$f" | sed -E 's/^\]\(([^)#]+).*/\1/' | while IFS= read -r link; do
        case "$link" in
            http*|mailto:*|"") continue ;;
        esac
        if [ ! -e "$base/$link" ]; then
            echo "$f -> $link"
            echo broken > "${TMPDIR:-/tmp}/.check-docs-broken.$$"
        fi
    done
done
if [ -e "${TMPDIR:-/tmp}/.check-docs-broken.$$" ]; then
    rm -f "${TMPDIR:-/tmp}/.check-docs-broken.$$"
    problems=1
fi

echo "== HANDOFF·WORK_LOG"
if [ -f docs/HANDOFF.md ]; then
    grep -qE '기준일: \*\*[0-9]{4}-[0-9]{2}-[0-9]{2}\*\*' docs/HANDOFF.md || echo "경고: HANDOFF 기준일이 날짜가 아닙니다."
    lines=$(wc -l < docs/HANDOFF.md)
    [ "$lines" -gt 300 ] && echo "경고: HANDOFF 가 ${lines}줄입니다 (약 300줄 안). 지난 내용은 WORK_LOG 로 옮기세요."
fi
if [ -f docs/WORK_LOG.md ]; then
    lines=$(wc -l < docs/WORK_LOG.md)
    [ "$lines" -gt 800 ] && echo "경고: WORK_LOG 가 ${lines}줄입니다 (약 800줄). 월별로 docs/archive/ 로 옮기세요."
fi

if [ "$problems" -ne 0 ]; then
    echo "FAIL"
    exit 1
fi
echo "PASS"
