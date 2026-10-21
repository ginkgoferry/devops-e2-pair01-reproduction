# A组 E4 作业材料索引

| 课件要求 | 材料与核验方式 |
|---|---|
| 服务镜像、Compose、一键命令 | e4/A-buildchecker/services/buildchecker/Dockerfile、compose.yaml、Makefile |
| 固定基础镜像 | Dockerfile中的完整sha256摘要，build.log的resolve记录 |
| Python依赖与系统工具版本 | requirements-dev.in、requirements-dev.lock；按哈希安装；toolchain.lock记录实际版本 |
| CLI与单元测试 | services/buildchecker/buildchecker/、tests/；容器13项服务测试，宿主机9项脚本回归 |
| E3样例与strace冒烟 | fixtures/md-rd/；smoke.json、trace.log及原始构建/程序日志 |
| 普通用户、禁网与资源限制 | compose.yaml；runtime-policy.json核对实际UID、网络、cgroup和能力约束 |
| 密钥管理与检查 | .env.example、.gitignore、.dockerignore；secret-scan.txt与secret-selftest.json |
| 证据版本与完整性 | source.json、summary.json、sha256.json；每次新建work目录 |
| 组员重跑对照 | RERUN_RECORD.md、MEMBER_241250102_VALIDATION.md；241250102授权AI辅助新克隆完整复跑，8项技术对照通过 |
| README互查 | CROSS_CHECK.md；等待B组执行反馈 |

## 当前完成范围

工程代码与本机容器验证位于分支 `codex/e4-a-buildchecker`。早期本机验证基于 `20094d6` 的工作区补丁；后续华为云验证已使用提交的干净版本 `9c911a17953dbfc3b772139ec6816282f9e7dce2`。各轮具体输入分别保存在source.json中。最新说明见 [A组验证记录](e4/A-buildchecker/VALIDATION_20261021.md)。

本机验证命令：

```sh
cd e4/A-buildchecker
make DOCTOR_FLAGS=--local-validation STUDENT_ID=local-e4 all
```

韩瑞241250087已在华为云服务器完成首轮：按助教已允许的2 GiB配置执行 `make MIN_MEM_GIB=1.5 all`，退出0。容器13项服务测试、宿主机9项脚本测试、冒烟和扫描通过；详细版本与证据见 [服务器验证记录](e4/A-buildchecker/SERVER_VALIDATION_20261021.md)。241250102随后本人授权AI在个人新克隆取得相同SHA与参数完成全流程，退出0，8项技术对照通过；见[个人复跑报告](e4/A-buildchecker/MEMBER_241250102_VALIDATION.md)及[两轮记录](e4/A-buildchecker/RERUN_RECORD.md)。B组README互查仍保持原待反馈状态。

## 证据交付

原始证据保存在每轮work目录，日志和摘要随验证压缩包提供，不将.env、密钥或镜像层加入Git。服务当前无需LLM API或GitHub Token。扫描器检查已知文本模式、Git历史及镜像构建历史和环境变量，不代表对任意镜像文件或二进制内容完成安全证明。

本次复跑及首轮对照包为`e4/A-buildchecker/work/cloud-241250102/e4-rerun-evidence-20261021T054202Z.tar.gz`，SHA256为`4dd14c2494c0ebf22759404dbaf48d434726f4c2c8b83f06f9a2c5d428ff99f7`；45项导出文件及两轮原始清单均已核验。该包保持Git忽略，另行交付。

本实验只交付工程骨架与固定样例的构建/跟踪验证，完整BuildChecker算法在后续实验开展。

## 助教材料复核

正式完成流程见 [TA_ALIGNMENT.md](e4/A-buildchecker/TA_ALIGNMENT.md)。每名成员在本人学号目录运行并记录证据即可，不要求个人提交或PR；本地邮箱可用“学号@localhost”。本仓库A模板位于子目录，运行前进入e4/A-buildchecker。官方3项服务测试已扩展为13项，判定仍为全部通过与冒烟符合预期。

本轮服务器代码SHA：`9c911a17953dbfc3b772139ec6816282f9e7dce2`。原始证据随提交压缩包提供，work目录不加入Git。
