#!/usr/bin/env bash
#
# E3-B02 统一复跑脚本（成员2 · B-06 ~ B-09）
#
# 固定对象：clibs/clib C0 = 29b81162e796c6efa45d2ad42db8b191a04f771f
#
# 用法：
#   bash e3/repair/rerun.sh          # 依次跑 B-07 与 B-09
#   bash e3/repair/rerun.sh b07      # 只跑 B-07（修复前漏重建）
#   bash e3/repair/rerun.sh b09      # 只跑 B-09（应用参考 Patch 后增量构建）
#
# 依赖：bash、git、make、C 编译器（cc/gcc/clang）、python3。
# 首次运行需要网络以克隆 clibs/clib；若已有本地克隆，可用
#   CLIB_REPO_DIR=/path/to/clib bash e3/repair/rerun.sh
# 复用，此时全程离线。
#
# 脚本只在 ${TMPDIR:-/tmp} 下的临时工作区操作，不修改仓库工作区。
#
# 注意（维护者）：bash 在 UTF-8 locale 下会把紧跟变量名的全角标点并入变量名
# （如 "$VAR（..." 会被解析成变量 VAR（），配合 set -u 报 unbound variable。
# 因此凡是变量后紧跟中文/全角字符的地方，一律写成 ${VAR}。

set -u

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PATCH_FILE="$REPO_ROOT/e3/repair/fix.patch"
PINNED="$REPO_ROOT/e3/repair/sample/PINNED.json"
BASE_DIR="${TMPDIR:-/tmp}/e3-repair-rerun"
# 每次运行创建独立目录，保留历史证据（PPT E3/13：每次运行创建新目录，保留已有工作）。
# mirror/ 是跨运行复用的只读克隆缓存，不属于单次运行证据。
RUN_ID="$(date +%Y%m%d-%H%M%S)"
RUN_DIR="$BASE_DIR/run-$RUN_ID"

CLIB_URL="https://github.com/clibs/clib.git"
C0="29b81162e796c6efa45d2ad42db8b191a04f771f"

# C0 的 Makefile 应与此哈希一致，用来证明复用的是上游原始树而非手改副本。
C0_MAKEFILE_SHA="413393d0156b83d4b5f6ded4e53dae2f86be0136e9f57ab0c3b839cc7f80e4ad"
# C0 的 src/common/clib-settings.c 应与此哈希一致。
C0_SETTINGS_C_SHA="eb339c8ed96452b8c0c928a3b4b52bca1e760b2ac989d94d6a7816f6ba435102"

# 新行为（manifest 缺失）的确定退出码：clib-configure 的 main() 在
# configure_package_with_manifest_name() 找不到 manifest 时返回 -ENOMEM(-12)，
# 经 shell 截断为 8 位即 244。该值由源码路径决定，与编译器/操作系统无关。
EXPECT_NEW_RC=244

SETTINGS_C="src/common/clib-settings.c"
MANIFEST_OLD='{"clib.json", "package.json", 0}'
MANIFEST_NEW='{"custom-manifest.json", 0}'

FAILURES=0

say() { printf '%s\n' "$*"; }
hr()  { printf '%s\n' "=================================================================="; }
sub() { printf '%s\n' "------------------------------------------------------------------"; }

require() {
  command -v "$1" >/dev/null 2>&1 || { say "缺少必需命令：$1"; exit 127; }
}

pass() { say "  PASS $1"; }
fail() { say "  FAIL $1"; FAILURES=$((FAILURES + 1)); }

expect_contains() {
  # expect_contains <标签> <期望子串> <实际输出>
  if printf '%s' "$3" | grep -Fq "$2"; then
    pass "$1: 输出包含 '$2'"
  else
    fail "$1: 期望包含 '$2'，实际输出：$3"
  fi
}

expect_absent() {
  if printf '%s' "$3" | grep -Fq "$2"; then
    fail "$1: 不应包含 '$2'，实际输出：$3"
  else
    pass "$1: 输出不含 '$2'"
  fi
}

expect_eq() {
  # expect_eq <标签> <期望> <实际>
  if [ "$2" = "$3" ]; then
    pass "$1: $3"
  else
    fail "$1: 期望 $2，实际 $3"
  fi
}

sha256_of() { python3 -c 'import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest())' "$1"; }

# ------------------------------------------------------------------
# 准备固定版本的源码树
#
# 全程只做一次网络克隆，落到 $MIRROR，B-07 与 B-09 各自从它本地复制一份。
# 这样即便网络中途抖动，已完成的克隆仍然可用；配合 CLIB_REPO_DIR 可完全离线。
# ------------------------------------------------------------------
MIRROR="$BASE_DIR/mirror"

