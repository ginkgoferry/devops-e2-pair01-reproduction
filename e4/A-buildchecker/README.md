# A组 E4：BuildChecker 可重复工程环境

本目录实现课件 E4 的 A 组最小交付：固定镜像与依赖、非 root 服务、资源限制、单元测试、`make + strace` 冒烟、实际运行约束检查、密钥扫描和可追溯证据目录。它是 BuildChecker 的可运行工程骨架，不声称已经实现论文中的完整依赖检测算法。

## 在 Linux 服务器运行

宿主机需要 Linux、Docker Engine（当前账号可用）、Docker Compose v2、buildx、Git、GNU Make、Bash、Python 3 和 GNU timeout。gcc 与 strace 由服务镜像提供。默认自检要求2核、3.5 GiB可见内存、40 GiB可用磁盘。构建阶段需要访问镜像和软件源，服务运行阶段禁网。

从仓库根目录设置身份并运行（将学号和邮箱替换为自己的）：

```sh
git config --local user.name '<学号>'
git config --local user.email '<学号>@localhost'
cd e4/A-buildchecker
make MIN_MEM_GIB=1.5 all
```

本组当前华为云配置为2 GiB，韩瑞已转达助教确认允许，故本组复跑使用上述显式1.5 GiB可见内存门槛；实际可见内存为1.7 GiB。默认 `make all` 仍检查3.5 GiB，满足默认资源条件的其他机器可直接使用。适配结果不改写为默认门槛通过。

成功后新目录 `work/<UTC时间>-<随机串>/` 应包含：

- `source.json`：提交、工作区状态和未提交输入哈希；
- `env.json`：Linux、资源、Docker/Compose/buildx、Git身份；
- `build.log`、`image.json`、`toolchain.lock`：镜像和实际工具版本；
- `test.log`：容器内单元测试；
- `runner-test.log`：宿主机证据链、自检及扫描脚本测试；
- `smoke.json`、`trace.log`：固定样例构建、输出1及 `config.h` 的 `openat` 证据；
- `make.stdout.log`、`make.stderr.log`、`app.stdout.log`、`app.stderr.log`：冒烟原始构建和程序日志；
- `secret-scan.txt`：仓库文件、暂存区、当前运行日志、Git历史、镜像构建历史及环境变量扫描。
- `runtime-policy.json`：实际UID、网络、CPU/内存/进程限制、ptrace允许集合和no-new-privileges检查。
- `summary.json`、`sha256.json`：完整运行结论及证据哈希清单。
- `secret-selftest.json`：临时仓库中的假Key检出、脱敏、清理和复扫结果。

每次重新执行 `make all` 会生成新证据目录。单独排查可执行 `make policy`、`make doctor`、`make build`、`make test`、`make smoke`、`make scan`、`make secret-selftest`。`make shell` 可进入镜像，宿主机work挂载到 `/app/work`。`make clean` 仅删除本人学号的服务镜像。

## 验收判据

`make all` 必须整体退出0。`test.log` 应为13项服务测试通过，`runner-test.log` 应为9项脚本测试通过。`smoke.json` 中 `passed=true`、`make_exit=0`、`app_exit=0`、`app_output="1"`、`config_h_opened=true`；`trace.log` 可找到成功打开 `config.h` 的 `openat`，返回值为非负文件描述符。`secret-selftest.json` 应为 `passed=true`，检出退出1、清理复扫退出0。镜像以学号命名，基础镜像按digest固定，依赖按哈希安装，默认用户不是root，Compose禁网并限制CPU、内存和进程数。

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

在服务目录执行 `python3 -m unittest discover -s tests -v` 可用标准库运行相同的13项服务测试；在本目录执行 `python3 -m unittest discover -s scripts/tests -v` 运行9项脚本测试。这些测试覆盖失败访问、超时、缺失工具、陈旧产物与trace拒绝、假Key检出清理、暂存区与工作文件不一致、日志泄露及扫描失败判定。正式容器运行仍由 `make all` 生成。

