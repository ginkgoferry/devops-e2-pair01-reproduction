# 环境与工具版本 / 复跑说明（成员2）

## 实际执行环境

本次 B-06 ~ B-09 的真实运行环境如下（记录于 `2026-10-02`，复跑于 `2026-10-03`）：

> **环境结论（一句话）**：实际在 **macOS + Apple clang** 上做**等价复现**；契约配置
> `ubuntu22.04-gcc-make-default`（Ubuntu 22.04 + gcc + make）**尚未验证**，因本机无 Docker。
> 旧 ADR 沿用的是 Ubuntu 容器配置（原计划统一 Linux），此处如实标出差异。

| 项 | 值 |
|---|---|
| 操作系统 | macOS (Darwin 24.6.0, arm64 / Apple Silicon) |
| C 编译器 | Apple clang 16.0.0 (clang-1600.0.26.6) |
| make | GNU Make 3.81 |
| curl | libcurl 8.7.1（`curl-config`，`clibs/clib` 的构建依赖） |
| python3 | 3.12.13 |
| git | 2.39.5 (Apple Git-154) |
| Docker | **不可用**（本机未安装 docker / colima / podman） |
| 网络 | 可用（`git clone https://github.com/clibs/clib.git` 成功） |

## 被测对象

被测对象是**真实上游仓库**，不是手工构造的样例：

```
https://github.com/clibs/clib.git @ 29b81162e796c6efa45d2ad42db8b191a04f771f (C0)
```

`rerun.sh` 每次克隆后都会校验：

| 文件 | 期望 sha256 |
|---|---|
| `Makefile` | `413393d0156b83d4b5f6ded4e53dae2f86be0136e9f57ab0c3b839cc7f80e4ad` |
| `src/common/clib-settings.c` | `eb339c8ed96452b8c0c928a3b4b52bca1e760b2ac989d94d6a7816f6ba435102` |

校验失败脚本立即报错，因此证据中的构建结果一定对应上游原始源码。

## 与 `configuration_id` 的差异（必须说明）

E2 契约固定的 `configuration_id` 为 `ubuntu22.04-gcc-make-default`，即在 Ubuntu 22.04
容器中使用 gcc + make 构建。**本次复跑未在 Docker 容器中执行**，而是在 macOS 上用
Apple clang 构建真实上游源码。原因与影响：

- 本机未安装 Docker，无法运行 `ubuntu:22.04` 镜像，因此 **Ubuntu 22.04 原配置尚未验证**，无法声称在该配置下直接复现。
- 被测源码、commit、缺陷位置、构建命令、验证命令均与契约一致，**差别只在编译器与
  操作系统**。
- 漏重建（MISSING prerequisite）是 **make / Makefile 层面的机理**：`make` 按前置文件的
  时间戳判定是否重建，不涉及编译器实现。C0 的 `$(BINS)` 规则确实没有把
  `src/common/clib-settings.c` 列为前置，这一事实与编译器无关。
- 因此本复现属于**等价复现（EQUIVALENT）**，而非原配置下的直接复现。
  `md-report.json` 的 `executed_environment.configuration_match` 已如实标为 `EQUIVALENT`。
- 后续如需在原配置下补跑，在具备 Docker 的机器上执行：

  ```bash
  docker run --rm -v <repo>:/w -w /w ubuntu:22.04 \
      bash -c "apt-get update && apt-get install -y gcc make curl libcurl4-openssl-dev git \
               && bash e3/repair/rerun.sh"
  ```

## 复跑说明

一键复跑：

```bash
bash e3/repair/rerun.sh
```

脚本行为：

1. **每次运行创建独立目录** `${TMPDIR:-/tmp}/e3-repair-rerun/run-<RUN_ID>`（`RUN_ID`
   为时间戳），B-07 与 B-09 的工作树、构建日志都落在该目录内，**覆盖旧运行的产物也不会
   删除历史运行**（PPT E3/13 要求「每次运行创建新目录，保留已有工作」）。`mirror/` 是
   跨运行复用的**只读克隆缓存**，不属于单次运行证据。
