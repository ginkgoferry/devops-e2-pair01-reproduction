# E3-B01 ~ B-05 DRAFT 交付

本目录固定论文相关项目 `clibs/clib` 的 C0 commit，用于验证 DRAFT 生成构建环境和功能验证流程。

## 固定项目

| 项目 | 内容 |
|---|---|
| 项目名 | `clibs/clib` |
| 仓库 | `https://github.com/clibs/clib.git` |
| 固定版本 | `29b81162e796c6efa45d2ad42db8b191a04f771f` |
| 构建文件 | 上游 `Makefile` |
| 构建命令 | `make clean && make -j2` |
| 功能验证 | `./clib -V` |
| 预期输出 | 包含 `clib` 版本信息 |
| 预期退出码 | `0` |

该项目和 commit 与仓库 `ADR.md` 中约定的 E3 复现对象一致。源码不 vendored 进本仓库，Dockerfile 在构建时克隆上游仓库并 checkout 固定 commit。

## Dockerfile

- `Dockerfile.broken`：只安装 `git` 和 `ca-certificates`，不安装 `make`、C 编译器和 libcurl 开发包，预期构建失败；
- `Dockerfile.reference`：安装 `git`、`gcc`、`make`、`curl`、`libcurl4-openssl-dev`、`libc6-dev`，预期构建成功并执行 `./clib -V`。

成功镜像的构建命令：

```bash
docker build -f e3/draft/Dockerfile.reference -t nju-e3-draft-reference:20261003 .
```

成功镜像的功能验证：

```bash
docker run --rm nju-e3-draft-reference:20261003
```

预期输出包含 `clib`，退出码为 `0`。

## 证据

| 文件 | 内容 |
|---|---|
| `evidence/broken-build.log` | 失败 Dockerfile 的完整构建输出和退出码 |
| `evidence/reference-build.log` | 成功 Dockerfile 的完整构建输出和退出码 |
| `evidence/container-run.log` | 容器功能验证输出和退出码 |
| `evidence/image-id.txt` | 成功镜像的镜像 ID |
| `evidence/pinned-version.txt` | Git commit 和固定版本 |
| `evidence/source-sha256.txt` | 固定清单文件的 SHA256 |
| `evidence/latest-run.txt` | 最新一次独立复跑目录名 |
| `evidence/runs/run-*/` | 每次复跑保留的独立证据目录 |
| `PINNED.json` | 固定项目、commit、构建命令和验证命令 |

## 复跑

在仓库根目录运行：

```powershell
powershell -ExecutionPolicy Bypass -File e3/draft/run.ps1
```

脚本会依次执行失败构建、成功构建、镜像 ID 查询和容器功能验证。Docker 引擎不可用时脚本直接失败，不生成伪造证据。
