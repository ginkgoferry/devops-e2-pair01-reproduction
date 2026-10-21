# E4组长执行链路与扫描记录

负责人：B组组长，学号241051006。最新汇总：2026年10月21日。下方10月16日、18日内容为历史记录，当前组内结果及B检查A互查结果以末尾汇总为准。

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

## 10月16日历史：AI使用与当时未完成项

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

10月18日当时结论：低配适配配置下，组长完整流程通过；不等同于原课程资源配置验收。当时组员对照、最终版假Key和外组检查尚未完成；后续已完成的项目及仍待外部反馈的事项见下方10月20日收尾汇总。

## 组员复跑与最终收尾（10月20日已核验）

两位成员统一复跑版本：`69adec66d8697adeb66686c8e7229bb4936a4ce6`；命令：`make MIN_MEM_GIB=1.5 all`。两人分别在本人服务器账号和独立克隆内完成，组长已读取原始文件核验。不提交work/或假Key，个人运行无需另开PR。

### 成员运行记录

| 项目 | 成员1 | 成员2 |
|---|---|---|
| 服务器克隆绝对路径 | /home/s241250099/241250099/research-repo-e4-69adec6 | /home/s241250096/241250096/research-repo-e4-69adec6 |
| 完整实测SHA、工作区是否干净 | 上述69adec6完整SHA；运行前后干净 | 上述69adec6完整SHA；运行前后干净 |
| 完整运行证据目录（相对各自克隆） | e4/B-draft/work/20261018T125933Z-81c0ec57/ | e4/B-draft/work/20261020T011021Z-454ddbfe/ |
| make all退出码 | 本人记录0，分项原始结果核验通过 | 本人记录0，分项原始结果核验通过 |
| doctor problems及有效内存阈值 | []；1.5 GiB；adapted=true | []；1.5 GiB；adapted=true |
| 镜像ID；toolchain.lock位置 | sha256:d99ca8389e06b61901cb38195ed65345af1277fe8e6fc5871d9100cde8a087ad；上述证据目录 | sha256:298857519e589b7474f8ec736ae4677ea61057e76b8ece97684f658a1d702f86；上述证据目录 |
| 单测结果 | 15 passed | 15 passed |
| 冒烟Docker Server、构建退出码、关键错误及passed | 29.1.3；1；make: not found；true | 29.1.3；1；make: not found；true |
| 密钥扫描结果 | 仓库1148个文件、历史及本人镜像通过 | 仓库1148个文件、历史及本人镜像通过 |
| 假Key检出、清理复扫 | 检出1、复扫0；上述证据目录fake-key-detected.log、fake-key-cleanup-rescan.log | 检出1、复扫0；/home/s241250096/241250096/e4-member2-final-20261020/fake-key-check/ |

两位成员假Key均未提交，已取消暂存并删除；清理后工作区干净。成员1假Key日志单独命名但位于完整运行目录；未改写原secret-scan.txt。成员2假Key日志为独立目录，并保存退出码文件。三人的原始证据均已备份到组长电脑 `Reproduction/server-access/preparation-evidence/`，不进入Git。

### 重跑对照与收尾

| 项目 | 结果 |
|---|---|
| 成员1与成员2：同SHA、同参数，工具版本、单测及冒烟结论对照；差异解释 | 通过；toolchain.lock逐字节相同，SHA-256为42f79c804c8c8d6a676d82f31f37aef804fce367381ee014461c7d772fa5f15c；均15 passed、冒烟passed=true。镜像名、镜像ID、时间及耗时不同，不要求相同；未验证完全相同的镜像字节或无缓存构建 |
| 组长与成员1：工具版本、单测及冒烟对照 | 相同；组长为69adec6提交前同代码补丁输入，按源码摘要核对，不冒充同SHA |
| 组长最终代码假Key检出与清理复扫 | 已完成，检出1、清理复扫0；原有适配补丁状态保持不变，未留下假文件或额外暂存改动 |
| 相邻组仅按README重跑：组别、版本、目录、结果或反馈 | 待完成 |
| 教师或助教对2 GB低配适配的反馈 | 待确认，不默认视为批准 |
| 汇总贡献、AI使用与完成状态，核对最终提交包 | 文档已汇总；提交包由收尾提交导出，版本以包内SUBMISSION_VERSION.txt为准 |

### 组长10月20日补验及当前结论

沿用已有克隆 `/home/s241051006/241051006/e4-leader-adapted-20261018T073241Z/`，输入仍为2e11beb加与69adec6相同的运行代码补丁；为避免额外传输完整私有仓库历史，没有新建干净69adec6克隆。新证据为该克隆 `e4/B-draft/work/leader-closeout-20261020T012140Z/`，含完整运行日志、commands.json及fake-key-check/。

