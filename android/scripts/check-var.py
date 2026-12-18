#!/usr/bin/env python3
"""
var 선언 점검 (docs/AI_RULES_ANDROID.md 7장)

- main 소스의 `var` 선언 수를 파일별로 세어 `scripts/var-baseline.txt` 의 기준값과 비교
- 기준값보다 늘어난 파일이 있으면 실패 (새 파일은 기준값 0)
- 기준값보다 줄었으면 알려 줌 (`--update` 로 기준값을 낮춤, 올릴 때는 쓰지 않음)
- `val` 로 쓸 수 있는 것은 `val` 로 쓰고, 꼭 필요한 `var` 만 기준값에 남김
- 처음 적용할 때는 기준값 파일이 없으므로 `--update` 로 현재 값을 기준값으로 저장

`var` 대신 쓸 것
- 화면에 보이는 값: UiState + `updateState`
- 첫 진입 한 번만 처리: `tryEnter()`
- 진행 중 작업·중복 요청 방지: 작은 도우미 클래스

사용: python3 scripts/check-var.py [--list] [--update]   (프로젝트 루트에서 실행)
  --list    파일별 개수를 출력
  --update  기준값을 현재 값으로 낮춤 (늘어난 파일이 있으면 거부)
"""
import os
import re
import sys

ROOTS = ["."]
SKIP_DIRS = {"build", "build-logic", "buildSrc", ".gradle", ".git", ".idea", "node_modules", "test", "androidTest", "generated"}
BASELINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "var-baseline.txt")
VAR_RE = re.compile(
    r"^\s*(?:@\w+(?:\([^)]*\))?\s+)*(?:(?:private|internal|protected|public|override|open|lateinit|const)\s+)*var\s+\w+"
)


def count_vars():
    """파일 경로별 var 선언 수 (0 인 파일은 제외)"""
    counts = {}
    for root in ROOTS:
        for directory, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            if "/src/main" not in directory.replace(os.sep, "/") + "/":
                continue
            for name in files:
                if not name.endswith(".kt"):
                    continue
                path = os.path.normpath(os.path.join(directory, name)).replace(os.sep, "/")
                with open(path, encoding="utf-8") as f:
                    n = sum(1 for line in f if VAR_RE.match(line))
                if n:
                    counts[path] = n
    return counts


def read_baseline():
    """기준값 파일 읽기 (`개수 경로`, # 로 시작하는 줄은 주석)"""
    base = {}
    if not os.path.exists(BASELINE):
        return base
    with open(BASELINE, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                n, path = line.split(" ", 1)
                base[path] = int(n)
    return base


def write_baseline(counts):
    """기준값 파일 쓰기"""
    with open(BASELINE, "w", encoding="utf-8") as f:
        f.write("# var 선언 수 기준값 (scripts/check-var.py). 늘리지 않고 줄이기만 합니다.\n")
        for path in sorted(counts):
            f.write("%d %s\n" % (counts[path], path))


def main():
    counts = count_vars()
    base = read_baseline()
    total = sum(counts.values())

    if "--list" in sys.argv:
        for path in sorted(counts, key=lambda p: (-counts[p], p)):
            print("%3d %s" % (counts[path], path))
        print("합계 %d (파일 %d개)" % (total, len(counts)))
        return 0

    grown = [(p, base.get(p, 0), n) for p, n in counts.items() if n > base.get(p, 0)]
    shrunk = [(p, base[p], counts.get(p, 0)) for p in base if counts.get(p, 0) < base[p]]

    if "--update" in sys.argv:
        if grown and os.path.exists(BASELINE):
            print("늘어난 파일이 있어 기준값을 갱신하지 않습니다.")
        else:
            write_baseline(counts)
            print("기준값 갱신: 합계 %d (파일 %d개)" % (total, len(counts)))
            return 0

    for path, before, now in grown:
        print("var 증가: %s (%d → %d)" % (path, before, now))
    if grown:
        print("val 로 바꾸거나 UiState·`updateState` 로 옮기세요. (docs/AI_RULES_ANDROID.md 7장)")
        return 1

    if shrunk:
        print("var 가 줄었습니다. `python3 scripts/check-var.py --update` 로 기준값을 낮추세요. (%d개 파일)" % len(shrunk))
    print("var 점검 통과: 합계 %d" % total)
    return 0


if __name__ == "__main__":
    sys.exit(main())
