# DRAFT 服务（E4 骨架）

本仓库在 E4 中建立可重复环境，E5 起在 `services/draft/` 中实现论文方法。

## 第一次使用

```sh
mkdir -p ~/<学号> && cd ~/<学号>
git clone <本组仓库地址> && cd <仓库>
git config --local user.name "<学号>"  # 各用独立账号，在自己的克隆里设置学号
git config --local user.email "<学号>@localhost"  # 运行克隆的本地身份；开发提交沿用本人GitHub邮箱
cd e4/B-draft
make all
```

本组服务器受经费限制为标称 2 核、2 GB 内存，实际可见约 1.7 GiB。默认 `make all` 仍要求最低 3.5 GiB；在本组低配实例显式运行：

```sh
make MIN_MEM_GIB=1.5 all
```

这只调整宿主机内存自检门槛，不改变 Compose 限制、构建、测试、冒烟或扫描判据。`env.json` 的 `resource_policy` 记录默认值、实际门槛及适配标记。结论必须写为“低配适配配置下全流程通过”，不代表原课程资源配置通过；该适配能否作为课程验收结果仍待教师或助教确认。不要把参数放进 `.env`，它是宿主机 Make 参数。

`git remote -v` 应指向真正的本组远程仓库。课堂试跑所用的 `/root/E4实验包/B-draft` 只是本地模板；从它克隆不会自动同步到课程平台。共享服务器上的学号目录与 Git 身份只隔离个人工作和标记未来的提交，运行 `make all` 本身不会产生 Git 提交。

## 命令

| 命令 | 作用 | 证据（work/<时间>/） |
| --- | --- | --- |
| `make doctor` | 服务器与 Git 身份自检 | env.json |
| `make build` | 构建服务镜像 | build.log、image.json、toolchain.lock |
| `make test` | 容器内运行单元测试 | test.log |
| `make smoke` | 用 E3 样例做冒烟测试 | smoke.json |
| `make scan` | 密钥检查（工作区、Git 历史、镜像） | secret-scan.txt |
| `make all` | 以上五步 | 同一个证据目录 |
| `make shell` | 进入服务容器；仓库的 `work/` 挂到容器的 `/app/work`，在那里保存的文件退出后仍保留 | — |
| `make lock` | 修改 requirements-dev.in 后重新生成锁文件 | requirements-dev.lock |

预期：`make test` 的 15 个测试全部通过；`make smoke` 输出 `"passed": true`，`Dockerfile.broken` 故意构建失败，`build_exit_code` 非零，`make_error_line` 保留shell报告的`make: not found`关键行；仅打印同名字符串后主动失败不能通过。`make scan` 显示"未发现问题"。`log_tail` 只保留末尾几行，不保证包含这条关键行。E5 仍须重新保存完整原始构建日志和退出码。

## 约定

- Python 基础镜像、Docker 客户端镜像和冒烟样例均通过镜像站按 digest 固定；更换时须核验 digest 与架构，并在提交说明中写明来源。服务镜像从 `docker:cli` 复制客户端，不在容器里另装 Docker 引擎；`docker_server` 记录的是宿主机引擎版本。
- 新增 Python 依赖：写进 `requirements-dev.in`，执行 `make lock`，两个文件一起提交。
- 密钥只放在 `.env`（权限 600），不提交、不进镜像、不打印到日志。
- E4 每名组员各自在学号目录运行一次 `make all`，记录成功的 `work/<时间>/` 和所测源码 SHA，再与另一名组员对照。`work/` 默认不提交；E4 不要求个人创建分支、提交或合并。后续课程若要求提交原始证据，另按当时要求处理。
- 服务容器通过挂载的 `/var/run/docker.sock` 使用宿主机 Docker。这等同于宿主机 root 权限；容器的资源限制管不到它发起的构建。只构建课程指定的项目。

## 本组准备状态与分工

