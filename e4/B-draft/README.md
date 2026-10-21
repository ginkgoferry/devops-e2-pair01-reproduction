# B组E4：DRAFT可重复工程环境

本目录是E4服务骨架，包含CLI、容器、单元测试、冒烟、自检和密钥扫描。E5起才在 `services/draft/` 实现论文方法；本次不宣称完整自动DRAFT或MDFixer已经实现。

## 当前结论

截至2026年10月21日，B组三人工程改动已整合，内部验证与记录汇总完成：

- 成员1、成员2以完整SHA `69adec66d8697adeb66686c8e7229bb4936a4ce6` 独立运行，工作区干净，完整命令退出0。
- 容器单测均为15 passed，冒烟及正常密钥扫描通过；工具清单逐字节一致。
- 三人均完成假Key检出、清理和复扫，原始证据及个人贡献已汇总。
- 结论限于**低配适配配置下全流程通过**。B检查A已在PR #14分支提交baec67c完成，按其README运行通过；HTTPS获取超时后经用户授权改用bundle导入，差异已记录。A检查B的反馈及B组低配适配验收确认仍待取得。

三人源码版本、证据目录和对照结论以 [LEADER_RECORD.md](LEADER_RECORD.md) 为准。组长使用提交前的同运行代码补丁输入，已保留摘要，不冒充三人完全同SHA。后续文档收尾不改变实测代码。

## 运行前准备

在Linux服务器上使用本人的账号与学号目录。宿主机需有Docker Engine、Compose、buildx、Git、Make、Python3，账号需可访问 `/var/run/docker.sock`。构建阶段需要访问固定digest镜像站、Debian源和Python包源；不需要真实LLM Key。

服务器SSH登录与GitHub仓库认证是两回事。访问私有仓库使用本人GitHub权限，不共享个人Token、GitHub私钥或仓库部署密钥。首次SSH连接按组长提供的指纹核对，登录凭据单独交付，不在本仓库提供。

首次克隆示例（把 `<学号>` 替换为本人学号；已有目录不要覆盖）：

```sh
mkdir -p ~/<学号>
cd ~/<学号>
git clone git@github.com:ginkgoferry/devops-e2-pair01-reproduction.git research-repo-e4
cd research-repo-e4
git config --local user.name '<学号>'
git config --local user.email '<学号>@localhost'
git remote -v
git rev-parse HEAD
git status --short
```

以上身份仅用于本运行克隆，不使用 `--global`。开发提交沿用本人GitHub身份。若服务器未配置GitHub认证，可先在本人已认证的电脑取得指定版本，通过Git bundle导入本人独立目录，保留完整SHA及历史、设置origin为本组仓库并记录导入方式；不能把自行初始化的快照提交号冒充原提交号。

## 本组2 GB服务器如何运行

教师经费配置为标称2核、2 GB，实际可见约1.7 GiB。默认内存自检门槛仍为3.5 GiB，本组使用显式低配参数：

```sh
cd e4/B-draft
make MIN_MEM_GIB=1.5 all
```

`all`依次执行doctor、build、test、smoke、scan，失败时停止。每次调用自动建立新的 `work/<UTC时间>-<随机后缀>/`，成功后打印证据目录。首次构建错开，不并行争抢服务器资源。

`MIN_MEM_GIB`是宿主机Make参数，不放进 `.env`。它只改变宿主机最低可见内存检查，不改变CPU、磁盘、Compose限制或构建、测试、冒烟和扫描判据。`env.json` 的 `resource_policy` 保存默认3.5、有效1.5 GiB以及 `adapted=true`，并保留适配警告。配置满足课程原资源门槛时可直接运行 `make all`；本组低配实例若省略参数，预期在doctor因内存不足停止。

如需精确重放已核验版本，可在个人干净克隆中、进入 `e4/B-draft` 前执行：

```sh
git fetch origin
git switch --detach 69adec66d8697adeb66686c8e7229bb4936a4ce6
```

这用于固定历史实验输入，不用于继续开发；需要开发时再回到个人分支。完整运行时记录实际SHA，不把之后的文档提交号填成旧实验实测版本。

## 如何判断成功、读取证据

| 文件或检查 | 应看到的结果 |
|---|---|
| 命令返回值 | `make MIN_MEM_GIB=1.5 all`退出0 |
| source.json | 完整SHA、工作区状态和变更输入摘要；未提交改动不能仅凭HEAD判断输入相同 |
| env.json | `problems=[]`，身份为本人学号，低配策略已记录；warnings不等于必需项失败 |
| build.log、image.json | 服务镜像构建成功，镜像名带本人学号，记录镜像ID和架构 |
| toolchain.lock | 系统工具、Docker CLI、Python及包版本清单 |
| test.log | 15 passed |
| smoke.json | Docker Server版本非空、构建退出非0且未超时、真实`make: not found`、`passed=true` |
| secret-scan.txt | 仓库、Git历史及本人服务镜像检查通过 |

