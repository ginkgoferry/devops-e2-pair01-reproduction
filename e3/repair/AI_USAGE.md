# AI 使用记录（成员2 · E3-B06 ~ B-09）

> 归属说明：本表“归属”一栏区分了**会话自查**（AI 在会话中自行发现并修正）与
> **人工**（成员2 本人的判断/指令）。成员2 已按实际参与情况复核，以下归属为最终版本，
> 不再保留“待确认”项。

| 项目 | 记录 |
|---|---|
| 使用角色 | B组成员2（基本修复负责人） |
| 工具 | Claude Code（终端 agent） |
| 任务范围 | B-06 ~ B-09：固定 MD 报告与样本、修复前漏重建证据、参考 Patch、修复后增量构建验证与复跑说明 |
| 提示摘要 | 按 E2 契约 `MD-CLIB-001`（MISSING，CONFIRMED）在真实上游 `clibs/clib` 上复现漏重建、给出 macro 风格参考 Patch 并验证修复 |

## 重要：一次被人工拦下的返工

本目录**第一版**（commit `39f065e`）的 `repro/` 是 AI 在无网络假设下**自行构造的最小
C 工程**，内容并非来自 `clibs/clib`，并且写入了错误的技术事实：

| 错误项 | 第一版声称 | 实测事实 |
|---|---|---|
| 缺失的前置 | 头文件 `src/common/clib-settings.h` | 源文件 `src/common/*.c`（上游 C1 修的就是这个） |
| 缺陷载体 | `clib-settings.h` 里的 `CLIB_VERSION` 宏 | C0 的 `clib-settings.h` **根本没有这个宏** |
| 上游状态 | 未克隆到源码 | 网络当时可用，`clibs/clib` 可克隆 |

成员2 在复核时指出 ADR 已约定「E2 契约和 E3 复现选用 `clibs/clib` 及 C0、C1、C2」
（`ADR.md:16`），要求核对。核对后确认上述问题，**整个 `repro/` 已删除**，改为直连真实
上游仓库复现。

**教训（供本组后续参考）**：当环境限制（如“无网络”）只是会话早期的假设时，AI 可能据此
构造替代品并把它写得像真实产物。凡声称来自外部仓库的文件，必须能给出 clone 命令与
commit，并用哈希校验 —— 本版 `rerun.sh` 已把 sha256 校验写进流程。

## AI 建议

1. **固定样本形态**：直接克隆上游 `clibs/clib` 到临时工作区并检出 C0，用 sha256 校验
   `Makefile` 与 `src/common/clib-settings.c`，不把上游源码 vendored 进本仓库
   （避免副本漂移，也让“样本确实是上游原文”可被独立验证）。
2. **可观察行为的选择**：`clib-configure` 通过 `manifest_names[]`（定义在
   `src/common/clib-settings.c`）查找 manifest。改这个数组即可得到**无需网络**的确定性
   行为变化：改动前在含 `clib.json` 的目录里退出码 `0` 且输出 `configured 0 packages`，
   改动后退出码 `244` 且无该输出。
3. **设置对照组**：B-07 除“改完不重建”外，追加 `make clean && make` 对照组，证明源码
   改动本身有效 —— 排除“改动根本没生效”这一竞争解释。
4. **声明风格**：参考 Patch 采用 macro（变量）风格，把已有的 `$(COMMON_SRC)` 补进
   `$(BINS)` 前置依赖；implicit（`-MMD -MP` + `.d`）留给组长的扩展案例（分工表已如此划分）。
5. **复跑脚本**：把 B-07/B-09 固化为 `rerun.sh`，在临时工作区执行并做断言，不污染仓库
   工作区、不提交二进制产物；支持 `CLIB_REPO_DIR` 以便离线复用已有克隆。
6. **如实标注环境差异**：`configuration_match` 标为 `EQUIVALENT`，并给出 Docker 补跑命令。

## 判断与修正（按真实归属标注）