2. 把 `clibs/clib` 克隆到 `mirror/`，B-07 与 B-09 各自从该镜像本地复制一份独立副本。
   **整次运行只做一次网络克隆**，网络抖动不会影响已经完成的部分；**不会修改仓库工作区，
   也不会提交二进制产物**。
3. 检出 C0 并校验 sha256。
4. 阶段 B-07：干净构建 → 基线功能验证 → 改 `src/common/clib-settings.c` → 普通 `make`
   → 再次功能验证（旧行为）→ 对照组 `make clean && make` 后再验证（新行为）。
5. 阶段 B-09：干净构建 → 应用 `fix.patch` → 干净重建 → 基线验证 → 再次改源码 →
   普通 `make` → 再次验证（新行为）。
6. 对每个关键输出与**退出码**做断言：干净构建、增量 `make`、对照组构建退出码均为 `0`；
   旧行为验证退出码为 `0`；新行为验证退出码为**明确的 `244`**。全部通过返回 `0`，任一
   失败返回 `1`。

依赖：`bash`、`git`、`make`、C 编译器（`cc`/`gcc`/`clang`）、`python3`。

### 离线复用

首次运行需要网络克隆上游。若已有本地克隆，可设置 `CLIB_REPO_DIR` 复用，全程离线：

```bash
CLIB_REPO_DIR=/path/to/clib bash e3/repair/rerun.sh
```

脚本仍会检出 C0 并校验 sha256，因此本地克隆包含哪些分支不影响结果。

### 关于时间戳

`edit_settings()` 在改写源文件前会 `sleep 1` 并 `touch` 该文件，确保其 mtime 严格晚于
上一次构建产物，避免秒级时间戳分辨率造成的假阴性（`make` 误判“未变化”）。这一步只影响
测试的稳定性，不改变缺陷机理。

## 复跑预期（已实测）

| 阶段 | 检查点 | 预期（人工预期 / oracle） |
|---|---|---|
| B-07 | 干净构建 `make clean && make` | 退出码 `0` |
| B-07 | 基线运行 | 退出码 `0`，输出含 `configured 0 packages` |
| B-07 | 改源码后 `make` | 退出码 `0`，输出 `make: Nothing to be done for 'default'.` |
| B-07 | 再次运行 | 仍为旧行为（退出码 `0`）—— 漏重建 |
| B-07 | 对照组 `make clean && make` 后运行 | 构建退出码 `0`；验证退出码 `244` —— 源码改动本身有效 |
| B-09 | 应用 Patch 后干净构建 | 退出码 `0` |
| B-09 | 再改源码后 `make` | 退出码 `0`，触发 9 条链接命令，全部带上 `clib-settings.c` |
| B-09 | 再次运行 | 退出码 `244` —— 修复生效 |

> 新行为退出码 `244` 是**确定值**：`clib-configure` 的 `main()` 在 manifest 缺失时经
> `configure_package_with_manifest_name()` 返回 `-ENOMEM`（`-12`），被 shell 截断为 8 位即
> `244`。该值由源码路径决定，与编译器/操作系统无关，Linux 下同样为 `244`。

实测结果见 `evidence/rerun-script.log`（脚本退出码 `0`，全部断言 PASS）。

## 证据文件对应关系

| 文件 | 内容 |
|---|---|
| `evidence/B07-before.log` | `rerun.sh b07` 完整输出（修复前漏重建，最新一次运行） |
| `evidence/B09-after.log` | `rerun.sh b09` 完整输出（应用 Patch 后增量构建，最新一次运行） |
| `evidence/rerun-script.log` | `rerun.sh`（两阶段）完整输出（最新一次运行） |
| `evidence/rerun-<RUN_ID>.log` | 按运行日期另存的完整日志（如 `rerun-20261003.log`），保留历史证据 |
| `evidence/header-case-after-macro-fix.log` | 宏修复后头文件仍未被覆盖的边界验证 |
