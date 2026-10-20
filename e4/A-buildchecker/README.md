# A组 E4：BuildChecker 可重复工程环境

本目录实现课件 E4 的 A 组最小交付：固定镜像与依赖、非 root 服务、资源限制、单元测试、`make + strace` 冒烟、密钥扫描和可追溯证据目录。它是 BuildChecker 的可运行工程骨架，不声称已经实现论文中的完整依赖检测算法。

## 在 Linux 服务器运行

宿主机需要 Linux、Docker Engine（当前账号可用）、Docker Compose v2、buildx、Git、GNU Make、Bash、Python 3 和 GNU timeout。gcc 与 strace 由服务镜像提供。默认自检要求2核、3.5 GiB可见内存、40 GiB可用磁盘。构建阶段需要访问镜像和软件源，服务运行阶段禁网。

从仓库根目录设置身份并运行（将学号和邮箱替换为自己的）：

```sh
git config --local user.name '<学号>'
git config --local user.email '<本人邮箱>'
cd e4/A-buildchecker
make all
```

若服务器实际内存不足 3.5 GiB，可用与 B 组相同的显式适配命令 `make MIN_MEM_GIB=1.5 all` 记录低配运行结果；`env.json` 会保留适配标记。课程是否接受低配结果仍待教师/助教确认。执行成员应使用同样的参数。

成功后新目录 `work/<UTC时间>-<随机串>/` 应包含：

- `source.json`：提交、工作区状态和未提交输入哈希；
- `env.json`：Linux、资源、Docker/Compose/buildx、Git身份；
- `build.log`、`image.json`、`toolchain.lock`：镜像和实际工具版本；
- `test.log`：容器内单元测试；
- `runner-test.log`：宿主机证据链、自检及扫描脚本测试；
- `smoke.json`、`trace.log`：固定样例构建、输出1及 `config.h` 的 `openat` 证据；
- `make.stdout.log`、`make.stderr.log`、`app.stdout.log`、`app.stderr.log`：冒烟原始构建和程序日志；
- `secret-scan.txt`：仓库文件、Git历史和镜像层扫描。
- `secret-selftest.json`：临时仓库中的假Key检出、脱敏、清理和复扫结果。

每次重新执行 `make all` 会生成新证据目录。单独排查可执行 `make doctor`、`make build`、`make test`、`make smoke`、`make scan`、`make secret-selftest`。`make shell` 可进入镜像，宿主机work挂载到 `/app/work`。`make clean` 仅删除本人学号的服务镜像。

## 验收判据

`make all` 必须整体退出0。`test.log` 应为13项服务测试通过，`runner-test.log` 应为6项脚本测试通过。`smoke.json` 中 `passed=true`、`make_exit=0`、`app_exit=0`、`app_output="1"`、`config_h_opened=true`；`trace.log` 可找到成功打开 `config.h` 的 `openat`，返回值为非负文件描述符。`secret-selftest.json` 应为 `passed=true`，检出退出1、清理复扫退出0。镜像以学号命名，基础镜像按digest固定，依赖按哈希安装，默认用户不是root，Compose禁网并限制CPU、内存和进程数。

`source.json` 保存运行SHA和补丁输入哈希。`image.json` 保存本地镜像ID、架构和创建时间；基础镜像digest固定在Dockerfile首行。首次安装时apt仍读取软件源当前包，因此两人的工具版本应比较 `toolchain.lock`；若不同，保留原始记录并解释软件源或架构差异。

`.env`、`work/`、私钥和镜像不提交。扫描检出问题退出1，扫描本身失败退出2，二者都不能算通过。假Key测试只能使用虚构值，完成后同时删除文件与暂存状态，再复扫确认干净。

`make secret-selftest` 自动在临时Git仓库测试未跟踪和已暂存假Key，随后取消暂存、删除并复扫，整个过程无需真实Key。源码、暂存区与历史不要手工加入测试凭据。BuildChecker当前无需 `.env` 注入，首次运行生成的空配置仅用于后续扩展。

## B组只按本README交叉检查

待A组推送后，在B组自己的Linux账号新建空目录执行下面命令；不要在已有仓库目录里再次clone。当前交付分支为 `codex/e4-a-buildchecker`，合并后可以改成 `main`，双方对照以实际完整SHA为准。

```sh
git clone --branch codex/e4-a-buildchecker https://github.com/ginkgoferry/devops-e2-pair01-reproduction.git a-e4-readme-check
cd a-e4-readme-check
git rev-parse HEAD
git status --short
git config --local user.name '<B组执行者学号>'
git config --local user.email '<B组执行者邮箱>'
cd e4/A-buildchecker
make all
```

如果沿用B组1.5 GiB适配参数，将最后一行改成 `make MIN_MEM_GIB=1.5 all`。记录退出码与终端显示的证据目录，将SHA、命令、测试结果、smoke与扫描结论填入 [CROSS_CHECK.md](CROSS_CHECK.md)，或在PR评论中回复这些字段。遇到故障同时反馈失败阶段和日志路径。

本README之外不需要口头补充运行步骤。此检查属于相邻组README互查；A组内部两名成员同SHA复跑的记录仍由A组填写。

## 常见问题

| 现象 | 处理 |
|---|---|
| doctor报告内存不足 | 记录机器实际内存；按上述显式低配命令另开一轮，保留适配标记 |
| Docker访问被拒绝 | 使用有Docker权限的课程账号，联系服务器负责人配置后重新登录 |
| 拉取或apt下载失败 | 检查网络/镜像源，保留build.log；重新运行会创建新的目录 |
| strace Operation not permitted | 确认使用本目录Compose且包含SYS_PTRACE；检查宿主机安全策略 |
| smoke已有trace文件 | 新开一轮，不复用原证据目录；冒烟拒绝覆盖已有trace |
| 锁文件hash不符 | 保留错误；核对锁文件未被修改，依赖变更后运行make lock并提交in和lock |
| 单独test/scan找不到镜像 | 先执行make build；完整make all会依次构建后测试 |

## 本地开发检查

在服务目录执行 `python3 -m unittest discover -s tests -v` 可用标准库运行相同的13项服务测试；在本目录执行 `python3 -m unittest discover -s scripts/tests -v` 运行6项脚本测试。这些测试覆盖失败访问、超时、缺失工具、陈旧产物与trace拒绝、假Key检出清理及扫描失败判定。正式容器运行仍由 `make all` 生成。

## 独立复跑与交付

另一名A组成员应从同一提交重新克隆，在自己的账号和目录执行相同命令，把提交SHA、参数、证据绝对路径及结论填写到 [RERUN_RECORD.md](RERUN_RECORD.md)。两人的 `source.json` 提交、资源参数、工具链、测试数量和smoke字段一致后，才能把E4-A04标记为DONE。

提交时只加入源码与文档，不加入 `work/` 和 `.env`。入口与当前完成边界见仓库根目录 [A_GROUP_E4_SUBMISSION.md](../../A_GROUP_E4_SUBMISSION.md)。
