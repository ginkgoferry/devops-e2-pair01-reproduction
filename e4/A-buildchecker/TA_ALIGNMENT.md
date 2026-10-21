# 助教材料核对与A组完成流程

依据：E4实验包、A组全流程命令手册及E4课件。原始材料与官方A模板文件摘要见TEMPLATE_PROVENANCE.json。

## 正式完成流程

1. 组长确认本组远程仓库已有A组模板；已有时保留现有文件。只有缺少模板时才做一次小组初始化提交，不要求每名组员重复开发或提交。
2. 每位成员登录分配给本组的ECS，在本人学号目录从本组远程仓库重新克隆。同一台服务器的Docker与缓存共享，个人工作目录、镜像名和Compose项目名按学号区分。
3. 在本人的克隆中设置本地Git身份，执行环境自检。邮箱可为“学号@localhost”；普通成员不需要Git平台账号、个人分支、提交、推送或PR。
4. 核对基础镜像完整digest及linux/amd64支持。服务器最低资源要求保持2核、3.5 GiB可见内存、40 GiB可用磁盘；不满足时记录并向助教确认，不将降低门槛的运行写成正式通过。
5. 在A组工程目录执行make all，使doctor、build、test、smoke、scan的成功证据位于同一轮work目录。首次生成的.env权限为600，A组E4无需API Key。
6. 验证假Key会被检出，随后取消暂存、删除并复扫。可以使用已提供的make secret-selftest在临时仓库完成同样的检出与清理验证，不把测试凭据提交到Git。
7. 另一名A组成员在自己的学号目录独立克隆、用同一源码SHA和同样参数执行完整流程。对照工具版本、测试结果、smoke字段；镜像ID、PID、跟踪行数及耗时允许有差异。
8. 每人记下学号目录、源码SHA、成功证据目录及对照结论。运行本身不会生成Git提交，Git身份或目录名称不能单独证明操作者身份。

## 在本仓库中的路径适配

官方模板是独立仓库根目录。本协作仓库同时保存E2/E3及B组材料，A模板放在e4/A-buildchecker，因此克隆后需要进入该目录再运行make。全体成员先约定统一的分支和完整SHA；当前远端A组模板分支为codex/e4-a-buildchecker。尚未推送的工作区补丁不能视为其他成员已可从远端取得。

```sh
git clone --branch codex/e4-a-buildchecker <本组仓库地址> buildchecker
cd buildchecker
git config --local user.name '<学号>'
git config --local user.email '<学号>@localhost'
git remote -v
git rev-parse HEAD
git status --short
cd e4/A-buildchecker
make doctor
make all
```

服务器登录密码只在SSH提示中输入，不写入命令、仓库、日志或AI使用记录。Docker已经可用时不重复安装，也不需要另注册阿里云账号。

## 模板与当前工程的区别

| 项目 | 官方初始模板 | 当前工程 |
|---|---|---|
| 服务单测 | 3项 | 13项，增加失败访问、超时、陈旧产物等回归；数量增加不改变通过标准 |
| 脚本回归 | 未单独列出 | 9项，属于工程补强 |
| smoke返回字段 | make_exit_code、app_output、config_h_opened、passed | 保留原有字段，并提供make_exit_code/app_exit_code兼容字段；成功头文件访问另有trace_match |
| 原始跟踪 | 仅保留摘要，临时跟踪删除 | 额外保存E4跟踪及构建/程序日志，但不等于完成E5证据 |
| 密钥扫描 | 工作区、Git历史、镜像历史与环境 | 额外覆盖暂存区和当前运行日志；已知文本模式检查不等于任意镜像内容安全证明 |
| 本机预演 | 教师用模拟学号演示 | 本机结果标记LOCAL_ONLY/PASS_LOCAL，不作为真人或ECS验收 |

E5必须按E5步骤重新执行，保存完整strace -ff原始文件、make -p输出和分析结果。不能将E4的smoke.json或当前仅openat的trace.log直接作为已完成的E5交付。

## 当前结论与待办

现有镜像摘要、依赖锁定、Compose限制和五步入口与官方模板方向一致；本机Docker的两轮完整流程与对照已通过。韩瑞241250087已在华为云服务器完成首轮适配配置全流程，实际记录见SERVER_VALIDATION_20261021.md；韩瑞转达助教已允许2 GiB配置。241250102本人授权AI辅助的个人新克隆复跑也已完成，8项技术对照通过，参与方式及身份确认边界见MEMBER_241250102_VALIDATION.md。无需为个人运行增加PR或强制提交环节。