`Dockerfile.broken`故意缺少make，冒烟中的构建退出1与 `passed=true` 可以同时出现。只打印 `make: not found` 后主动失败不能算通过。`log_tail`不一定包含关键错误，查看 `make_error_line`。

个人原始日志保存在服务器 `work/`，组长另有本地备份；E4不要求将它们提交Git。需要发回结果时提供学号、完整SHA、克隆绝对路径、完整证据目录、命令退出码及异常说明。不要只发截图。旧失败日志保留，不用新结果覆盖。

## 假Key检查与结果对照

在本人克隆临时创建假Key文件并暂存，运行扫描应检出并返回非0；随后取消暂存、删除假文件，再扫描应返回0。禁止提交假Key，不使用真实凭据做测试。检测和清理日志单独命名、记录退出码，优先使用不同于完整运行的新目录，不能覆盖原 `secret-scan.txt`。清理后核对 `git status --short`，不得留下测试文件或额外暂存改动。具体已完成记录见组长索引，不需要成员再重复当前实验。

由组长统一比较两位成员同SHA、同参数下的 `toolchain.lock`、单测与冒烟结论。镜像ID、时间和耗时可以不同，不要求镜像字节完全相同；当前记录来自同一服务器共享Docker缓存，不作为跨机器或无缓存复现证明。

## 常用命令与安全边界

所有下列命令均在 `e4/B-draft/` 执行：

| 命令 | 用途 |
|---|---|
| `make MIN_MEM_GIB=1.5 doctor` | 本组低配自检 |
| `make build` / `make test` / `make smoke` / `make scan` | 单独排查某阶段，不替代完整all |
| `make shell` | 进入容器，宿主机work挂到 `/app/work`，用于E5留日志 |
| `make lock` | 修改requirements-dev.in后重新生成带哈希锁文件，两者一起提交 |
| `make clean` | 只删除本人学号服务镜像，不删除他人镜像或共享缓存 |
| `python3 -m unittest discover -s scripts/tests -v` | 16项执行链路及自检/扫描回归，不替代真实容器验证 |

分项排查可显式指定 `RUN=work/<自定义新目录>`，仅在同一输入版本下复用同一轮目录；新一轮使用新目录。Makefile即使收到 `-j` 也会按阶段顺序运行，命令或日志写入失败不会被tee掩盖。

基础镜像和Docker CLI按digest固定，Python依赖按锁文件哈希安装；默认Debian镜像源为华为云，来源或依赖升级须记录修改并重新验证。默认以app用户运行，通过socket所属组访问宿主机Docker。

`.env`由首次构建生成，权限600，仅由Compose运行时注入；不进Git、镜像或日志。扫描覆盖整个研究仓库及历史，不只扫本子目录；扫描检出退出1，检查无法完成退出2，均不能算通过。容器可访问docker.sock相当于控制宿主机Docker，只构建课程指定项目，不开放Docker TCP API，不清理他人资源。

## 文档入口与后续事项

- [LEADER_RECORD.md](LEADER_RECORD.md)：三人最终结果、证据绝对路径、版本差异和统一对照，当前完成状态以末尾收尾汇总为准。
- [MEMBER1_VALIDATION.md](MEMBER1_VALIDATION.md)、[MEMBER2_VALIDATION.md](MEMBER2_VALIDATION.md)：成员早期工程交付和分项验证历史；后续同SHA完整复跑已经完成，最终结果见组长记录，不再视为待复跑。
- [HANDOFF.md](HANDOFF.md)、[分工](../../B_GROUP_ASSIGNMENT.md)：账号/目录规则和原分工计划；[贡献](../../CONTRIBUTIONS.md)、[AI使用](../../AI_USAGE.md)、[Backlog](../../BACKLOG.md)：个人工作和完成范围。

剩余外部事项为A组只按本README检查B组并反馈，以及B组低配适配验收确认。B检查A的一侧已完成，记录的是A分支完整SHA，不以其尚未合并为由推迟记录；若之后仅文档变更或原样合并，只补充对应关系，运行代码或配置变化则另行判断补验。E5应在该服务环境重新采集完整原始构建日志和退出码，E4的smoke摘要不能替代E5证据。