ensure_mirror() {
  if [ -d "$MIRROR/.git" ]; then
    say "复用已克隆的源码镜像：$MIRROR"
    return 0
  fi

  mkdir -p "$BASE_DIR"
  if [ -n "${CLIB_REPO_DIR:-}" ]; then
    say "复用本地克隆：$CLIB_REPO_DIR"
    git clone --quiet --local "$CLIB_REPO_DIR" "$MIRROR" \
      || { say "无法从 CLIB_REPO_DIR 克隆"; exit 1; }
  else
    say "克隆 ${CLIB_URL}（本次运行唯一一次网络操作）"
    git clone --quiet "$CLIB_URL" "$MIRROR" \
      || { say "克隆失败；可设置 CLIB_REPO_DIR 指向已有的 clibs/clib 克隆以离线运行"; exit 1; }
  fi
}

prepare_tree() {
  # prepare_tree <目标目录>
  local dest="$1"
  ensure_mirror
  rm -rf "$dest"
  git clone --quiet --local "$MIRROR" "$dest" \
    || { say "无法从镜像复制源码树"; exit 1; }

  git -C "$dest" checkout --quiet "$C0" || { say "无法检出 C0=$C0"; exit 1; }
  expect_eq "固定版本" "$C0" "$(git -C "$dest" rev-parse HEAD)"
  expect_eq "Makefile sha256(C0)" "$C0_MAKEFILE_SHA" "$(sha256_of "$dest/Makefile")"
  expect_eq "clib-settings.c sha256(C0)" "$C0_SETTINGS_C_SHA" "$(sha256_of "$dest/$SETTINGS_C")"
}

# 把 manifest_names 从 clib.json/package.json 改成自定义名字。
# 这是一次真实的功能性源码改动：改完后 clib-configure 应当不再认识 clib.json。
edit_settings() {
  # edit_settings <源码树目录>
  sleep 1
  python3 - "$1/$SETTINGS_C" "$MANIFEST_OLD" "$MANIFEST_NEW" <<'PY'
import sys
path, old, new = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(path, encoding="utf-8").read()
if old not in text:
    raise SystemExit("在 %s 中找不到目标常量" % path)
open(path, "w", encoding="utf-8").write(text.replace(old, new, 1))
PY
  touch "$1/$SETTINGS_C"
}

# 在一个只含 clib.json、没有任何依赖的目录里运行 clib-configure。
#   旧行为（认识 clib.json）：退出码 0，输出 "configured 0 packages"
#   新行为（不认识 clib.json）：退出码 244，且无 "configured 0 packages"
run_verify() {
  # run_verify <源码树目录>   -> 设置 VERIFY_RC 与 VERIFY_OUT
  local tree="$1" proj
  proj="$RUN_DIR/proj"
  rm -rf "$proj"; mkdir -p "$proj"
  printf '{"name":"probe","version":"1.0.0"}\n' > "$proj/clib.json"
  VERIFY_OUT="$( cd "$proj" && "$tree/clib-configure" 2>&1 )"
  VERIFY_RC=$?
}

check_old_behavior() {
  expect_eq "$1 退出码（旧行为）" "0" "$VERIFY_RC"
  expect_contains "$1 旧行为输出" "configured 0 packages" "$VERIFY_OUT"
}

check_new_behavior() {
  expect_eq "$1 退出码（新行为）" "$EXPECT_NEW_RC" "$VERIFY_RC"
  expect_absent "$1 新行为输出" "configured 0 packages" "$VERIFY_OUT"
}

