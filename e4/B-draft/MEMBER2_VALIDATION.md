# 成员2服务与测试验证记录

记录范围：下文是10月17日分项交付历史。成员2已于10月20日在69adec6版本完成低配完整复跑及假Key检查；最终结果、证据目录及同版本对照见 [组长收尾记录](LEADER_RECORD.md)，下文“整合后重跑”已落实。

验证日期：2026年10月17日。负责人：成员2（241250096）。

本记录覆盖B-06～B-08及个人B-10的分项验证。服务器内存仍不满足
`make doctor`的3.5 GiB要求，因此这里不声称`make all`或B-11最终验收通过。
个人原始日志按分工要求保存在服务器，不提交到Git。

## 源码与运行环境

| 项目 | 值 |
| --- | --- |
| 分支 | `feature/e4-b-tests` |
| 验证基线完整SHA | `bbcd55bd05cc2fa7ad612feb484d5122401a65f9` |
| 本次修订补丁SHA-256 | `58c18c854152767e288fe83eb85882af5e3c3455834eb790b47b1faeaeee6f43` |
| `smoke.py` SHA-256 | `7bafe2c9c162d1732efb348877401e8eb1e79cbb7493a042e9865ebfea6e64ca` |
| `test_cli.py` SHA-256 | `eb78e22e8e7989ff5980a5882cb08cd36454523df56aaddd184230ea6fa2ed9a` |
| 服务器源码快照 | `/home/s241250096/241250096/e4-member2-validation-20261017` |
| 快照文件哈希清单 | `/home/s241250096/241250096/e4-member2-validation-20261017/evidence/source-files.sha256` |
| 服务镜像 | `e4-draft:241051006` |
| 镜像ID | `sha256:8ee4b235824b8633bf90b4a07bbc6395dd7155947fc6036914f6fc4dac615082` |
| Docker Server | `29.1.3` |
| 宿主机挂载 | `/home/s241250096/241250096/e4-member2-validation-20261017:/workspace` |
| 容器工作目录 | `/workspace/services/draft` |
| Docker socket | `/var/run/docker.sock:/var/run/docker.sock`，附加组号`1000` |

服务器快照是在上述完整提交上覆盖本次两个修订文件后生成的。完整提交合并后，
B-11须从最终`main`重新克隆，以新的`git rev-parse HEAD`替换本节SHA并重跑，
不能把本次分项快照写成最终统一版本验收。

## 证据索引

所有路径均位于：

```text
/home/s241250096/241250096/e4-member2-validation-20261017/evidence/
```

| 验证项 | 日志 | 结果 |
| --- | --- | --- |
| 完整单元测试 | `test.log` | `15 passed`，退出码0 |
| 标准冒烟 | `smoke-standard.log` | Docker构建退出1；真实错误为`/bin/sh: 1: make: not found`；`passed=true`；CLI退出0 |
| 伪造错误回归 | `smoke-echo-regression.log` | `RUN echo "make: not found" && exit 42`；`make_error_line=null`；`unexpected_build_failure`；CLI退出1 |
| 构建超时 | `smoke-timeout.log` | `RUN sleep 5`，`--timeout 1`；`build_timeout`；CLI退出1 |
| 异常及超时单测 | `unit-abnormal-timeout.log` | Docker缺失、版本查询超时、构建超时及错误结果判据共6项通过 |
| 正常密钥扫描 | `secret-scan.txt` | 扫描1143个已跟踪文件、Git历史及服务镜像，退出0 |
| 假Key检出 | `fake-key-detected.log` | 临时Git目录中的假Key被检出，扫描退出1，日志仅显示掩码 |
| 假Key清理复扫 | `fake-key-cleanup-rescan.log` | 假文件从索引和文件系统删除，复扫退出0，`git status --short`为空 |
| 复跑元数据 | `replay-info.txt` | 记录SHA、镜像、挂载目录、Docker版本和各命令退出码 |

假Key临时目录为
`/home/s241250096/241250096/e4-member2-validation-20261017/fake-key-check`。
验证后已删除`fake.env`并取消暂存；按完整假值搜索没有残留。

## 复跑命令

先登录服务器并设置公共变量：

```sh
cd /home/s241250096/241250096/e4-member2-validation-20261017
ROOT=$PWD
IMAGE=e4-draft:241051006
DOCKER_GID=$(stat -c %g /var/run/docker.sock)
```

容器运行前缀如下，当前代码目录挂载到`/workspace`：

```sh
docker run --rm --group-add "$DOCKER_GID" \
  -v /var/run/docker.sock:/var/run/docker.sock \
  -v "$ROOT:/workspace" \
  -w /workspace/services/draft \
  "$IMAGE"
```

各验证命令：

```sh
# 单元测试
<容器运行前缀> pytest -q

# 标准冒烟
<容器运行前缀> python3 -m draft smoke \
  --fixture ../../fixtures/draft \
  --tag e4-smoke-broken:member2-regression

# 伪造字符串异常样例
<容器运行前缀> python3 -m draft smoke \
  --fixture ../../fixtures/echo-case \
  --tag e4-smoke-echo:member2-regression

# 真实构建超时
<容器运行前缀> python3 -m draft smoke \
  --fixture ../../fixtures/timeout-case \
  --tag e4-smoke-timeout:member2-regression \
  --timeout 1

# 仓库、Git历史及镜像密钥扫描
python3 scripts/secret_scan.py \
  /home/s241250096/241250096/research-repo \
  --env-file "$ROOT/.env" \
  --history \
  --image "$IMAGE"
```

其中`fixtures/echo-case/Dockerfile.broken`的关键指令为
`RUN echo "make: not found" && exit 42`；`fixtures/timeout-case/Dockerfile.broken`
的关键指令为`RUN sleep 5`。这两个目录只用于服务器分项验证，不替换仓库中的标准样例。