`make MIN_MEM_GIB=1.5 all`退出0，15项单测、标准冒烟与正常扫描通过；扫描实际暂存假文件返回1，取消暂存并删除后复扫返回0，工作区恢复原有补丁状态。没有提交假Key。工具版本与两位成员完全相同，三人均在同一服务器共享Docker缓存，不宣称跨机器或无缓存复现。

**B组内部工程、成员复跑、结果对照、假Key检查及贡献汇总已收尾。**剩余为相邻组README重跑反馈和教师/助教对低配适配的确认；当前均未获得，不标记完成。E4范围仅为环境骨架，非完整自动DRAFT/MDFixer实现；无需成员继续开发或重复当前运行。课件原件和成员历史记录不改写。

## 10月21日：B组仅README检查A组（已完成低配运行）

A组PR #14仍为OPEN、未合并，交付分支 `codex/e4-a-buildchecker`，本次读取的完整SHA为 `baec67ca8657ee10803f9e68d4985d594044c253`。只使用该版本 `e4/A-buildchecker/README.md` 的复跑说明，未改A组代码、未合并PR，也未替A组完成内部复跑。

已在B组组长账号尝试README中的HTTPS克隆命令，目标新目录为 `/home/s241051006/241051006/a-e4-readme-check-20261021`。克隆持续未返回；另一次非交互 `git ls-remote` 使用20秒外部timeout和低速限时，退出124且未取得远端引用。随后仅停止本次已定位的无响应克隆进程，未删除目录或影响其他成员任务。

上述仅为首次获取源码时的准备故障，未能区分网络与认证原因，不归因于A组实验代码错误。随后用户明确允许把该指定A组版本及Git历史以bundle上传本组服务器，已按此继续；不宣称HTTPS直接克隆步骤通过。

### 实际输入与命令

- B组执行账号：s241051006；本地Git身份241051006，邮箱241051006@localhost。
- 新独立克隆：`/home/s241051006/241051006/a-e4-readme-bundle-baec67c-20261021/`；origin设回本组GitHub HTTPS地址。
- Git bundle完整保留提交 `baec67ca8657ee10803f9e68d4985d594044c253` 与历史，固定该提交运行，source.json记录工作区干净、changed_inputs为空；运行后工作区仍干净。
- 只依据该提交 `e4/A-buildchecker/README.md` 执行，在该子目录运行 `make MIN_MEM_GIB=1.5 all`，实际总退出码0。没有读取其他源码来补足运行步骤、没有修改A组代码或额外放宽参数。

### README判据核验结果

| 项目 | 实际结果 |
|---|---|
| doctor | problems=[]；实际1.7 GiB、显式门槛1.5 GiB、adapted=true |
| 镜像构建 | 成功；e4-buildchecker:241051006；sha256:1b7c952e7efd078c6eb326f12b84e498577f3d4229bd4ea0326833ea2cfc10c5；默认用户app |
| 服务单测 / 宿主机脚本测试 | 13 passed / Ran 9 tests，OK |
| strace冒烟 | passed=true；make_exit=0、app_exit=0、app_output=1；config_h_opened=true；trace中成功openat config.h，返回4 |
| 正常扫描 | 仓库1186个文件、Git历史、运行证据及本人镜像检查通过 |
| 假Key自动自检 | passed=true；未跟踪和已暂存假Key均检出退出1，清理复扫0，脱敏和临时工作区清理通过 |
| 运行约束 | passed=true；uid=10001，禁网仅lo，内存1073741824、pids=256、CPU=2，no-new-privileges=true，ptrace在能力边界集合中 |
| summary / 哈希 | PASS_ADAPTED；17份证据SHA-256全部验证通过 |

原始证据绝对路径：`/home/s241051006/241051006/a-e4-readme-bundle-baec67c-20261021/e4/A-buildchecker/work/20261021T040814Z-fc528d2c/`。本地备份：`Reproduction/server-access/preparation-evidence/20261021T040814Z-fc528d2c/`，不提交Git。

结论：在用户批准的bundle源码导入准备后，B组按A组README原样完成低配配置完整复跑，未发现构建、测试或冒烟问题。首次HTTPS获取失败需在交叉反馈中说明，不将替代导入写成原克隆步骤无障碍。summary保留PENDING_APPROVAL及A组内部成员复跑PENDING，未将本次外组检查冒充A组内部第二名成员运行。此结果只完成B检查A方向；A检查B方向、A内部独立复跑与PR合并由对方另行处理。本次未合并PR、未向PR发布评论。