本目录从课程B模板整合，作为三人共同起点；已有功能先核对和验证，发现问题再修改。分工及截止时间见仓库根目录 [B_GROUP_ASSIGNMENT.md](../../B_GROUP_ASSIGNMENT.md) 的E4章节，操作交接见 [HANDOFF.md](HANDOFF.md)。

成员 1 的构建、镜像核验、Docker socket 权限和服务器复跑记录见 [MEMBER1_VALIDATION.md](MEMBER1_VALIDATION.md)。

服务器为华为云Ubuntu 22.04 x86_64，三人各用独立账号和学号目录。原有仓库部署密钥已按组长要求撤销。成员使用本人已有GitHub仓库权限；在服务器执行Git远程操作前，需在自己的服务器账号中完成本人GitHub SSH认证。现有克隆仍可用于本地检查，工程开发及PR也可在本人电脑进行。

此前默认配置分项复跑中，`doctor` 因内存不足退出1，其余四项通过。现增加显式低配配置，运行记录见下方组长记录；历史分项记录不改写为全流程通过。


密钥扫描从整个研究仓库根目录扫描已跟踪文件及Git历史，并检查本目录.env权限和服务镜像；不要把服务器私钥或真实.env放入Git。

## 组长执行链路与证据

- `make all` 固定按 doctor → build → test → smoke → scan 执行，即使误加 `-j` 也不并行。命令、镜像信息导出或日志写入失败都会停止；doctor默认内存阈值保持3.5 GiB，低配运行必须显式传入 `MIN_MEM_GIB=1.5`。
- 每次默认创建带UTC时间与随机后缀的新 `work/` 目录。除课程要求的七份文件外，`source.json` 保存完整源码SHA、工作区状态和未提交输入的摘要；有改动时不能只凭HEAD SHA声称输入相同。
- 默认一次调用使用同一目录；分项开发可以显式指定 `RUN=work/<自定义目录>`，只在同一输入版本下复用。分项结果不能替代完整 `make all`。
- 进入交互容器使用 `make shell`，在 `/app/work` 写出的文件保留到宿主机 `work/`。`make clean`只删除本人学号的服务镜像，不删除共享样例镜像或他人缓存。
- `.env`首次生成权限为600；已有文件权限过宽时扫描应失败。不要在Dockerfile中写入Key；运行时由Compose注入。扫描发现问题退出1，Git或镜像无法读取、检查超时等未完成情况退出2，两者都不能算扫描通过。

执行组长脚本回归（不需要Docker或网络）：

```sh
python3 -m unittest discover -s scripts/tests -v
```

回归涵盖并行参数下的顺序、各阶段失败停止、日志管道失败、证据目录不覆盖、源码摘要、跨目录及历史密钥检出、检查失败不误报通过和课程内存阈值。它不替代真实服务器与容器验证。

假Key验证按课程手册进行：只在自己的克隆中暂存假文件，扫描应返回失败；随后取消暂存并删除假文件，复扫应通过。不要提交假Key。测试用日志和完整运行证据分开保存。

组长实测版本、结果、原始日志目录和AI使用记录见 [LEADER_RECORD.md](LEADER_RECORD.md)。成员工程改动已整合；低配复跑、组员对照及外组检查分别记录，不将组长单次运行当作全组验收完成。

两位成员的复跑结果及组长统一对照已汇总在上述记录的“组员复跑与最终收尾”，无需新增文档；统一实测提交为 `69adec66d8697adeb66686c8e7229bb4936a4ce6`。截至10月20日，两人同版本、同参数全流程通过，三人假Key检查完成；工具版本相同、单测及冒烟结论一致。B组内部收尾完成；外组README检查及低配验收确认仍待反馈，不混同为工程失败或课程已批准。

成员2于2026年10月17日完成的单测、标准冒烟、误判回归、异常及超时、
密钥扫描和假Key清理证据，见 [MEMBER2_VALIDATION.md](MEMBER2_VALIDATION.md)。该记录属于分项验证；
最终B-11仍须在三人改动合入后的同一SHA上重新运行。
