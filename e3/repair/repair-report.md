# MDFixer 修复报告（成员2 · B-08）

## 目标 finding

| 字段 | 值 |
|---|---|
| finding_id | `MD-CLIB-001` |
| type | `MISSING` |
| target | `clib-configure` |
| dependency | `src/common/clib-settings.h` |
| build_file | `Makefile`（`e3/repair/repro/Makefile`） |
| declaration_line | 19 |
| review_status | `CONFIRMED` |
| commit | `29b81162e796c6efa45d2ad42db8b191a04f771f` |
| configuration_id | `ubuntu22.04-gcc-make-default` |

## 修复理由

`clib-configure` 编译时 `#include "common/clib-settings.h"`，并把头文件中的
`CLIB_VERSION` 宏嵌入到二进制。但原 Makefile 的规则只声明了 `.c` 前置依赖：

```make
clib-configure: src/clib-configure.c src/common/clib-settings.c
```

头文件 `src/common/clib-settings.h` 没有被声明为前置依赖。因此当只修改该头文件
（如把 `CLIB_VERSION` 从 `0.1.0` 改为 `0.2.0`）时，`make` 比较时间戳后发现
`clib-configure` 二进制比两个 `.c` 前置都新，判定为 “Nothing to be done”，不重编译，
二进制仍输出旧值 `0.1.0`。这正是 MISSING 依赖导致的漏重建，证据见
`evidence/B07-before.log`。

修复方式：把缺失的头文件前置依赖补进 `clib-configure` 的规则，使 `make` 在头文件
变化时能正确触发重编译。修复后再次修改头文件，普通增量构建能输出新值，证据见
`evidence/B09-after.log`。

## Makefile 声明风格

参考 E2 契约中 `declaration_style = "macro"`，补丁采用 **宏（变量）声明风格**：

```make
# 通过宏声明头文件前置依赖，编辑头文件会触发重编译
CLIB_CONFIGURE_HDRS = src/common/clib-settings.h

clib-configure: src/clib-configure.c src/common/clib-settings.c $(CLIB_CONFIGURE_HDRS)
	$(CC) $(CFLAGS) -o $@ src/clib-configure.c src/common/clib-settings.c
```

选择理由：

1. **与原 Makefile 风格一致**。原文件用 `CC`、`CFLAGS`、`BINS` 等变量组织，新增
   `CLIB_CONFIGURE_HDRS` 宏沿用同一“变量声明”范式，改动最小且可读。
2. **显式可追溯**。宏名直接标出该 target 依赖的头文件，与 BuildChecker 的声明图
   逐条对应，方便 A 组独立复检（每一条头文件前置都能定位到声明行）。
3. **不引入编译器行为变化**。仅改 Makefile 依赖声明，不改变编译命令本身，修复风险低。

> 备选风格：隐式自动依赖（`-MMD -MP` 生成 `.d` 并 `-include`）属于“隐式（implicit）”
> 风格，按分工由组长在 B-08/B-09 的 Implicit 扩展案例中实现，不在本参考 Patch 内。

## 参考 Patch

补丁文件：`e3/repair/fix.patch`（`git apply e3/repair/fix.patch` 可干净应用）。

```
--- a/e3/repair/repro/Makefile
+++ b/e3/repair/repro/Makefile
@@ -12,11 +12,13 @@

 all: $(BINS)

-# MISSING dependency (MD-CLIB-001):
-#   target       : clib-configure
-#   dependency   : src/common/clib-settings.h
-#   build_file   : Makefile (this rule, below)
-clib-configure: src/clib-configure.c src/common/clib-settings.c
+# Declare header prerequisites via a macro so that editing a header
+# rebuilds the targets that include it (declaration_style = "macro").
+CLIB_CONFIGURE_HDRS = src/common/clib-settings.h
+
+# MISSING dependency (MD-CLIB-001) — FIXED: the macro above adds
+# src/common/clib-settings.h as a prerequisite of clib-configure.
+clib-configure: src/clib-configure.c src/common/clib-settings.c $(CLIB_CONFIGURE_HDRS)
 	$(CC) $(CFLAGS) -o $@ src/clib-configure.c src/common/clib-settings.c
```

## 与 E2 契约样例的差异说明

E2 契约样例（`contract-examples.json`）中 `MD-CLIB-001` 的 dependency 记为
`src/common/clib-settings.c`，那是 E2 阶段为了填 schema 用的占位值。E3 实际复现确认：
真正导致漏重建的 MISSING 依赖是头文件 `src/common/clib-settings.h`（改 `.c` 会触发
`make` 重编译，因为 `.c` 已是前置；只有改 `.h` 才暴露漏重建）。因此本修复报告与
`md-report.json` 采用 `src/common/clib-settings.h`，并在 `_note` 中标注差异。
