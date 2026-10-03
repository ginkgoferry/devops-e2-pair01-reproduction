# MDFixer 修复报告（成员2 · B-08）

## 目标 finding

| 字段 | 值 |
|---|---|
| finding_id | `MD-CLIB-001` |
| type | `MISSING` |
| target | `clib-configure`（规则为 `$(BINS)`，9 个二进制共用） |
| dependency | `src/common/clib-settings.c` |
| build_file | `Makefile` |
| declaration_line | 52 |
| review_status | `CONFIRMED` |
| commit | `29b81162e796c6efa45d2ad42db8b191a04f771f`（C0） |
| configuration_id | `ubuntu22.04-gcc-make-default` |

> 本 finding 是 B 组的固定 MD 报告，标记 `provenance=B_GROUP_ORACLE`（人工预期/oracle），
> 与 `evidence/` 中的实测结果分开记录；`md-report.json` 中 `oracle` 存人工预期、`measured`
> 存实测结果。

## 修复理由

C0 的 Makefile 第 52 行是：

```make
$(BINS): $(SRC) $(MAKEFILES) $(OBJS)
	$(CC) $(CFLAGS) -o $@ $(COMMON_SRC) src/$(@:.exe=).c $(OBJS) $(LDFLAGS)
```

注意这一行的不对等：**`$(COMMON_SRC)` 出现在配方（recipe）里，却没有出现在前置依赖
（prerequisites）里**。

- `SRC       = $(wildcard src/*.c)` → 只有 `src/` **顶层**的 `.c`
- `COMMON_SRC = $(wildcard src/common/*.c)` → `src/common/` 下的 `.c`（`clib-settings.c`、
  `clib-package.c`、`clib-cache.c`、`clib-release-info.c`、`clib-validate.c`）

于是 `src/common/clib-settings.c` 被编译进了每一个二进制，但 `make` 不知道它是一条前置
依赖。当只改这个文件时，`make` 判定目标比 `$(SRC) $(MAKEFILES) $(OBJS)` 都新，输出
`Nothing to be done`，不重链接，二进制保持旧行为 —— 即 MISSING 依赖导致的漏重建。

实测复现（`evidence/B07-before.log`）：把 `src/common/clib-settings.c` 里的

```c
const char *manifest_names[] = {"clib.json", "package.json", 0};
```

改成 `{"custom-manifest.json", 0}` 后执行 `make`，得到 `Nothing to be done`；
`clib-configure` 仍然认识 `clib.json`（旧行为，退出码 0）。对照组的
`make clean && make` 则让同一改动立刻生效（退出码变为 244），证明**源码改动本身有效，
只有普通增量构建漏掉了它**。

## 与上游修复的关系

上游在 C1 (`2e8f12fe76f21fb5f0fb09338f06743a17a7592e`) 修了同一个缺陷，提交标题就是
`fix(makefile): Add missing dependencies from `src/common/*` (#303)`，改动为一行：

```diff
-$(BINS): $(SRC) $(MAKEFILES) $(OBJS)
+$(BINS): $(SRC) $(COMMON_SRC) $(MAKEFILES) $(OBJS)
```

本目录的 `fix.patch` 与上游 C1 对 `Makefile` 的改动**逐字节等价**。这是刻意为之：
MDFixer 的输出与上游维护者的真实修复一致，说明修复方向正确且被上游接受。

## Makefile 声明风格

参考 E2 契约中 `declaration_style = "macro"`，本补丁采用 **宏（变量）声明风格**：
把 `$(COMMON_SRC)` 这个已存在的变量补进前置依赖列表。选择理由：

1. **改动最小、与原文风格一致**。`$(COMMON_SRC)` 是 Makefile 里已有的变量（原本只用在
   配方里），把它加进前置依赖不引入新概念，只加一个词。
2. **显式可追溯**。宏名直接标出整类依赖（`src/common/*.c`），与 BuildChecker 的声明图
   逐条对应，A 组可按“声明行 → 宏展开”独立复检。
3. **与上游一致**。见上节，修复文本与 C1 相同，不会引入分歧。
4. **不改变编译命令本身**。只改依赖声明，构建产物不变，回归风险低。

> **备选风格（不由本 Patch 覆盖）**：隐式自动依赖 —— 用 `cc -MMD -MP` 生成 `.d` 并在
> Makefile 中 `-include`。它属于“隐式（implicit）”风格，按 B 组分工由组长在
> B-08/B-09 的 Implicit 扩展案例中实现。

## 参考 Patch

补丁文件：`e3/repair/fix.patch`，针对 C0 源码树，`git apply` 可干净应用。

```diff
--- a/Makefile
+++ b/Makefile
@@ -49,7 +49,7 @@ all: $(BINS)
 
 build: $(BINS)
 
-$(BINS): $(SRC) $(MAKEFILES) $(OBJS)
+$(BINS): $(SRC) $(COMMON_SRC) $(MAKEFILES) $(OBJS)
 	$(CC) $(CFLAGS) -o $@ $(COMMON_SRC) src/$(@:.exe=).c $(OBJS) $(LDFLAGS)
 
 $(MAKEFILES):
```

修复后同一操作触发全部 9 个二进制的重链接（`evidence/B09-after.log`，统计行显示
`9 条链接命令`），`clib-configure` 行为随之更新为新值。

## 宏修复的已知边界（交接给组长）

`$(COMMON_SRC)` 只覆盖 `src/common/*.c`，**不覆盖头文件**。实测：打上本补丁后，修改
`src/version.h`（`CLIB_VERSION "2.8.5"` → `"9.9.9"`）再执行普通 `make`，仍然是
`make: Nothing to be done for 'default'.`，`./clib -V` 依旧输出 `2.8.5`。
证据：`evidence/header-case-after-macro-fix.log`。

这正是隐式（implicit）扩展要解决的问题：头文件前置需要 `-MMD -MP` 生成 `.d` 并由
Makefile `-include`，才不依赖人工逐条列举。组长可直接复用本目录的 `rerun.sh b09`
流程改造成 `.d` 验证。

> 附注：E2 契约样例中 REPAIR 的 `verify_command` 写的是 `./clib -V`。该命令读的是
> `src/version.h`，走的是**头文件**这一条路径，与 finding 的 dependency
> `src/common/clib-settings.c` 并不对应。本交付的 `verify_command` 改用
> `clib-configure`（行为确实由 `clib-settings.c` 决定），建议 A 组复核 E2 样例时一并确认。
