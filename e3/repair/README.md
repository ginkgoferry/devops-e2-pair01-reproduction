# E3-B02 MDFixer 真实修复（成员2 · B-06 ~ B-09）

本目录是 B 组成员2 在 E3 阶段的交付：固定 MD 报告及其人工依据、对应源码与 Makefile、
修复前漏重建证据、参考 Patch，以及修复后增量构建验证。

## 目录结构

| 路径 | 说明 |
|---|---|
| `repro/` | 固定复现项目（源码 + 有缺陷的 Makefile），对应 MD-CLIB-001 |
| `md-report.json` | 固定 MD 报告（E3 真实运行版，非 E2 契约样例） |
| `repair-report.md` | 修复报告：修复理由、声明风格、Patch 说明（B-08） |
| `fix.patch` | 参考 Patch（macro 风格），`git apply` 可干净应用 |
| `evidence/B07-before.log` | 修复前漏重建证据（B-07） |
| `evidence/B09-after.log` | 修复后增量构建验证证据（B-09） |
| `rerun.sh` | 统一复跑脚本，一键重跑 B-07 与 B-09 |
| `environment.md` | 环境与工具版本、复跑说明 |

## 固定对象

| 项 | 值 |
|---|---|
| finding | `MD-CLIB-001`（`MISSING`，CONFIRMED） |
| 上游仓库 | `https://github.com/clibs/clib.git` |
| commit | `29b81162e796c6efa45d2ad42db8b191a04f771f`（C0） |
| configuration_id | `ubuntu22.04-gcc-make-default` |
| build_file | `Makefile`（`e3/repair/repro/Makefile`） |
| 构建命令 | `make clean && make` |
| 验证命令 | `./clib-configure`，退出码 `0` |

## 缺陷与修复一句话概括

`clib-configure` 把 `src/common/clib-settings.h` 中的 `CLIB_VERSION` 宏编译进二进制，
但 Makefile 规则没有声明该头文件为前置依赖 → 改头文件后普通 `make` 不重编译（漏重建）。
修复即补上头文件前置依赖（macro 风格）。详见 `repair-report.md`。

## 一键复跑

```bash
bash e3/repair/rerun.sh
```

脚本会在 `${TMPDIR:-/tmp}` 的临时工作区中依次重跑 B-07（复现漏重建）与 B-09（应用 Patch 后验证），
不污染仓库工作区。复跑不需要网络与 Docker，只需要 `make` 和 C 编译器。

> ⚠️ **环境说明**：契约固定的 `configuration_id` 为 `ubuntu22.04-gcc-make-default`，
> 但本次实际运行环境是 macOS + Apple clang（本机无 Docker、无外网），
> `repro/` 为自包含的最小复现工程而非 `clibs/clib` 完整克隆。
> 漏重建属于 make/Makefile 机理，与编译器实现无关，故为等价复现，
> 而非原配置下的直接复现。详见 `environment.md`。

## 复跑预期结果

- **B-07（修复前）**：干净构建后 `./clib-configure` 输出 `clib-configure 0.1.0`；改头文件为
  `0.2.0` 后执行 `make` 输出 `make: Nothing to be done for 'all'.`；再次运行仍输出
  `clib-configure 0.1.0`（旧值）——漏重建复现。
- **B-09（修复后）**：应用 Patch 后，干净构建输出 `clib-configure 0.2.0`；再改头文件为
  `0.3.0` 后执行 `make` 触发重编译；再次运行输出 `clib-configure 0.3.0`（新值）——修复生效。

两步脚本退出码均为 `0`。

## 与 E2 契约的关系

E2 阶段 `contract-examples.json` 中 `MD-CLIB-001` 的 dependency 为占位值
`src/common/clib-settings.c`；E3 实际复现确认真正的 MISSING 依赖是头文件
`src/common/clib-settings.h`。本目录的 `md-report.json` 与 `repair-report.md` 采用实测值，
并在 `_note` 中标注差异。`recheck` 字段为 `PENDING_A_GROUP`，等待 A 组独立复检。

## 责任边界

- 本目录负责 B-06 ~ B-09（固定样本、修复前证据、参考 Patch、修复后验证）。
- 无效候选拒绝与恢复（B-10）、Implicit 扩展（`.d`）、统一复跑与环境汇总由组长负责。
- 本目录的补丁为 macro 风格参考 Patch；Implicit 风格属于组长的扩展案例。

## 可追溯

- 分支：`feature/e3-repair`
- 交付证据：`evidence/B07-before.log`、`evidence/B09-after.log`
- 相关 E2 契约：`INTERFACE.md`（REPAIR 只接受 CONFIRMED MISSING）、`REFERENCES.md`（MDFixer）
