# E3 成员1贡献记录

| 项目 | 内容 |
|---|---|
| 角色 | DRAFT负责人 |
| 分支 | `feature/e3-draft` |
| 任务范围 | B-01～B-05 |
| 固定项目 | `clibs/clib` |
| 固定版本 | `29b81162e796c6efa45d2ad42db8b191a04f771f` |
| 构建命令 | `make clean && make -j2` |
| 功能验证 | `./clib -V` |

## 已完成

- 固定 `clibs/clib` 上游仓库、C0 commit、构建命令和功能验证命令；
- 编写 `Dockerfile.broken`，验证缺少构建工具时构建失败；
- 编写 `Dockerfile.reference`，安装 `git`、`gcc`、`make`、`curl`、`libcurl4-openssl-dev`、`libc6-dev` 并成功构建；
- 在容器中运行 `./clib -V`，记录输出、退出码和镜像 ID；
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