| # | 事项 | 归属 | 说明 |
|---|---|---|---|
| 1 | 删除手工构造的 `repro/`，改接真实上游仓库 | **人工提出，AI 执行** | 成员2 依据 `ADR.md:16` 的约定要求核对，核对后确认第一版不符合约定并返工 |
| 2 | 采纳上述 1–6 条建议 | **人工采纳（AI 提出）** | 成员2 复核后确认采纳；其中建议 5（复跑脚本）按本轮复核要求补为「每次运行独立目录 + 显式退出码」 |
| 3 | 修正 dependency 的误判 | **AI 自查（本轮）** | 第一版把缺失前置写成头文件 `.h`，与 E2 契约和上游 C1 都不符；实测确认真实缺失的是 `$(COMMON_SRC)`=`src/common/*.c`，即 E2 原记录的 `.c` 本来就是对的 |
| 4 | 修正 `declaration_line` 18 → 52 | **AI 自查（实测）** | C0 Makefile 中 `$(BINS)` 规则实际在第 52 行 |
| 5 | 发现并记录 `verify_command` 的契约不一致 | **AI 自查（实测）** | E2 样例的 `./clib -V` 走头文件路径，与 finding 的 dependency 不对应，已提请 A 组复核 |
| 6 | 记录宏修复的已知边界（头文件仍不覆盖） | **AI 自查（实测）** | 打补丁后改 `src/version.h` 仍 `Nothing to be done`，作为组长 Implicit 扩展的入口 |
| 7 | 修正 `rerun.sh` 的中文全角字符吞变量名 | **AI 自查（实测发现）** | bash 3.2 在 UTF-8 locale 下把紧跟变量名的全角括号并入变量名，报 `unbound variable`；已改为 `${VAR}` 形式，并在脚本头部写明该坑 |
| 8 | 改为「一次克隆 + 本地镜像」 | **AI 自查（实测发现）** | 原实现 B-07/B-09 各克隆一次，实测中第二次克隆遇到网络中断导致整轮失败；现改为先克隆到 `mirror`，两阶段从镜像本地复制，整次运行只需一次网络操作 |
| 9 | 限定修复范围：只修 MISSING | **人工确认** | 明确不“顺手优化”（不引入 `-MMD -MP`），保持与 MDFixer 契约一致；Implicit 扩展留给组长 |
| 10 | 如实写出环境差异 | **人工确认** | 明确写出“macOS/clang 上等价复现，Ubuntu 原配置尚未验证”，并补显式 244 退出码与独立运行目录 |

## 人工拒绝 / 未做（成员2确认）

- 不把手工构造的工程当作上游项目（第一版已因此返工）。
- 不宣称已在 Ubuntu 22.04 容器中运行 —— 本机无 Docker，无法验证。
- 不把 `recheck` 标为 `PASSED` / `ACCEPT`：A 组独立复检尚未进行，保持 `PENDING_A_GROUP`。
- 不伪造镜像 ID、构建日志或退出码；`evidence/` 下所有日志均为命令的真实输出。

## 本轮复核（成员2 · 2026-10-03）

成员2 对照 PPT 复核上一版交付，提出 5 处修正，均为**人工提出、AI 执行**：

1. `md-report.json` 标明 `provenance=B_GROUP_ORACLE`，把人工预期（oracle）与实测结果
   （measured）分开，不再引用 E2 契约样例（`artifacts/full-c0/*`，`sample_only`）作为实测报告。
2. 环境结论明确为 macOS + Apple clang 等价复现，Ubuntu 原配置标注「尚未验证」。
3. `rerun.sh` 补齐增量 `make` 与对照组的构建退出码检查；新行为断言**明确退出码 244**
   （`-ENOMEM` 截断），不再只判「非 0」。
4. `rerun.sh` 每次运行创建独立目录 `run-<RUN_ID>`，保留历史证据（PPT E3/13 要求）。
5. 补齐贡献与 AI 使用记录中的「待确认」项，按实际参与归属标注。

## 验证（实际执行过）

- `bash e3/repair/rerun.sh b07` 与 `bash e3/repair/rerun.sh b09` 退出码均为 `0`，
  全部断言 PASS（证据：`evidence/rerun-script.log`）。
- `git clone https://github.com/clibs/clib.git` + 检出 C0 + sha256 校验通过
  （`Makefile` 与 `src/common/clib-settings.c` 均与 `sample/PINNED.json` 一致）。
- `git apply e3/repair/fix.patch` 在 C0 源码树上干净通过。
- 行为对照：改 `src/common/clib-settings.c` 后 `make` 由 `Nothing to be done`
  变为实际重链接，`clib-configure` 退出码由 `0` 变为 `244`。
- 边界实测：打补丁后改 `src/version.h` 仍不触发重建（`evidence/header-case-after-macro-fix.log`）。
- `python3 validate.py`（E2 契约校验）仍全部通过。

## 未执行的验证（诚实标注）

- `ubuntu22.04-gcc-make-default` 原配置容器下的直接复现（本机未安装 Docker）。
- A 组独立复检（`recheck` 仍为 `PENDING_A_GROUP`）。
