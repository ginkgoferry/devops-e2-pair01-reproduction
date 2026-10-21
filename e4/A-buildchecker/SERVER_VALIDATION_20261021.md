# A组 E4 华为云首轮运行记录

## 执行与版本

| 项目 | 实际记录 |
|---|---|
| 执行身份 | 韩瑞，241250087；AI辅助部署、命令执行和证据整理 |
| 日期与平台 | 2026-10-21；华为云Ubuntu 22.04.5 LTS，x86_64 |
| 资源 | 2 vCPU，2 GiB标称内存，实际可见1.7 GiB；运行时可用磁盘约70 GiB |
| 测试代码SHA | `9c911a17953dbfc3b772139ec6816282f9e7dce2` |
| 工作区 | 干净，source.json的worktree_status为空 |
| 命令 | `make MIN_MEM_GIB=1.5 all` |
| 总退出码 | 0 |
| 成功证据目录 | `/root/241250087/buildchecker/e4/A-buildchecker/work/20261021T033111Z-402220ea` |
| 技术结论 | PASS_ADAPTED；默认资源门槛未通过，适配配置完整流程通过 |

韩瑞已在任务会话中转达助教确认允许2 GiB配置。env.json继续记录默认3.5 GiB、有效1.5 GiB及实际1.7 GiB；默认失败记录保留。程序summary.json不推定审批状态，所保留的PENDING_APPROVAL由同轮会话目录中的resource-confirmation.json补充说明；该确认不代表默认门槛通过。

## 检查结果

| 检查 | 结果与证据 |
|---|---|
| Docker/Compose/buildx | Docker 29.1.3、Compose 2.40.3、buildx 0.30.1；env.json |
| 固定基础镜像 | `docker.m.daocloud.io/library/python@sha256:f82c96458eedc847b233e582eb31336f4954b39cae020b6dcf5b3ed0e5cbcd74`；build.log |
| 本组服务镜像 | `e4-buildchecker:241250087` |
| 镜像ID | `sha256:07eb5132b8539f4f61ffb13ed78faa48d8708d8911e4660cd5862413d437243f` |
| 依赖固定 | 5个Python包按哈希安装；gcc、make、strace、git等实际版本见toolchain.lock |
| 服务测试 | 13 passed；test.log |
| 脚本回归 | Ran 9 tests，OK；runner-test.log |
| 冒烟 | make和app退出0，输出1，成功打开config.h；smoke.json、trace.log和原始输出日志 |
| 密钥扫描 | 源码、暂存区、日志、Git历史、镜像历史及环境未检出问题；secret-scan.txt |
| 假Key负例 | 未跟踪和暂存样例均检出退出1，清理复扫退出0，完整值不回显；secret-selftest.json |
| 实际运行限制 | UID10001、仅lo接口、CPU配额2核、内存1 GiB、进程256、no-new-privileges生效、无docker.sock挂载；runtime-policy.json |

## 部署与失败记录

私有协作仓库通过Git bundle传至服务器，保留完整提交历史并将origin设置为真实本组GitHub地址。未将GitHub Token或电脑私钥传入服务器。源码SHA已推送到本组远端分支，可按相同SHA复核；bundle转运方式在会话结果中明确记录。

- 初始化按助教bootstrap_ubuntu.sh安装缺少的工具，日志保存在学号目录e4-setup/bootstrap.log。
- 云镜像的Bash启动文件在严格模式下读取未定义PS1，Make显式禁止加载非交互启动文件后修复；未改服务器全局配置。
- 首个镜像入口返回502，保留该轮失败日志；改用同一镜像服务的Docker专用入口，摘要仍为原定f82c9645…cbcd74。
- 默认doctor因1.7 GiB低于3.5 GiB退出非零；随后按已确认的低配条件运行，不覆盖失败轮。

原始证据回收在本仓库忽略的 `work/cloud-241250087/`，其cloud-manifest.json的39个文件哈希已核验。原始work及初始化日志随压缩包交付，不加入Git；.env、私钥及镜像层均不打包。

## 后续成员复跑

首轮结束后，241250102本人提供学号并授权AI在个人新目录取得相同SHA、设置本人本地身份，以同样资源参数运行。完整流程退出0，13项服务/9项脚本测试通过，8项技术对照通过；详见MEMBER_241250102_VALIDATION.md及已填写的RERUN_RECORD.md。本次追加仅记录实际后续结果，不修改首轮原始证据。E5仍需按E5要求重新生成完整strace -ff和make -p证据。
