# B组E4账号规则、交接与原分工记录

执行周期：2026年10月15日至20日。任务编号、负责人及截止时间以根目录 `B_GROUP_ASSIGNMENT.md` 的E4章节为准。

10月20日收尾状态：B组工程改动已整合，成员1、成员2以69adec6完整SHA及 `MIN_MEM_GIB=1.5` 完成独立复跑；组长已核验日志、完成三人结果对照与假Key检查。组内无需再重复开发或复跑，完整索引见LEADER_RECORD.md。相邻组README实测及低配验收确认尚待反馈，以下原分工、历史阶段说明保留供追溯。

## 服务器与权限

| 身份 | SSH账号 | 学号目录 | 计划开发分支 |
|---|---|---|---|
| 组长 | s241051006 | /home/s241051006/241051006/ | feature/e4-b-runner |
| 成员1 | s241250099 | /home/s241250099/241250099/ | feature/e4-b-environment |
| 成员2 | s241250096 | /home/s241250096/241250096/ | feature/e4-b-tests |

每人单独收到自己的服务器地址、私钥和登录指引。服务器账号有Docker权限，无额外sudo；Docker组仍具有近似root的控制能力，不清理他人资源。root密钥由组长保留。

服务器仓库origin使用 `git@github.com:ginkgoferry/devops-e2-pair01-reproduction.git`。组员沿用自己的GitHub仓库权限，不再配置仓库部署密钥。现有克隆保留；后续拉取或推送前，每人须在自己的服务器账号下配置本人GitHub SSH认证（将公钥加入自己的GitHub账号），也可在本人电脑完成开发及PR。服务器登录私钥与GitHub认证是不同用途，登录成功不代表GitHub已认证。不要使用组长的个人Token或共享GitHub私钥。

## 后续复跑入口

登录后，进入自己的学号目录下的 `research-repo`：

```sh
cd ~/<学号>/research-repo
git remote -v
git pull --ff-only
git rev-parse HEAD
git config --local user.name '<学号>'
git config --local user.email '<学号>@localhost'
cd e4/B-draft
make MIN_MEM_GIB=1.5 all
```

该服务器受教师经费配置限制，标称2 GB、实际可见约1.7 GiB。默认doctor最低3.5 GiB保持不变；2026年10月18日起允许显式执行 `make MIN_MEM_GIB=1.5 all` 做本组低配适配验证，env.json保留默认与有效门槛。适配结果不等同于原资源配置通过，课程验收是否接受仍待教师或助教确认。组员对照需使用相同源码及相同参数。

## 原分工：成员1构建与运行环境（已交付）

从准备PR合并后的main建立 `feature/e4-b-environment`，负责B-03～B-05：Dockerfile、Compose、依赖锁文件、.dockerignore。核对固定digest和架构、按哈希安装、非root用户、资源限制、socket组权限；验证默认app用户访问Docker，保存构建和工具版本记录。服务器上的Git身份须是本人学号。镜像、Compose可用后立即共享提交SHA及命令，供成员2和组长接续，不等全部交付。10月17日22:00前提交可验收PR。

## 原分工：成员2服务与测试（已交付）

从同一main建立 `feature/e4-b-tests`，负责B-06～B-08：服务Python代码、tests、fixtures。先核对CLI与模板4项单测；环境可用后运行容器测试和冒烟，确认docker_server有版本、构建非零退出且关键行含make: not found、passed为true。核对缺少Docker、超时或其他失败不会误判通过，保存test.log及smoke.json。10月18日22:00前提交可验收PR。

## 原分工：组长整合与验收安排（内部已完成）

组长负责Makefile、自检和密钥扫描脚本、.env.example、.gitignore、README整合，10月19日完成整合验证。三人独立工程PR合入main后，记录统一SHA和低配参数，10月20日按分工完成重跑、假Key检查及组员对照。默认配置内存不足的历史失败继续保留；低配成功只记作适配配置下全流程通过。

.env权限600，E4骨架不需要真实LLM Key；work/不提交。每次完整运行应包含env.json、build.log、image.json、toolchain.lock、test.log、smoke.json、secret-scan.txt。假Key检查目录与完整运行目录分开，测试后删除并取消暂存假文件。

E4只核对、整合并验证课程骨架，发现问题再修改；不在本轮实现完整自动DRAFT或MDFixer，也不另加自动对照系统。相邻组按README重跑及反馈单独记录，未完成不标记通过；E5重新采集完整构建日志。
