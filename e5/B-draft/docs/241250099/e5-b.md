# E5 B组成员1复现报告

姓名/学号/小组/轨道：成员1 / 241250099 / B组 / E5 DRAFT基础复现

云主机系统、架构、资源、实际工具版本：Ubuntu 22.04，x86_64；Docker Server 29.1.3；服务器个人工作目录 `/home/s241250099/241250099/e5-member1-20261028`。

仓库 URL / 提交 SHA / 服务镜像 ID：`git@github.com:ginkgoferry/devops-e2-pair01-reproduction.git` / `c748d44cca845c25355517b27f319c1e68e54321` / `sha256:0a28845f198e9c0d5ac3311aba7f05a08a6b55962c70a6544a6862111051de49`。

## 代码与模型来源

初始项目使用 `fixtures/draft/`，实际初始 Dockerfile 和提示由 `scripts/course.py e5` 生成。三次错误驱动对话均来自 DeepSeek 网页模型，网页未显示具体型号；时间约为 2026-10-28 22:05、22:07、22:09。原始回复和候选分别保存在 `work/candidate-01/` 至 `work/candidate-03/`，来源记录为 `work/candidate-0N/来源记录.json`。

三份错误驱动候选均已保存并比较。按 R1-R4 选择候选2：候选2和候选3一致，均安装 `build-essential`，保留 `FROM`、`COPY`、`RUN make` 和 `CMD`；候选1功能等价但合并了安装和构建步骤。候选1、2、3只做候选比较，正式构建和功能验证按流程只针对选定的候选2进行。候选文件中的 digest 出现了 `...` 截断写法，无法仅凭文件判断该写法是否完整来自模型原文；实验记录为人工将其替换为初始实际镜像 digest `sha256:70729b46c69b4f1e97c4822c1af3df53a1476cf5ddc6c087c0c10bc3a5678c2f`。由于服务器访问 Debian 官方源停滞，最终构建副本把 Debian 源切换为华为云镜像，原始候选和网络失败日志均保留。

## E5：原始复现

运行 `python3 scripts/course.py e5 --out work/e5-01 --build-timeout 1200`。Docker 构建到达 `RUN make`，容器内退出127，外层 Docker 构建退出1，关键行是 `/bin/sh: 1: make: not found`；采集入口按预期退出0。实际初始输入、完整 stdout/stderr、合并日志和结果文件均在 `work/e5-01/iter-01/`。

选定候选构建使用 `work/selected-candidate-02/Dockerfile.final`，构建命令如下：

```bash
docker build --progress=plain \
  -f work/selected-candidate-02/Dockerfile.final \
  -t course1027-e5-candidate:241250099 \
  work/e5-01/project \
  > work/e5-01/candidate-build-final.log 2>&1
printf '%s\n' "$?" > work/e5-01/candidate-build-exit-code.txt
```

该构建退出0。服务器访问官方 Debian 源的两次失败日志为 `candidate-build.log` 和 `candidate-build-mirror.log`；最终适配日志为 `candidate-build-final.log`。

使用构建后的同一镜像 ID 验证，命令如下：

```bash
IMAGE_ID=$(docker image inspect course1027-e5-candidate:241250099 --format '{{.Id}}')
printf '%s\n' "$IMAGE_ID" > work/e5-01/candidate-image-id.txt
docker run --rm --network none --cpus 1 --memory 256m --pids-limit 64 "$IMAGE_ID" \
  > work/e5-01/verify.log 2> work/e5-01/verify-stderr.log
printf '%s\n' "$?" > work/e5-01/verify-exit-code.txt
```

验证退出0，stdout 为 `hello E3`，stderr 为空。验证文件为 `candidate-image-id.txt`、`verify.log`、`verify-stderr.log` 和 `verify-exit-code.txt`。

## 故障与限制

本次只复现 Tiny Greeting 小项目，不代表大型项目或所有基础镜像。服务器无法直接访问 GitHub SSH，因此共同版本通过 Git bundle 导入；Debian 官方源下载停滞，最终构建记录了华为云源适配。未将网络失败误判为目标构建失败。

## 证据索引

|阶段|证据相对路径|命令/状态/退出码|说明|
|---|---|---|---|
|E5初始失败|`work/e5-01/iter-01/`|采集入口0；Docker build 1|真实 `make: not found`|
|候选来源|`work/candidate-01/` 至 `work/candidate-03/`|三次独立 DeepSeek 对话|提示、原始回复、Dockerfile、来源记录|
|候选构建|`work/e5-01/candidate-build-final.log`|0|候选2，华为云 Debian 源适配|
|功能验证|`work/e5-01/verify.log`|0|输出 `hello E3`|