## 本地Docker预演

已安装Linux Docker的开发环境可执行：

```sh
make DOCTOR_FLAGS=--local-validation STUDENT_ID=local-e4 all
```

本地模式仅放宽个人学号身份项，依然检查Linux、Docker和资源条件，并执行同样的镜像构建、容器测试、strace、扫描及运行约束核验。`env.json` 标记 `LOCAL_ONLY`，完整通过时 `summary.json` 标记 `PASS_LOCAL`；它不代替课程服务器或另一名成员的独立运行。普通 `make all` 的学号检查保持严格。

容器默认用户为app。root宿主机执行冒烟时映射为10001，其他宿主机映射为当前非root UID，避免因宿主机身份而把服务改为root。工作目录必须可供该UID写入；不得为了冒烟改用特权容器。非root进程的有效能力集可能为空，运行约束检查记录能力边界集合，并由成功的strace冒烟检验跟踪可用性。

扫描器按已知密钥模式检查文本，镜像检查范围为构建历史和运行环境配置，不是任意二进制或全部镜像文件内容的安全证明。源码和日志不得依赖扫描器自动脱敏；真实凭据仅通过后续经审阅的运行时注入方式使用。

## 独立复跑与交付

另一名A组成员应从同一提交重新克隆，在自己的学号目录执行相同的 `make MIN_MEM_GIB=1.5 all` 命令，把提交SHA、参数、证据绝对路径及结论填写到 [RERUN_RECORD.md](RERUN_RECORD.md)。两人的 `source.json` 提交、资源参数、工具链、测试数量和smoke字段一致后，才能把E4-A04标记为DONE。

提交时只加入源码与文档，不加入 `work/` 和 `.env`。入口与当前完成边界见仓库根目录 [A_GROUP_E4_SUBMISSION.md](../../A_GROUP_E4_SUBMISSION.md)。

两份证据可先执行技术对照，再由执行成员确认身份与独立性：

```sh
python3 scripts/compare_runs.py work/<首轮> work/<复跑>
```

当前实测进展及失败记录见 [VALIDATION_20261021.md](VALIDATION_20261021.md)，历史Windows测试见 [LOCAL_VALIDATION.md](LOCAL_VALIDATION.md)。

## 助教材料核对

完整完成流程、共享仓库路径适配和官方模板差异见 [TA_ALIGNMENT.md](TA_ALIGNMENT.md)。E4个人运行不要求创建分支、提交或PR，`学号@localhost`可作为本地邮箱。官方模板为3项服务测试，本工程扩展为13项；以全部通过和冒烟语义正确为准。E5须重新生成完整strace -ff、make -p及分析证据。

显式降低内存门槛的技术运行在summary.json中标记PASS_ADAPTED，并保留PENDING_APPROVAL，不作为默认资源验收通过。新增状态回归后，当前宿主机脚本测试为9项；此前8项记录保留为历史实测。

## 最新服务器实测（2026-10-21）

韩瑞241250087已在华为云以 `9c911a17953dbfc3b772139ec6816282f9e7dce2` 的干净工作区执行 `make MIN_MEM_GIB=1.5 all`，总退出0；容器13项测试、宿主机9项测试、冒烟、扫描及运行约束检查通过。2 GiB配置由韩瑞转达助教已确认允许，实际资源与默认失败证据仍保留。

完整首轮索引见 [SERVER_VALIDATION_20261021.md](SERVER_VALIDATION_20261021.md)。241250102本人授权AI在个人新目录克隆相同SHA并以相同资源参数完成复跑，总退出0，13项服务测试、9项脚本测试及8项技术对照通过。新证据已下载并核验，见[个人复跑报告](MEMBER_241250102_VALIDATION.md)和[两轮记录](RERUN_RECORD.md)。两轮参与方式均明确记录AI辅助，不把脚本默认身份确认字段写成组长或教师已评审。
