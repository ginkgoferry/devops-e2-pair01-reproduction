# 环境与工具版本 / 复跑说明（成员2）

## 实际执行环境

本次 B-06 ~ B-09 的真实运行环境如下（记录于 `2026-10-01`）：

| 项 | 值 |
|---|---|
| 操作系统 | macOS (Darwin 24.6.0, arm64 / Apple Silicon) |
| C 编译器 | Apple clang 16.0.0 (clang-1600.0.26.6) |
| make | GNU Make 3.81 |
| python3 | 3.12.13 |
| git | 2.39.5 (Apple Git-154) |
| Docker | **不可用**（本机未安装，且运行期间无网络） |

## 与 `configuration_id` 的差异（必须说明）

E2 契约固定的 `configuration_id` 为 `ubuntu22.04-gcc-make-default`，即在 Ubuntu 22.04
容器中使用 gcc + make 构建。**本次复跑未在 Docker 容器中执行**，而是在 macOS 上用
Apple clang 复现同一漏重建现象。原因与影响：

- 本机无 Docker、无外网，无法拉取 `ubuntu:22.04` 镜像或克隆 `clibs/clib`。
- 因此 `repro/` 是一个**自包含的最小复现工程**，不是 `clibs/clib` 的完整克隆。
  它保留了 MD-CLIB-001 的等价机理：`clib-configure` 目标依赖头文件
  `src/common/clib-settings.h` 中的 `CLIB_VERSION` 宏，但 Makefile 未声明该头文件
  前置依赖。
- 漏重建（MISSING dependency）是 **make / Makefile 层面的机理**，与编译器实现无关：
  GNU Make 3.81 在两种平台上都按前置文件时间戳判定是否重建。因此本复现在 macOS 上
  的结论（头文件未声明前置 → 不重编译 → 输出旧值）可以迁移到
  `ubuntu22.04-gcc-make-default`，但**严格来说属于等价复现，而非原配置下的直接复现**。
- 后续如需在原配置下补跑：在具备 Docker 的机器上执行
  `docker run --rm -v <repo>:/w -w /w ubuntu:22.04 bash -c "apt-get update && apt-get install -y gcc make && bash e3/repair/rerun.sh"`。

## 复跑说明

一键复跑：

```bash
bash e3/repair/rerun.sh
```

脚本行为：

1. 把 `e3/repair/repro/` 复制到 `${TMPDIR:-/tmp}/e3-repair-rerun` 临时工作区，
   **不会修改仓库工作区，也不会提交二进制产物**。
2. 阶段 B-07：干净构建 → 运行 → 改头文件 `0.1.0 → 0.2.0` → 普通 `make` → 再运行。
3. 阶段 B-09：应用 `fix.patch` → 干净重建 → 改头文件 `0.2.0 → 0.3.0` → 普通 `make`
   → 再运行。
4. 对每个关键输出做断言，全部通过返回 `0`，任一失败返回 `1`。

依赖：`bash`、`make`、C 编译器（`cc`/`gcc`/`clang`）、`python3`、`git` 或 `patch`。
**不需要网络与 Docker。**

### 关于时间戳

`set_version()` 在改写头文件前会 `sleep 1` 并 `touch` 该头文件，确保其 mtime 严格晚于
上一次构建产物，避免秒级时间戳分辨率造成的假阴性（make 误判“未变化”）。这一步只影响
测试的稳定性，不改变缺陷机理。

## 复跑预期（已实测）

| 阶段 | 检查点 | 预期 |
|---|---|---|
| B-07 | 初始运行 | `clib-configure 0.1.0`，退出码 0 |
| B-07 | 改头文件后 `make` | `make: Nothing to be done for 'all'.` |
| B-07 | 再次运行 | 仍为 `clib-configure 0.1.0`（漏重建） |
| B-09 | 应用 Patch 后干净构建 | `clib-configure 0.2.0`，退出码 0 |
| B-09 | 再改头文件后 `make` | 触发重编译（输出含 `clib-configure.c`） |
| B-09 | 再次运行 | `clib-configure 0.3.0`（修复生效） |

实测结果见 `evidence/rerun-script.log`（脚本退出码 `0`，全部断言 PASS）。

## 证据文件对应关系

| 文件 | 内容 |
|---|---|
| `evidence/B07-before.log` | B-07 修复前漏重建的原始运行记录 |
| `evidence/B09-after.log` | B-09 应用 Patch 后的增量构建验证记录 |
| `evidence/rerun-script.log` | `rerun.sh` 的完整输出（带断言判定） |
