# E3-B01 ~ B-05 DRAFT 交付

本目录固定一个最小 GNU Make 项目，用于验证 DRAFT 生成构建环境和功能验证流程。

## 固定项目

| 项目 | 内容 |
|---|---|
| 项目名 | Tiny Greeting |
| 固定版本 | `e3-draft-v1` |
| 源码 | `src/main.c` |
| 构建文件 | `Makefile` |
| 构建命令 | `make` |
| 功能验证 | `./hello` |
| 预期输出 | `hello E3` |
| 预期退出码 | `0` |

源码版本由本目录所在 Git commit 固定。提交后将 commit 写入 `evidence/pinned-version.txt`，源码 SHA256 写入 `evidence/source-sha256.txt`。

## Dockerfile

- `Dockerfile.broken`：基础镜像中不安装 `make` 和 C 编译器，预期构建失败；
- `Dockerfile.reference`：安装 `gcc`、`make` 和 `libc6-dev`，预期构建成功并生成 `hello`。

成功镜像的构建命令：

```bash
docker build -f e3/draft/Dockerfile.reference -t nju-e3-draft-reference:20261003 .
```

成功镜像的功能验证：

```bash
docker run --rm nju-e3-draft-reference:20261003
```

预期输出为 `hello E3`，退出码为 `0`。

## 证据

| 文件 | 内容 |
|---|---|
| `evidence/broken-build.log` | 失败 Dockerfile 的完整构建输出和退出码 |
| `evidence/reference-build.log` | 成功 Dockerfile 的完整构建输出和退出码 |
| `evidence/container-run.log` | 容器功能验证输出和退出码 |
| `evidence/image-id.txt` | 成功镜像的镜像 ID |
| `evidence/pinned-version.txt` | Git commit 和固定版本 |
| `evidence/source-sha256.txt` | 源码与 Makefile 的 SHA256 |

## 复跑

在仓库根目录运行：

```powershell
powershell -ExecutionPolicy Bypass -File e3/draft/run.ps1
```

脚本会依次执行失败构建、成功构建、镜像 ID 查询和容器功能验证。Docker 引擎不可用时脚本直接失败，不生成伪造证据。