# ------------------------------------------------------------------
# B-07：修复前漏重建
# ------------------------------------------------------------------
run_b07() {
  local tree="$RUN_DIR/b07"
  hr
  say "B-07 修复前漏重建复现（C0，未打 Patch）"
  hr

  sub; say "[1/6] 准备 C0 源码树"; sub
  prepare_tree "$tree"

  sub; say "[2/6] 干净构建：make clean && make"; sub
  ( cd "$tree" && make clean >/dev/null 2>&1; make >"$RUN_DIR/b07-build.log" 2>&1 )
  expect_eq "B-07 干净构建退出码" "0" "$?"
  [ -x "$tree/clib-configure" ] && pass "已生成 clib-configure" || fail "未生成 clib-configure"

  sub; say "[3/6] 基线功能验证：clib-configure 认识 clib.json"; sub
  run_verify "$tree"
  check_old_behavior "B-07"

  sub; say "[4/6] 修改 ${SETTINGS_C}（manifest_names -> custom-manifest.json）"; sub
  edit_settings "$tree"
  say "  改动内容：$MANIFEST_OLD  =>  $MANIFEST_NEW"

  sub; say "[5/6] 普通增量构建：make"; sub
  local out rc
  out="$( cd "$tree" && make 2>&1 )"; rc=$?
  say "$out"
  expect_eq "B-07 增量构建退出码" "0" "$rc"
  expect_contains "B-07 增量构建" "Nothing to be done" "$out"
  expect_absent   "B-07 增量构建" "clib-settings.c" "$out"

  sub; say "[6/6] 再次功能验证：仍为旧行为 => 漏重建"; sub
  run_verify "$tree"
  check_old_behavior "B-07（漏重建）"

  sub; say "[对照] make clean && make 后行为改变 => 源码改动本身有效"; sub
  ( cd "$tree" && make clean >/dev/null 2>&1 && make >"$RUN_DIR/b07-clean-build.log" 2>&1 )
  expect_eq "B-07 对照组干净构建退出码" "0" "$?"
  run_verify "$tree"
  check_new_behavior "B-07 对照组（干净重建）"
  say "  结论：源码改动是真实有效的，只有普通增量构建漏掉了它。"
}

# ------------------------------------------------------------------
# B-09：应用参考 Patch 后的增量构建
# ------------------------------------------------------------------
run_b09() {
  local tree="$RUN_DIR/b09"
  hr
  say "B-09 应用参考 Patch 后验证增量构建（C0 + fix.patch）"
  hr

  sub; say "[1/6] 准备 C0 源码树"; sub
  prepare_tree "$tree"

  sub; say "[2/6] 应用参考 Patch"; sub
  if git -C "$tree" apply --verbose "$PATCH_FILE" 2>&1; then
    pass "git apply 成功"
  elif ( cd "$tree" && patch -p1 --forward < "$PATCH_FILE" ); then
    pass "patch -p1 成功"
  else
    fail "Patch 应用失败"; return
  fi
  say "  修复后前置依赖行："
  grep -n '^\$(BINS):' "$tree/Makefile" | sed 's/^/    /'

  sub; say "[3/6] 干净构建：make clean && make"; sub
  ( cd "$tree" && make clean >/dev/null 2>&1; make >"$RUN_DIR/b09-build.log" 2>&1 )
  expect_eq "B-09 干净构建退出码" "0" "$?"

  sub; say "[4/6] 基线功能验证"; sub
  run_verify "$tree"
  check_old_behavior "B-09"

  sub; say "[5/6] 再次修改 ${SETTINGS_C}，然后普通增量构建：make"; sub
  edit_settings "$tree"
  local out rc nrelink
  out="$( cd "$tree" && make 2>&1 )"; rc=$?
  say "$out"
  expect_eq "B-09 增量构建退出码" "0" "$rc"
  nrelink="$(printf '%s\n' "$out" | grep -c -- '-o ' )"
  say "  => 本次增量构建共执行 $nrelink 条链接命令（全部 $(printf '%s' "$out" | grep -c 'clib-settings.c') 条命令都带上了 clib-settings.c）"
  expect_contains "B-09 增量构建" "clib-settings.c" "$out"
  expect_absent   "B-09 增量构建" "Nothing to be done" "$out"

  sub; say "[6/6] 再次功能验证：新行为生效 => 修复成功"; sub
  run_verify "$tree"
  check_new_behavior "B-09（修复后）"
}

# ------------------------------------------------------------------
require git
require make
require python3
require cc

if [ ! -f "$PATCH_FILE" ]; then
  say "缺少 Patch 文件：$PATCH_FILE"; exit 1
fi

mkdir -p "$RUN_DIR"

say "E3-B02 统一复跑（成员2 · B-06 ~ B-09）"
say "固定对象：clibs/clib C0=$C0"
say "本次运行目录：${RUN_DIR}（每次运行独立目录）"
say "复用克隆缓存：$MIRROR"
say "参考文件：$PINNED"

case "${1:-all}" in
  b07) run_b07 ;;
  b09) run_b09 ;;
  all) run_b07; run_b09 ;;
  *)   say "用法：bash rerun.sh [b07|b09]"; exit 2 ;;
esac

hr
if [ "$FAILURES" -eq 0 ]; then
  say "全部断言通过（FAILURES=0）"
  hr
  exit 0
else
  say "存在 $FAILURES 项断言失败"
  hr
  exit 1
fi
