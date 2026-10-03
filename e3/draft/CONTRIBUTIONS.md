# E3 成员1贡献记录

| 项目 | 内容 |
|---|---|
| 角色 | DRAFT负责人 |
| 分支 | `feature/e3-draft` |
| 任务范围 | B-01～B-05 |
| 固定项目 | Tiny Greeting |
| 固定版本 | `e3-draft-v1` |
| 构建命令 | `make` |
| 功能验证 | `./hello` |

## 已完成

- 固定 `src/main.c`、`Makefile` 和预期输出；
- 编写 `Dockerfile.broken`，验证缺少 `make` 时构建失败；
- 编写 `Dockerfile.reference`，安装 `gcc`、`make`、`libc6-dev` 并成功构建；
- 在容器中运行 `./hello`，记录输出、退出码和镜像 ID；
- 编写 `run.ps1`，支持从仓库根目录重复执行并生成证据。

## 证据

证据保存在 `evidence/`：

- `broken-build.log`
- `reference-build.log`
- `container-run.log`
- `image-id.txt`
- `pinned-version.txt`
- `source-sha256.txt`
- `docker-info.txt`

## 未完成项

本分支范围内没有未完成项。统一复跑脚本和最终 ZIP 由组长负责。
