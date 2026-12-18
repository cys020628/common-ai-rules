#!/usr/bin/env python3
"""
주석 스타일 점검 (docs/AI_RULES_ANDROID.md 8장 "코드 주석")

- 클래스, 객체, 인터페이스: 바로 위에 주석이 있어야 함
- 함수(override, 프리뷰, 함수 안의 함수 제외): 바로 위에 KDoc 이 있어야 함
- 기본 생성자의 속성(val, var): 바로 위에 `// 설명` 이 있어야 함 (@Inject 생성자 제외)
- KDoc 본문은 ` *  설명` (별표 뒤 공백 두 칸), 한 줄 `/** 설명 */` 형식은 쓰지 않음
- 함수 안의 설명 주석은 `//  설명` (슬래시 뒤 공백 두 칸)

사용: python3 -I scripts/check-comments.py [--list] [--strict] [경로...]   (프로젝트 루트에서 실행. 경로를 주지 않으면 전체)
프로젝트가 만든 프리뷰·테스트 어노테이션은 SKIP_FUN_ANNOTATIONS 에 추가
  --list    위반 위치를 모두 출력 (기본은 규칙별, 모듈별 개수만)
  --strict  위반이 있으면 종료 코드 1
"""
import os
import re
import sys
from collections import defaultdict

SKIP_DIRS = {"build", "build-logic", "buildSrc", ".gradle", ".git", ".idea", "node_modules", "test", "androidTest", "generated"}

TYPE_RE = re.compile(
    r"^\s*(?:@\w+(?:\([^)]*\))?\s+)*(?:(?:public|private|internal|protected|data|sealed|enum|abstract|open|annotation|value|inner|fun|expect|actual)\s+)*(class|object|interface)\s+(\w+)"
)
FUN_DECL_RE = re.compile(r"^\s*(?:[\w@()=\", ]*\s)?fun\s")
SKIP_FUN_ANNOTATIONS = ("@Preview", "@DevicePreviews", "@Test", "@Provides", "@Binds")
PROP_RE = re.compile(r"^\s*(?:@\w+(?:\([^)]*\))?\s+)*(?:(?:private|internal|protected|public|override|open)\s+)*(?:val|var)\s+\w+")


def strip_code(line, state):
    """문자열과 주석을 지운 코드만 반환 (state: 여러 줄 문자열 안인지 여부)"""
    out = []
    i = 0
    while i < len(line):
        if state["raw"]:
            j = line.find('"""', i)
            if j < 0:
                return "".join(out)
            state["raw"] = False
            i = j + 3
            continue
        if line.startswith('"""', i):
            state["raw"] = True
            i += 3
            continue
        c = line[i]
        if c == '"':
            i += 1
            while i < len(line) and line[i] != '"':
                i += 2 if line[i] == "\\" else 1
            i += 1
            continue
        if c == "'" and i + 2 < len(line) and (line[i + 2] == "'" or line[i + 1] == "\\"):
            i += 4 if line[i + 1] == "\\" else 3
            continue
        if line.startswith("//", i):
            break
        out.append(c)
        i += 1
    return "".join(out)


def prev_significant(lines, idx):
    """위쪽 어노테이션(여러 줄 포함)을 건너뛴 바로 앞 줄 번호"""
    j = idx - 1
    while j >= 0:
        text = lines[j].strip()
        if text.startswith("@"):
            j -= 1
            continue
        if text.endswith(")") and not text.startswith(("//", "*", "/*")):
            #  여러 줄 어노테이션의 끝이면 시작 줄까지 올라감
            depth = 0
            k = j
            while k >= 0:
                depth += lines[k].count(")") - lines[k].count("(")
                if depth <= 0:
                    break
                k -= 1
            if k >= 0 and lines[k].strip().startswith("@"):
                j = k - 1
                continue
        break
    return j


def has_comment_above(lines, idx):
    j = prev_significant(lines, idx)
    if j < 0:
        return False
    s = lines[j].strip()
    if s.startswith("//") or s.endswith("*/"):
        return True

    # 빈 줄 없이 이어진 같은 종류의 선언 묶음은 묶음 맨 위의 주석 하나로 설명 (예: `data object A : UiAction` 연속)
    if not re.match(r"^\s*(?:data\s+)?(?:object|class)\s+\w+.*:\s*\w+", lines[idx]):
        return False
    k = j
    while k >= 0 and lines[k].strip() and not lines[k].strip().startswith(("//", "/**", "*")):
        if not re.match(r"^\s*(?:data\s+)?(?:object|class)\s+\w+.*:\s*\w+", lines[k]):
            return False
        k -= 1
    return k >= 0 and lines[k].strip().startswith("//")


def has_kdoc_above(lines, idx):
    j = prev_significant(lines, idx)
    return j >= 0 and lines[j].strip().endswith("*/")


def has_line_comment_above(lines, idx):
    j = idx - 1
    while j >= 0 and lines[j].strip().startswith("@"):
        j -= 1
    return j >= 0 and lines[j].strip().startswith("//")


def module_of(path):
    """모듈 이름 (`/src/main` 앞의 경로. 없으면 첫 폴더)"""
    norm = path.replace("\\", "/")
    if "/src/main/" in norm:
        return norm.split("/src/main/", 1)[0]
    return norm.split("/", 1)[0]


