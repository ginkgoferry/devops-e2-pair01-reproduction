# 成员 1 构建与运行环境记录

负责人：241250099
验证日期：2026-10-18

## 服务器与输入版本

服务器为 Ubuntu 22.04、x86_64，Docker Server 为 29.1.3。成员 1 服务器克隆当前记录的源码 SHA 为：

```text
5c981363a9f23a62afc49a121d5bd56090b1c3e4
```

该克隆的本地 Git 身份为 `241250099 <241250099@localhost>`，远程仓库为本组 GitHub 仓库。

服务器实际可见内存约 1.7 GiB，低于 E4 `doctor.py` 要求的 3.5 GiB。因此本次记录不声称 `make all` 验收通过，也不修改资源阈值。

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

日志显示固定镜像解析成功，并在安装 `git` 时从 `deb.debian.org` 下载缓慢；本次没有生成新的成员 1 镜像，因此没有伪造镜像 ID。服务器上已有的旧镜像 `e4-draft:241051006` 的 ID 是 `sha256:661ffa7538a97cb96cc15186343c734ed2d51a792a621397816560aa91a289a7`，不作为本次构建结果。

## B-05 Docker socket 验证

服务器 Docker socket 权限为 `0660`，组号为 `1000`。使用已有服务镜像进行权限验证：

```sh
docker run --rm --group-add 1000 \
  -v /var/run/docker.sock:/var/run/docker.sock \
  e4-draft:241051006 sh -lc 'id; docker version'
```

结果显示容器用户为 `uid=10001(app)`，附加组包含 `1000`，并成功读取 Docker Server 29.1.3。该结果验证了 Compose 中 `group_add: "${DOCKER_GID}"` 的运行方式。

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

本人负责核对 Dockerfile 的 digest、架构、锁文件安装、非 root 用户、Compose socket 挂载和 `DOCKER_GID`。AI 用于检查配置、补充文档和设计验证命令；服务器命令由本人账号执行，构建超时和内存不足如实保留，未将失败记录写成通过。

