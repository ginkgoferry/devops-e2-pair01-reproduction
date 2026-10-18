# E4组长执行链路与扫描记录

负责人：B组组长，学号241051006。日期：2026年10月16日。范围：B-09、B-10及个人检查；成员1、成员2的分支未合并。

## 实现与验证版本

- 分支：`feature/e4-b-runner`。
- 实际验证的代码提交：`9fcec527af09ef842c88cca82aca118c879f2900`；后续记录提交只补充文档，不把新文档SHA冒充实测SHA。
- Makefile固定五步顺序，管道失败不被tee掩盖，工具版本导出关闭交互输入；新证据目录避免覆盖，并补充source.json，记录源码SHA、工作区状态和变更输入摘要。预先建好的目录也会生成源码记录。
- 自检保留课程内存阈值，检查B组需要的buildx、Docker socket与本地学号身份。
- 扫描覆盖整个仓库已跟踪文件、Git历史和镜像；检查本目录.env权限，Git或镜像检查未完成时返回失败，不回显外部命令的原始错误内容。
- make clean只删除本人学号服务镜像；README补充分项运行、证据和检查方法。

## 实际验证结果

| 检查 | 结果与证据 |
|---|---|
| 本地及服务器执行链路回归 | 各13项通过；服务器runner-tests.log，含各阶段失败停止、并行参数、tee失败、源码记录、跨目录/历史扫描等 |
| 真实make -j8 all | 因1.7 GiB内存低于3.5 GiB退出2，停在doctor，未创建build.log；all.log、all/env.json、all/source.json |
| 服务镜像分项构建 | 成功，使用下述临时Debian源覆盖配置；build.log、parts/build.log、parts/image.json、parts/toolchain.lock |
| 基线容器单测 | 4 passed；parts/test.log。未引入成员2分支的11项测试 |
| 标准冒烟 | passed=true，build_exit_code=1，关键行为make: not found；parts/smoke.json |
| 仓库、历史与镜像扫描 | 正常通过；parts/secret-scan.txt |
| .env权限过宽 | make scan退出2，报告权限问题；env-permissions-rejected.log |
| 暂存假Key | make scan退出2，检出且日志未输出完整假Key；fake-key-rejected.log |
| 假Key清理后 | 已取消暂存并删除假文件，复扫通过；after-cleanup-scan.log |
| .env与镜像隔离 | .env未被Git跟踪、被忽略，镜像中无/app/.env；image-env-isolation.log |
| Compose运行时注入 | 使用非敏感LLM_MODEL标记验证env_file，完成后恢复原.env及600权限；runtime-env-injection.log |
| E5日志挂载 | 用与make shell相同的用户和work挂载参数，无交互执行后宿主机文件仍保留；shell-mount.log、shell-marker.txt |

## 原始证据与复跑

服务器工作克隆：`/home/s241051006/241051006/e4-runner-validation-9b49403/`。目录名沿用首次验证名称，实际版本以上述SHA及source.json为准。

证据目录（相对工作克隆）：`e4/B-draft/work/leader-verification-9fcec52/`。其中commands.json记录实际命令、退出码及耗时；parts/source.json记录验证开始时工作区干净和完整SHA。

组长电脑备份：`Reproduction/server-access/preparation-evidence/leader-runner-9fcec52/leader-verification-9fcec52/`。work日志不提交Git。

脚本回归可从仓库根目录执行：

```sh
python3 -m unittest discover -s e4/B-draft/scripts/tests -v
```

真实分项运行的命令在commands.json中。build-override.json及Dockerfile.diagnostic明确记录临时构建差异：仅把Debian apt源改为华为云镜像，保持原基础镜像digest及签名校验；原始Dockerfile、锁文件和成员负责文件未改。Compose覆盖配置只用于本次验证，不视为已完成成员1的正式环境交付。

服务器未配置个人GitHub认证，验证版本通过Git bundle导入独立克隆，origin仍指向本组真实仓库；未恢复已撤销的部署密钥，也未修改成员现有克隆。

## AI使用与尚未完成项

按组长授权，AI完成上述代码、回归测试和服务器验证，如实记录实际命令与限制；不代填其他成员贡献。

当前只完成组长能够独立推进的工作。内存阈值不降低，未宣称make all通过；三人分支整合、正式统一SHA重跑、组员对照及外组README检查仍待后续完成。正式构建应固定最终环境配置，重新记录工具版本和证据。

## 10月18日：整合及低配适配复跑

上文为10月16日历史结果。现成员工程改动已合入main，基线为 `2e11beb5d52eb27379ca11bec14067acd1defc82`。教师经费配置为2核、2 GB，服务器实际可见1.7 GiB，无法扩容；增加显式 `MIN_MEM_GIB` 参数，默认仍为3.5 GiB，本次传1.5 GiB。CPU、磁盘、Compose限制、构建及测试和扫描标准均未放宽。

本次验证输入是上述基线加未提交适配补丁，不是干净的该SHA；`source.json` 保存变更文件摘要。之后只追加结果文档，未改变本次实测代码。Makefile、doctor.py及回归测试的SHA-256分别为 `557e1d119d98038e7b76f9770d99e83f5b2e15099f9ee2f17dcd612b607d6653`、`beacf277ceab8b59cb837730bcd34fe1982401eb3c49861334e0c7da5d998cc6`、`d83faab3e229970fa835703cf793bb2aa54e013dc8e0c7a8eaa632a9466019e6`。

- 实际命令：`make MIN_MEM_GIB=1.5 RUN=work/leader-adapted-20261018T073241Z all`，退出码0。
- doctor：`problems=[]`，`resource_policy`记录默认3.5、有效1.5 GiB及`adapted=true`，保留资源适配警告。
- build：成功；镜像 `e4-draft:241051006`，ID `sha256:1c32718b36b31cffcb00878c5e71f4de951c61bc558fb22c7554adc0d9bbeee7`。构建使用现有缓存，不作为全新无缓存构建的证明。
- test：容器内15项通过；smoke：Docker Server 29.1.3，构建退出1、真实`make: not found`、`passed=true`。
- scan：研究仓库1148个已跟踪文件、Git历史及服务镜像检查通过。未额外注入假Key，不将旧版假Key记录冒充本轮结果。
- 本地及服务器脚本回归均16项通过，包含默认内存拒绝、低配显式允许、非法参数拒绝和Make参数传递。

服务器独立克隆：`/home/s241051006/241051006/e4-leader-adapted-20261018T073241Z/`，由本组Git bundle导入并应用补丁，origin保持本组GitHub地址。完整证据位于该克隆 `e4/B-draft/work/leader-adapted-20261018T073241Z/`；本地备份为 `Reproduction/server-access/preparation-evidence/leader-adapted-20261018T073241Z/`。`commands.json`记录回归及完整命令的退出码；七份常规证据和source.json均存在。

此前未适配的分项结果另存 `leader-final-20261018T072513Z/`，doctor因内存失败，其余阶段通过，不覆盖或重标历史结论。

结论：低配适配配置下，组长完整流程通过；不等同于原课程资源配置验收。是否接受此适配仍待教师或助教确认；组员同版本同参数对照、最终版假Key检查和外组README重跑尚未完成。
