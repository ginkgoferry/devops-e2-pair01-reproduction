#!/usr/bin/env bash
#
# E3-B02 统一复跑脚本（成员2 · B-06 ~ B-09）
#
# 在临时工作区中重跑：
#   B-07  修复前漏重建复现
#   B-09  应用参考 Patch 后的增量构建验证
#
# 依赖：bash、make、C 编译器（cc/gcc/clang）、python3、patch 或 git。
# 不需要网络与 Docker。

set -u

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SRC_DIR="$REPO_ROOT/e3/repair/repro"
PATCH_FILE="$REPO_ROOT/e3/repair/fix.patch"
WORK_DIR="${TMPDIR:-/tmp}/e3-repair-rerun"
FAILURES=0

say() { printf '%s\n' "$*"; }
hr()  { printf '%s\n' "------------------------------------------------------------------"; }

require() {
  command -v "$1" >/dev/null 2>&1 || { say "缺少必需命令：$1"; exit 127; }
}

# 可移植替换：#define CLIB_VERSION "old" -> "new"
#
# 替换前先 sleep 1 并 touch，保证头文件 mtime 严格晚于上一次构建产物，
# 避免秒级时间戳分辨率把“真的改了头文件”误判成“没变”（make 的常见假阴性）。
set_version() {
  sleep 1
  python3 - "$1" "$2" "$WORK_DIR/src/common/clib-settings.h" <<'PY'
import re, sys
old, new, path = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(path, encoding="utf-8").read()
text = text.replace('#define CLIB_VERSION "%s"' % old,
                    '#define CLIB_VERSION "%s"' % new)
open(path, "w", encoding="utf-8").write(text)
PY
  touch "$WORK_DIR/src/common/clib-settings.h"
}

expect_line() {
  # expect_line <标签> <期望子串> <实际输出>
  if printf '%s' "$3" | grep -Fq "$2"; then
    say "  PASS $1: 输出包含 '$2'"
  else
    say "  FAIL $1: 期望包含 '$2'，实际：$3"
    FAILURES=$((FAILURES + 1))
  fi
}

require make
require python3
require cc

# 补丁路径以仓库根为基准（a/e3/repair/repro/Makefile），
# 在 repro 副本中应用时需剥掉 4 层前缀（-p4），使目标落到 ./Makefile。
PATCH_STRIP=4

apply_patch() {
  if command -v git >/dev/null 2>&1; then
    git apply -p"$PATCH_STRIP" "$PATCH_FILE" 2>&1
  elif command -v patch >/dev/null 2>&1; then
    patch -p"$PATCH_STRIP" --forward <"$PATCH_FILE" 2>&1
  else
    say "缺少 git 或 patch，无法应用参考补丁"
    return 127
  fi
}

say "=================================================================="
say "E3-B02 统一复跑 (B-07 修复前 / B-09 修复后)"
say "=================================================================="
say "date    : $(date '+%Y-%m-%d %H:%M:%S %Z')"
say "make    : $(make --version | head -1)"
say "cc      : $(cc --version | head -1)"
say "workdir : $WORK_DIR"
say ""

# ---------------------------------------------------------------- 准备
rm -rf "$WORK_DIR"
mkdir -p "$WORK_DIR"
cp -R "$SRC_DIR/." "$WORK_DIR/"

# ================================================================ B-07
say "=================================================================="
say "B-07  修复前漏重建复现（期望：改头文件后仍输出旧值 0.1.0）"
say "=================================================================="

hr; say "步骤1：干净构建（CLIB_VERSION = 0.1.0）"; hr
( cd "$WORK_DIR" && make clean && make ); rc=$?
say "make exit code: $rc"
[ "$rc" -eq 0 ] || FAILURES=$((FAILURES + 1))

hr; say "步骤2：运行 clib-configure"; hr
before_out="$( cd "$WORK_DIR" && ./clib-configure )"; rc=$?
say "实际输出: $before_out  (exit code: $rc)"
expect_line "B-07 初始版本" "clib-configure 0.1.0" "$before_out"

hr; say "步骤3：修改头文件 0.1.0 -> 0.2.0"; hr
set_version "0.1.0" "0.2.0"
grep -n '#define CLIB_VERSION' "$WORK_DIR/src/common/clib-settings.h"

hr; say "步骤4：普通增量构建 make（不 clean）"; hr
make_out="$( cd "$WORK_DIR" && make 2>&1 )"; rc=$?
say "$make_out"
say "make exit code: $rc"
expect_line "B-07 未触发重编译" "Nothing to be done" "$make_out"

hr; say "步骤5：再次运行 clib-configure（BUG：旧值）"; hr
stale_out="$( cd "$WORK_DIR" && ./clib-configure )"; rc=$?
say "实际输出: $stale_out  (exit code: $rc)"
expect_line "B-07 漏重建（旧值）" "clib-configure 0.1.0" "$stale_out"
say ""

# ================================================================ B-09
say "=================================================================="
say "B-09  应用参考 Patch 后验证（期望：改头文件后输出新值）"
say "=================================================================="

hr; say "步骤0：应用 fix.patch (strip=${PATCH_STRIP})"; hr
( cd "$WORK_DIR" && apply_patch ) || {
  say "补丁应用失败"; FAILURES=$((FAILURES + 1));
}
grep -n 'clib-configure:' "$WORK_DIR/Makefile"

hr; say "步骤1：干净重建（CLIB_VERSION = 0.2.0）"; hr
( cd "$WORK_DIR" && make clean && make ); rc=$?
say "make exit code: $rc"
[ "$rc" -eq 0 ] || FAILURES=$((FAILURES + 1))

hr; say "步骤2：运行 clib-configure"; hr
mid_out="$( cd "$WORK_DIR" && ./clib-configure )"; rc=$?
say "实际输出: $mid_out  (exit code: $rc)"
expect_line "B-09 修复后基准版本" "clib-configure 0.2.0" "$mid_out"

hr; say "步骤3：再次修改头文件 0.2.0 -> 0.3.0"; hr
set_version "0.2.0" "0.3.0"
grep -n '#define CLIB_VERSION' "$WORK_DIR/src/common/clib-settings.h"

hr; say "步骤4：普通增量构建 make（应触发重编译）"; hr
make_out2="$( cd "$WORK_DIR" && make 2>&1 )"; rc=$?
say "$make_out2"
say "make exit code: $rc"
expect_line "B-09 触发重编译" "clib-configure.c" "$make_out2"

hr; say "步骤5：运行 clib-configure（修复生效：新值）"; hr
new_out="$( cd "$WORK_DIR" && ./clib-configure )"; rc=$?
say "实际输出: $new_out  (exit code: $rc)"
expect_line "B-09 增量构建输出新值" "clib-configure 0.3.0" "$new_out"
say ""

say "=================================================================="
if [ "$FAILURES" -eq 0 ]; then
  say "复跑结果：全部通过（B-07 复现漏重建，B-09 验证修复生效）"
  say "=================================================================="
  exit 0
else
  say "复跑结果：$FAILURES 项未通过"
  say "=================================================================="
  exit 1
fi