def check_file(path, report):
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")

    mod = module_of(path)
    state = {"raw": False}
    scopes = []  # 열린 블록 종류: type, fun, other
    pending = None  # 다음 `{` 가 열 블록 종류
    in_kdoc = False
    ctor_depth = 0
    ctor_skip = False
    in_ctor = False

    def add(rule, i, text):
        report[rule][mod].append((path, i + 1, text.strip()))

    for i, raw in enumerate(lines):
        stripped = raw.strip()

        # KDoc 형식
        if in_kdoc:
            if stripped.endswith("*/"):
                in_kdoc = False
            elif stripped.startswith("*") and stripped not in ("*",) and not stripped.startswith("*/"):
                body = raw.split("*", 1)[1]
                if body.strip() and not body.startswith("  "):
                    add("KDoc 별표 뒤 공백 두 칸", i, raw)
            continue
        if stripped.startswith("/**"):
            if stripped.endswith("*/") and len(stripped) > 5:
                add("한 줄 KDoc", i, raw)
            elif not stripped.endswith("*/"):
                in_kdoc = True
            continue

        # 줄 주석
        if stripped.startswith("//"):
            body = stripped[2:]
            if (
                scopes
                and scopes[-1] == "fun"
                and body.startswith(" ")
                and not body.startswith("  ")
                and body.strip()
            ):
                add("함수 안 주석 공백 두 칸", i, raw)
            continue

        code = strip_code(raw, state)
        cs = code.strip()

        # 기본 생성자 속성 설명
        if in_ctor:
            if (
                ctor_depth == 1
                and PROP_RE.match(raw)
                and not re.match(r"^\s*private\s", raw)
                and not ctor_skip
                and not has_line_comment_above(lines, i)
            ):
                add("생성자 속성 설명 없음", i, raw)
            ctor_depth += code.count("(") - code.count(")")
            if ctor_depth <= 0:
                in_ctor = False
        else:
            m = TYPE_RE.match(raw)
            if m and "{" not in cs.split("class", 1)[0] and not re.match(r"^\s*companion", raw):
                kind, name = m.group(1), m.group(2)
                is_anonymous = bool(re.match(r"^\s*(?:val|var|return)\b", raw)) or (
                    kind == "object" and ": " in cs.split("object", 1)[0]
                )
                is_companion = "companion" in cs.split(kind, 1)[0]
                if not is_anonymous and not is_companion and not re.search(r"\bobject\s*:", cs):
                    if not has_comment_above(lines, i):
                        add("클래스 설명 없음", i, raw)
                    pending = "type"
                    if kind == "class" and "(" in cs:
                        depth = cs.count("(") - cs.count(")")
                        ctor_skip = "@Inject" in raw or "@Inject" in "".join(lines[max(0, i - 3):i + 3]) or "inject" in cs
                        ctor_skip = ctor_skip or " fun " in cs or "value class" in cs or "enum class" in cs
                        if depth > 0:
                            in_ctor = True
                            ctor_depth = depth
            elif FUN_DECL_RE.match(cs) and re.search(r"\bfun\b", cs) and not cs.startswith("//"):
                is_override = re.search(r"\boverride\b", cs) is not None
                annotated = any(
                    lines[j].strip().startswith(SKIP_FUN_ANNOTATIONS) for j in range(max(0, i - 4), i)
                ) or any(a in raw for a in SKIP_FUN_ANNOTATIONS)
                is_local = bool(scopes) and "fun" in scopes
                is_anon_fun = re.search(r"\bfun\s*\(", cs) is not None
                if not is_override and not annotated and not is_local and not is_anon_fun:
                    if not has_kdoc_above(lines, i):
                        add("함수 KDoc 없음", i, raw)
                if not is_anon_fun:
                    pending = "fun"

        # 블록 추적
        for ch in code:
            if ch == "{":
                scopes.append(pending or "other")
                pending = None
            elif ch == "}":
                if scopes:
                    scopes.pop()
        if pending == "fun" and cs.endswith("="):
            pass
        elif pending and not cs.endswith(("(", ",", "=", "->")) and "{" not in code and cs and not cs.startswith("@"):
            # 본문 없는 선언(표현식 본문, 추상)은 블록을 열지 않음
            if not cs.endswith(")") and not cs.endswith(":"):
                pending = None


def walk(paths):
    for base in paths:
        if os.path.isfile(base):
            yield os.path.normpath(base)
            continue
        for dp, dn, fn in os.walk(base):
            dn[:] = [d for d in dn if d not in SKIP_DIRS]
            norm = dp.replace("\\", "/") + "/"
            if "/src/main/" not in norm:
                continue
            for f in sorted(fn):
                if f.endswith(".kt"):
                    yield os.path.normpath(os.path.join(dp, f))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    show_list = "--list" in sys.argv
    strict = "--strict" in sys.argv
    paths = args or ["."]

    report = defaultdict(lambda: defaultdict(list))
    for path in walk(paths):
        check_file(path, report)

    total = 0
    for rule in sorted(report):
        count = sum(len(v) for v in report[rule].values())
        total += count
        print(f"\n[{rule}] {count}건")
        for mod in sorted(report[rule], key=lambda m: -len(report[rule][m])):
            print(f"  {mod:28} {len(report[rule][mod])}")
            if show_list:
                for p, ln, text in report[rule][mod]:
                    print(f"    {p.replace(os.sep, '/')}:{ln}  {text[:90]}")

    print(f"\n합계 {total}건" if total else "\nOK: 주석 규칙 위반 없음")
    if strict and total:
        sys.exit(1)


if __name__ == "__main__":
    main()
