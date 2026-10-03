# E3-B02 MDFixer 真实修复（成员2 · B-06 ~ B-09）

本目录是 B 组成员2 在 E3 阶段的交付：真实上游项目上的固定 MD 报告、修复前漏重建证据、
参考 Patch、修复后增量构建验证，以及一键复跑脚本。

**固定对象是真实仓库 `clibs/clib` 的 C0 commit，不是手工构造的样例工程。**
`rerun.sh` 会克隆上游并按 sha256 校验关键文件，确保复用的是未经改动的上游源码树。

## 目录结构

| 路径 | 说明 |
|---|---|
| `sample/PINNED.json` | 固定样本清单：仓库、C0/C1/C2、sha256、构建与验证命令（B-06） |
| `sample/Makefile.C0` | C0 的 `Makefile` 原文（缺陷版本，第 52 行漏 `$(COMMON_SRC)`） |
| `sample/Makefile.C1-reference` | C1 的 `Makefile` 原文（上游修复版本） |
| `md-report.json` | 固定 MD 报告（`provenance=B_GROUP_ORACLE`，分离人工预期 `oracle` 与实测 `measured`，非 E2 契约样例） |
| `repair-report.md` | 修复报告：修复理由、声明风格、与上游 C1 的关系（B-08） |
| `fix.patch` | 参考 Patch，与上游 C1 对 `Makefile` 的改动逐字节等价，`git apply` 可干净应用 |
| `evidence/B07-before.log` | 修复前漏重建证据（B-07） |
| `evidence/B09-after.log` | 修复后增量构建验证证据（B-09） |
| `evidence/header-case-after-macro-fix.log` | 宏修复的已知边界：头文件仍未被覆盖（交接组长） |
| `evidence/rerun-script.log` | `rerun.sh` 全流程输出（最新一次运行） |
| `evidence/rerun-<RUN_ID>.log` | 按运行日期另存的完整日志（如 `rerun-20261003.log`），保留历史证据 |
| `rerun.sh` | 统一复跑脚本，一键重跑 B-07 与 B-09 |
| `environment.md` | 环境与工具版本、与 `configuration_id` 的差异、复跑说明 |

## 固定对象

| 项 | 值 |
|---|---|
| finding | `MD-CLIB-001`（`MISSING`，CONFIRMED） |
| 上游仓库 | `https://github.com/clibs/clib.git` |
| commit | `29b81162e796c6efa45d2ad42db8b191a04f771f`（C0） |
| 缺陷规则 | `Makefile:52` —— `$(BINS): $(SRC) $(MAKEFILES) $(OBJS)`，配方里用了 `$(COMMON_SRC)` 却没声明为前置依赖 |
| configuration_id | `ubuntu22.04-gcc-make-default`（本次为 macOS 等价复现，Ubuntu 原配置**尚未验证**，见 `environment.md`） |
| build_file | `Makefile` |
| 构建命令 | `make clean && make` |
| 验证命令 | 在只含 `clib.json` 的目录中执行 `<repo>/clib-configure`，预期退出码 `0` 且输出含 `configured 0 packages` |

## 缺陷与修复一句话概括

C0 的 `$(BINS)` 规则把 `src/common/*.c` 编译进了每个二进制，却没有把 `$(COMMON_SRC)`
声明为前置依赖 → 改 `src/common/clib-settings.c` 后普通 `make` 不重链接（漏重建）。
修复即把 `$(COMMON_SRC)` 补进前置依赖；上游在 C1 做了**完全相同**的一行改动。

## 一键复跑

```bash
bash e3/repair/rerun.sh          # 依次跑 B-07 与 B-09
bash e3/repair/rerun.sh b07      # 只跑 B-07
bash e3/repair/rerun.sh b09      # 只跑 B-09
```

脚本在 `${TMPDIR:-/tmp}/e3-repair-rerun/run-<RUN_ID>` 的独立目录中克隆并构建（每次运行
新建目录、保留历史证据），不污染仓库工作区、不提交二进制产物。
首次运行需要网络以克隆 `clibs/clib`；若已有本地克隆可离线复用：

```bash
CLIB_REPO_DIR=/path/to/clib bash e3/repair/rerun.sh
```

依赖：`bash`、`git`、`make`、C 编译器（`cc`/`gcc`/`clang`）、`python3`。
**不需要 Docker。**

## 复跑预期结果

- **B-07（修复前）**：C0 干净构建后，在含 `clib.json` 的目录运行 `clib-configure`
  → 退出码 `0`、输出 `configured 0 packages`；把 `clib-settings.c` 里的
  `manifest_names` 改为 `{"custom-manifest.json", 0}` 后执行 `make`
  → `make: Nothing to be done for 'default'.`；再运行仍为旧行为（退出码 `0`）——漏重建复现。
- **B-07 对照组**：`make clean && make` 后同一改动立即生效（退出码变为 `244`），
  证明源码改动本身有效，只有增量构建漏掉了它。
- **B-09（修复后）**：应用 `fix.patch` 后，做同样的源码改动再执行 `make`
  → 触发全部 9 个二进制重链接；再运行 `clib-configure` → 退出码 `244`（新行为生效）。

两个阶段的脚本退出码均为 `0`。新行为退出码 `244` 是**确定值**（`clib-configure` 在
manifest 缺失时 `main()` 返回 `-ENOMEM`=`-12`，被 shell 截断为 8 位）；脚本对干净构建、
增量 `make` 和对照组的退出码均有显式断言。实测输出见 `evidence/`。

## 与 E2 契约的关系

以下为 **E2 契约样例**（`sample_only`，不代表真实运行结果）与 **E3 实测** 的对照，仅用于
核对契约与真实结果的差异，不把 E2 样例当作 E3 实测报告：

- E2 契约 `artifacts/full-c0/MD-CLIB-001.json` 记录的 dependency 是
  `src/common/clib-settings.c`，**与 E3 实测一致**，无需修正。
- `declaration_line` 由 E2 样例的 `18` 修正为实测的 `52`（C0 Makefile 中 `$(BINS)` 规则所在行）。
- E2 样例的 `verify_command` 是 `./clib -V`，它读的是 `src/version.h`（头文件），
  与 finding 的 dependency 不对应。本交付改用 `clib-configure`。建议 A 组复核时一并确认。
- `recheck` 保持 `PENDING_A_GROUP`，等待 A 组独立复检。

## 责任边界

- 本目录负责 B-06 ~ B-09（固定样本、修复前证据、参考 Patch、修复后验证）。
- B-10 无效候选拒绝与恢复、Implicit 扩展（`-MMD -MP` 与 `.d`）、统一复跑与环境汇总由组长负责。
- 本目录的补丁为 macro 风格；`evidence/header-case-after-macro-fix.log` 给出了
  Implicit 扩展的入口（头文件前置在宏修复后仍未被覆盖）。

## 可追溯

- 分支：`feature/e3-repair`
- 交付证据：`evidence/B07-before.log`、`evidence/B09-after.log`
- 相关 E2 契约：`INTERFACE.md`（REPAIR 只接受 CONFIRMED MISSING）、`REFERENCES.md`（MDFixer）
