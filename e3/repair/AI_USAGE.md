# AI 使用记录（成员2 · E3-B06 ~ B-09）

> **待成员2复核**：本表中的“人工判断”一栏，部分条目是本次会话中 AI 自行发现并修正的
> 工程问题（已如实标注为“会话自查”），并非成员2本人的指令。请在合并前把由你本人做出的
> 判断补齐为“人工”，把不属于你的条目改为真实归属——不要把 AI 的自查写成人的决策。

| 项目 | 记录 |
|---|---|
| 使用角色 | B组成员2（基本修复负责人） |
| 工具 | Claude Code（终端 agent） |
| 任务范围 | B-06 ~ B-09：固定 MD 报告、对应源码与 Makefile、修复前漏重建证据、参考 Patch、修复后增量构建验证与复跑说明 |
| 提示摘要 | 按 E2 契约中的 `MD-CLIB-001`（MISSING，CONFIRMED）构造最小复现工程，复现“改头文件不触发重编译”的漏重建，给出 macro 风格参考 Patch 并验证修复 |

## AI 建议

1. **复现工程形态**：不克隆 `clibs/clib`（当时无网络、无 Docker），改为构造自包含的最小
   C 工程 `repro/`，保留 MD-CLIB-001 的等价机理：`clib-configure` 把
   `src/common/clib-settings.h` 中的 `CLIB_VERSION` 宏编译进二进制，但 Makefile 未声明
   该头文件为前置依赖。
2. **保留 RD 但不修**：在 Makefile 中保留 `clib-search` 对 `src/common/unused-example.h`
   的冗余声明（RD-CLIB-001），以保持与 E2 契约的对应，但明确不纳入本轮修复范围
   （MDFixer 只消费 CONFIRMED MISSING）。
3. **声明风格**：参考 Patch 采用 macro（变量）风格 `CLIB_CONFIGURE_HDRS`，理由是原
   Makefile 已使用 `CC`/`CFLAGS`/`BINS` 变量范式，改动最小且声明显式可追溯；
   implicit（`-MMD -MP` + `.d`）风格留给组长的扩展案例（分工表已如此划分）。
4. **复跑脚本**：把 B-07/B-09 固化为 `rerun.sh`，在临时工作区执行并做断言，避免污染
   仓库工作区、避免提交二进制产物。
5. **补丁可应用性**：补丁路径以仓库根为基准（`a/e3/repair/repro/Makefile`），
   在 repro 副本中应用时用 `-p4` 剥前缀，使两种消费场景都能干净应用。

## 判断与修正（按真实归属标注）

| # | 事项 | 归属 | 说明 |
|---|---|---|---|
| 1 | 采纳上述 1–5 条建议 | **AI 自查 / 待人工确认** | 本会话中由 AI 直接实施，成员2 需确认是否同意 |
| 2 | 修正 dependency 取值 | **AI 自查** | 最初沿用了 E2 契约样例的占位值 `src/common/clib-settings.c`；核对后发现 `.c` 本身已是 Makefile 前置，改它本来就会触发重编译，**无法暴露漏重建**，真正缺失的前置是头文件 `src/common/clib-settings.h`。已改为头文件，并在 `md-report.json` 的 `_note` 与 `repair-report.md` 中标注与 E2 样例的差异。 |
| 3 | 修正 `rerun.sh` 秒级时间戳假阴性 | **AI 自查（实测发现）** | 首次跑脚本时 B-09 断言失败：改头文件后 `make` 仍报 `Nothing to be done`。原因是构建与改文件落在同一秒。已在 `set_version()` 中加入 `sleep 1` + `touch`。 |
| 4 | 修正 `rerun.sh` 变量名解析错误 | **AI 自查（实测发现）** | 脚本中全角括号紧跟 `$PATCH_STRIP`，bash 在 UTF-8 locale 下把全角字符并入变量名，报 `unbound variable`。已改为 `(strip=${PATCH_STRIP})`。 |
| 5 | 修正补丁应用方式 | **AI 自查（实测发现）** | 初次写成 `patch apply`（不存在该子命令）。已改为优先 `git apply -p4`，回退 `patch -p4`。 |
| 6 | 限定修复范围：只修 MISSING | **待人工确认** | 明确不“顺手优化”（不补 `unused-example.h`、不引入 `-MMD -MP`），保持与 MDFixer 契约一致。成员2 需确认此边界。 |
| 7 | 如实写出环境差异 | **待人工确认** | 明确写出“实际在 macOS/clang 上等价复现，非 `ubuntu22.04-gcc-make-default` 原配置直接复现”，并给出 Docker 补跑命令。成员2 需确认该表述。 |

## 人工拒绝（据分工与契约推导，待成员2确认）

- 不把 `repro/` 描述为 `clibs/clib` 的真实克隆或真实构建结果。
- 不宣称已在 Ubuntu 22.04 容器中运行——本机无 Docker，无法验证。
- 不把 `recheck` 标为 `PASSED` / `ACCEPT`：A 组独立复检尚未进行，保持 `PENDING_A_GROUP`。
- 不伪造镜像 ID、构建日志或退出码；所有日志均为 `rerun.sh` / 手工命令的真实输出。

## 验证（实际执行过）

- `bash e3/repair/rerun.sh` 退出码 `0`，B-07、B-09 全部断言 PASS
  （证据：`evidence/rerun-script.log`）。
- `git apply --check e3/repair/fix.patch` 在仓库根干净通过。
- 修复前后行为对照：改头文件后 `make` 由 `Nothing to be done` 变为实际重编译，
  二进制输出由旧值 `0.1.0` 变为新值 `0.3.0`。

## 未执行的验证（诚实标注）

- `ubuntu22.04-gcc-make-default` 原配置容器下的直接复现（本机无 Docker、无外网）。
- A 组独立复检（`recheck` 仍为 `PENDING_A_GROUP`）。
- `clibs/clib` 真实仓库 C0 commit 的构建（未克隆到源码）。
