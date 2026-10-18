# 成员 1 构建与运行环境记录

负责人：241250099
验证日期：2026-10-18

## 服务器与输入版本

服务器为 Ubuntu 22.04、x86_64，Docker Server 为 29.1.3。服务器最初克隆的 `main` SHA 为：

```text
5c981363a9f23a62afc49a121d5bd56090b1c3e4
```

该 SHA 仅用于标记初始克隆，不是最终实测版本。成员 1 PR 的最终实测源码 SHA 为 `dd6554543fc310c4001b552b1468419bb7104ab1`；服务器快照目录中由该提交导出的本地快照提交为 `1438a5f2d55b7703410fa151c5a4cc3efcea1755`。本地 Git 身份为 `241250099 <241250099@localhost>`。



## B-03 固定镜像核验

`services/draft/Dockerfile` 固定了以下 digest：

```text
python: sha256:f82c96458eedc847b233e582eb31336f4954b39cae020b6dcf5b3ed0e5cbcd74
docker CLI: sha256:9190b0613792e658a7783cf14b2d5ace5941bb68ede7276922ea36ee457d76ad
```

服务器上的 `docker buildx imagetools inspect` 显示两个 digest 都有 `linux/amd64` manifest，与服务器架构一致。Docker CLI 镜像版本为 28.5.1；Python 镜像标注为 3.13.14-slim-trixie。

服务器直连 `deb.debian.org` 下载很慢，因此 Dockerfile 提供 `DEBIAN_MIRROR` 构建参数，默认使用 `repo.huaweicloud.com`；构建时可用 `--build-arg DEBIAN_MIRROR=<镜像域名>` 替换。该参数只改变 Debian 软件源位置，不改变固定基础镜像或 Python 依赖哈希。

依赖通过 `requirements-dev.lock` 和 `pip install --require-hashes` 安装，Dockerfile 创建 UID 10001 的 `app` 普通用户。

## B-04 构建证据

构建命令：

```sh
cd ~/241250099/research-repo/e4/B-draft
make RUN=work/member1-build-20261018 build
```

第一次构建因下载 Debian 软件包超时，退出码为 124，日志为：

```text
work/member1-build-20261018/build.log
```

重试目录为：

```text
work/member1-build-20261018-retry/build.log
```

前两次日志显示固定镜像解析成功，但 `deb.debian.org` 下载缓慢。切换到本分支的 `repo.huaweicloud.com` 后，构建成功：

```text
源码快照提交：1438a5f2d55b7703410fa151c5a4cc3efcea1755（由 PR SHA 导出的服务器本地快照）
证据目录：work/member1-build-20261017T171517Z/
构建退出码：0
镜像：e4-draft:241250099
镜像 ID：sha256:c36ae05aa7d3ddf2c76efff3cf614570a1cbc2b18b180ef931ec367d004df311
架构：amd64
```

该目录包含 `source.json`、`build.log`、`image.json` 和 `toolchain.lock`。服务器归档由本地提交 `d1e6125` 生成；因归档不含原仓库 `.git`，服务器在快照目录初始化了本地提交，不能将 `1438a5f2...` 当作远程仓库提交号。

## B-05 Docker socket 验证

服务器 Docker socket 权限为 `0660`，组号为 `1000`。使用已有服务镜像进行权限验证：

```sh
docker run --rm --group-add 1000 \
  -v /var/run/docker.sock:/var/run/docker.sock \
  e4-draft:241051006 sh -lc 'id; docker version'
```

结果显示容器用户为 `uid=10001(app)`，附加组包含 `1000`，并成功读取 Docker Server 29.1.3。该结果验证了 Compose 中 `group_add: "${DOCKER_GID}"` 的运行方式。

使用新构建镜像运行 `make test smoke` 的证据目录为 `work/member1-validation-20261017T171913Z/`：单元测试 `15 passed`，标准冒烟 `passed=true`，构建退出码为 1 且包含真实的 `make: not found`。

同一快照运行 `python3 -m unittest discover -s scripts/tests -q`，结果为 13 项通过。密钥扫描覆盖研究仓库已跟踪文件、Git 历史和 `e4-draft:241250099`，结果为未发现问题，退出码 0。

### 最终分项复跑

使用 PR 最终实测提交 `dd6554543fc310c4001b552b1468419bb7104ab1`，保持 `doctor.py` 的正式阈值 3.5 GiB，统一证据目录为：

```text
/home/s241250099/241250099/e4-member1-final/e4/B-draft/work/member1-final-20261018T022321Z/
```

结果：`doctor` 退出码 1，原因是实际内存 1.7 GiB 低于 3.5 GiB；`build` 退出码 0；`test` 为 15 passed；`smoke` 为 `passed=true`；`scan` 退出码 0。镜像 ID 为 `sha256:46cbd764acfbf19d9788093d52055bd2adb94b3afe3cbc20f279c39990119433`。该目录包含 `source.json`、`env.json`、`build.log`、`image.json`、`toolchain.lock`、`test.log`、`smoke.json` 和 `secret-scan.txt`。

### 低配环境流程演示

在独立快照中临时将 `doctor.py` 的最低内存阈值设为 1.5 GiB，运行完成后已恢复为 3.5 GiB。该次运行不是正式资源验收，证据目录为：

```text
/home/s241250099/241250099/e4-member1-final/e4/B-draft/work/member1-lowmem-20261018T023029Z/
```

该次 `make all` 退出码为 0，包含构建、15 项单测、标准冒烟和密钥扫描结果；镜像 ID 为 `sha256:ac97c6528f2f75bea1b7ceb5511252b81c15b342a611b566e85a145b7744be9c`。`source.json` 保留了临时修改记录；该结果只用于低配环境流程演示，不代表服务器满足 3.5 GiB 资源要求。

## Windows 登录与复跑

Windows PowerShell 只负责 SSH 登录，构建命令仍在远端 Ubuntu shell 执行：

```powershell
ssh -i .\s241250099 s241250099@117.78.5.76
```

登录后执行：

```sh
cd ~/241250099/research-repo/e4/B-draft
make doctor
make RUN=work/<新的UTC目录> build
```

每次复跑使用新的 `RUN` 目录，保留旧日志；不要把服务器私钥、`.env` 或 `work/` 提交到 Git。

## 个人贡献与 AI 使用

本人负责核对 Dockerfile 的 digest、架构、锁文件安装、非 root 用户、Compose socket 挂载和 `DOCKER_GID`。AI 用于检查配置、补充文档和设计验证命令；服务器命令由本人账号执行，构建超时和内存不足如实保留。

