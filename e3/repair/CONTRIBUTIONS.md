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
| B-06 | 准备固定 MD 报告及人工依据、对应版本源码和 Makefile | ✅ 完成 | `md-report.json`、`repro/`（源码 + Makefile） |
| B-07 | 重现修复前漏重建行为，保存修改头文件后仍输出旧值的证据 | ✅ 完成 | `evidence/B07-before.log` |
| B-08 | 制作参考 Patch，说明修复理由和 Makefile 声明风格 | ✅ 完成 | `fix.patch`、`repair-report.md` |
| B-09 | 应用 Patch 并验证再次修改头文件后普通增量构建能输出新结果 | ✅ 完成 | `evidence/B09-after.log`、`evidence/rerun-script.log` |
| — | 复跑说明与环境记录（配合 B-11） | ✅ 完成 | `rerun.sh`、`environment.md`、`README.md` |

## 关键结论

- **修复前**：改 `src/common/clib-settings.h` 后普通 `make` 输出
  `Nothing to be done for 'all'.`，二进制仍输出 `clib-configure 0.1.0`（旧值）——漏重建复现。
- **修复后**：同一操作触发重编译，二进制输出 `clib-configure 0.3.0`（新值）。
- **声明风格**：macro（变量）风格，与原 Makefile 变量范式一致。

## 与 E2 契约的差异（重要）

| 字段 | E2 契约样例 | E3 实测 | 处理 |
|---|---|---|---|
| `dependency` | `src/common/clib-settings.c` | `src/common/clib-settings.h` | 采用实测值，并在 `md-report.json._note` 与 `repair-report.md` 标注差异 |

E2 样例中的 `.c` 是填 schema 的占位值：`.c` 本身已是 Makefile 前置，改它会触发重编译，
无法暴露漏重建；只有头文件才体现 MISSING 依赖。

## 环境差异（重要）

契约 `configuration_id` 为 `ubuntu22.04-gcc-make-default`，但本次实际在
**macOS + Apple clang** 上运行（本机无 Docker、无外网），且 `repro/` 是自包含最小复现
工程而非 `clibs/clib` 完整克隆。漏重建属于 make/Makefile 机理，与编译器实现无关，
因此属于**等价复现**，非原配置直接复现。详见 `environment.md`。

## 未完成项与下一步

| 项 | 原因 | 下一步 |
|---|---|---|
| `ubuntu22.04-gcc-make-default` 原配置复现 | 本机无 Docker、无外网 | 在具备 Docker 的机器上按 `environment.md` 的命令补跑并留存日志 |
| `clibs/clib` C0 真实仓库构建 | 未克隆到源码 | 有网络后克隆 C0 `29b8116…` 并在容器内复跑 |
| A 组独立复检（`recheck`） | 属 A 组职责 | 提交 PR 后由组长/A 组复检，`recheck` 保持 `PENDING_A_GROUP` |

## 不在本分支范围（由组长负责）

- B-10 无效候选拒绝与恢复
- B-08/B-09 的 Implicit 扩展案例（`-MMD -MP` 与 `.d` 验证）
- 统一复跑脚本汇总、环境总说明、最终 ZIP

## PR 说明

- 分支：`feature/e3-repair` → `main`
- 复核人：组长（B组组长复核成员2的 PR）
- 附：交付文件、运行证据、实际贡献、AI 使用记录（`AI_USAGE.md`）
