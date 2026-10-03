# E3 贡献记录（成员2 · B-06 ~ B-09）

| 项 | 值 |
|---|---|
| 角色 | B组成员2（基本修复负责人） |
| 分支 | `feature/e3-repair` |
| 目标 | 合入 `main` |
| 组内截止 | 2026-10-06 22:00（北京时间） |
| 上游依赖 | E2 契约 `MD-CLIB-001`（MISSING / CONFIRMED） |

## 任务完成情况

| 编号 | 工作 | 状态 | 交付物 |
|---|---|---|---|
| B-06 | 准备固定 MD 报告及人工依据、对应版本源码和 Makefile | ✅ 完成 | `md-report.json`、`sample/PINNED.json`、`sample/Makefile.C0`、`sample/Makefile.C1-reference` |
| B-07 | 重现修复前漏重建行为，保存改动后仍输出旧值的证据 | ✅ 完成 | `evidence/B07-before.log` |
| B-08 | 制作参考 Patch，说明修复理由和 Makefile 声明风格 | ✅ 完成 | `fix.patch`、`repair-report.md` |
| B-09 | 应用 Patch 并验证再次改动后普通增量构建能输出新结果 | ✅ 完成 | `evidence/B09-after.log`、`evidence/rerun-script.log` |
| — | 复跑说明与环境记录（配合 B-11） | ✅ 完成 | `rerun.sh`、`environment.md`、`README.md` |

## 关键结论

- **固定对象**：真实上游 `clibs/clib` C0 = `29b81162e796c6efa45d2ad42db8b191a04f771f`。
  工作区不再使用手工构造的最小工程；`rerun.sh` 克隆上游并校验 sha256。
- **缺陷**：C0 的 `Makefile:52` 是 `$(BINS): $(SRC) $(MAKEFILES) $(OBJS)`，配方里用了
  `$(COMMON_SRC)` 却没把它声明为前置依赖。
- **修复前**：改 `src/common/clib-settings.c` 后普通 `make` 输出
  `make: Nothing to be done for 'default'.`，`clib-configure` 仍为旧行为 —— 漏重建复现。
  对照组 `make clean && make` 显示同一改动立即生效，排除“改动无效”的可能。
- **修复后**：同一操作触发 9 条链接命令，`clib-configure` 行为更新为新值。
- **声明风格**：macro（变量）风格，把已有的 `$(COMMON_SRC)` 补进前置依赖列表。
- **与上游一致**：`fix.patch` 与上游 C1 (`2e8f12f`) 对 `Makefile` 的改动逐字节等价。

## 与 E2 契约的差异（重要）

| 字段 | E2 契约样例 | E3 实测 | 处理 |
|---|---|---|---|
| `dependency` | `src/common/clib-settings.c` | `src/common/clib-settings.c` | **一致，无需修正** |
| `declaration_line` | `18` | `52` | 采用实测值，`md-report.json` 已更新 |
| `verify_command` | `./clib -V`（读 `src/version.h`） | `clib-configure`（行为由 `clib-settings.c` 决定） | 采用实测值；建议 A 组复核 E2 样例 |

说明：`verify_command` 的差异值得 A 组关注 —— `./clib -V` 验证的是**头文件**前置这一条
路径，而 finding 的 dependency 记的是 `src/common/clib-settings.c`，两者不对应。

## 本轮复核（2026-10-03）

成员2 对照 PPT 复核后修正：`md-report.json` 标记 `B_GROUP_ORACLE` 并分离人工预期与实测；
环境结论明确为 macOS 等价复现、Ubuntu 原配置未验证；`rerun.sh` 补齐构建退出码检查并断言
明确退出码 244；每次复跑创建独立目录保留历史证据；补齐 AI 使用记录中的「待确认」项。

## 已知边界（交接组长）

`$(COMMON_SRC)` 只覆盖 `src/common/*.c`，**不覆盖头文件**。打上本 Patch 后修改
`src/version.h` 再执行普通 `make`，仍为 `Nothing to be done`，`./clib -V` 仍输出旧版本号。
证据：`evidence/header-case-after-macro-fix.log`。这正是 Implicit（`-MMD -MP` + `.d`）
扩展案例的入口。

## 环境差异（重要）

契约 `configuration_id` 为 `ubuntu22.04-gcc-make-default`，但本机无 Docker，实际在
**macOS + Apple clang** 上构建。被测源码、commit、缺陷位置、构建与验证命令均与契约一致，
差别只在编译器与操作系统；漏重建属 make 前置依赖机理，与编译器无关，故为**等价复现**。
`md-report.json` 的 `executed_environment.configuration_match` 如实标为 `EQUIVALENT`。
详见 `environment.md`。

## 未完成项与下一步

| 项 | 原因 | 下一步 |
|---|---|---|
| `ubuntu22.04-gcc-make-default` 原配置直接复现 | 本机未安装 Docker | 在具备 Docker 的机器上按 `environment.md` 的命令补跑并存日志 |
| A 组独立复检（`recheck`） | 属 A 组职责 | 提交 PR 后由组长/A 组复检，`recheck` 保持 `PENDING_A_GROUP` |

## 不在本分支范围（由组长负责）

- B-10 无效候选拒绝与恢复
- B-08/B-09 的 Implicit 扩展案例（`-MMD -MP` 与 `.d` 验证）
- 统一复跑脚本汇总、环境总说明、最终 ZIP

## PR 说明

- 分支：`feature/e3-repair` → `main`
- 复核人：组长（B组组长复核成员2的 PR）
- 附：交付文件、运行证据、实际贡献、AI 使用记录（`AI_USAGE.md`）
