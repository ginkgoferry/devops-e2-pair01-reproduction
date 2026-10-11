# AI_USAGE

## E3：B组最终收尾（2026-10-04）

| 项目 | 记录 |
|---|---|
| 使用角色／工具 | B组组长；Codex |
| 人工授权 | 同步main、保存成员1独立复跑证据、更新材料、对照PPT核验、分步提交推送、开组长PR后直接合并、从最终main打包ZIP；不另要求成员评审，不与A组发送消息 |
| AI实施 | 合并成员交付，新增跨平台verify_draft.py，整理ORACLE与真实证据边界、三人贡献和提交索引；导出Git历史／bundle并检查ZIP |
| 实际验证 | 整合版DRAFT 8项检查、真实clib 91项检查、小样本30项检查通过，脚本9项测试通过；精确证据目录见E3_SUBMISSION.md |
| 失败历史 | 首次DRAFT网络超时；参考样例编译后导出阶段被主动中断。第二轮通过。历史日志保留，不混写为代码失败或最终版本通过证据 |
| 限制 | 未在Windows亲自执行run.ps1；修复Mac证据不冒充Ubuntu；未运行自动DRAFT／MDFixer、完整上游测试、Linux跟踪或A组复检 |
| 贡献边界 | 本轮编码、命令执行和记录整理为AI辅助实施；其他两人贡献以各自提交和本人记录为准，不替其确认 |

## E3：B组组长最终交付复核（2026-10-03）

| 项目 | 记录 |
|---|---|
| 使用角色／工具 | B组组长；Codex |
| 人工授权 | 用户要求按建议完成：合并成员2 PR #8、同步组长分支、更新最终交付引用并复跑保存日志；暂不开组长PR、不打包ZIP |
| AI实施 | 核实PR最终SHA未变；使用merge保留成员历史，解决.gitignore新增规则冲突；更新ORACLE引用与状态，在隔离副本完整复跑并整理交接记录 |
| 实际验证 | 成员2最终SHA 2790d1a7718726d3e6f1a040c3e821f80e0acd75；91项检查、54条命令通过，脚本9项单元测试通过；最终证据为e3/verification/evidence/20261003T110339603885Z/ |
| 会话修正 | 首次行为复核通过但输出含硬编码的旧待办；改为读取固定ORACLE状态。修正过程中变量名错误导致一次失败，随后修正并完整重跑，历史日志全部保留 |
| 来源与限制 | 保留全部旧日志；Mac实测不代表Ubuntu；没有DRAFT结果、A组确认或其他成员替代确认；成员1和组长分支评审仍待完成 |

## E3：B组组长真实clib接入（2026-10-02）

| 项目 | 记录 |
|---|---|
| 使用角色／工具 | B组组长；Codex |
| 提示摘要 | 先尽量完成组长当前能做的部分，最后说明做了哪些、还缺哪些 |
| 人工授权 | 用户授权继续组长分支的现有分工；未要求合并成员PR、提交或推送，未授权与A组发送消息 |
| 后续版本保存授权 | 用户明确要求将本次工作commit＋push到自己的分支；按代码、运行证据、文档分步提交，仅推送feature/e3-verification，不合并其他分支、不创建PR |
| AI实施 | 固定读取成员2真实clib交付，独立复核宏修复；新增对象编译及.d参考Patch，在真实项目上验证头文件更新、无效候选拒绝和恢复；更新文档与状态 |
| 技术选择归属 | 使用clib-configure --version规避clib在线发布检查、精确退出码及匹配manifest成功对照、隔离副本与逐次证据目录，均为AI在本次授权范围内提出并实现，未冒充人工逐项决策 |
| 会话自查与修正 | 指定make目标的文案与默认构建不同，改用链接命令／二进制哈希／实际功能判据；修正新Patch的hunk行数；原失败日志保留 |
| 实际验证 | 真实clib最终基线全部通过，包含成员宏补丁与上游C1逐字节一致、两次头文件更新、默认9个二进制、无效候选退出2及恢复；原小样本回归通过，脚本9项单元测试通过 |
| 来源与限制 | 人工预期为B_GROUP_ORACLE，实际日志独立保存；Mac环境不等于Ubuntu已验证；不声称自动MDFixer、DRAFT、Linux跟踪、完整上游测试或A组确认 |
| 关联材料 | e3/verification/clib_baseline.py、fixtures/clib、patches/clib-*.patch、README.md、HANDOFF.md及evidence/20261002T134555730811Z/；未代填成员个人确认 |

## E3：B组组长独立验证（2026-09-30）

| 项目 | 记录 |
|---|---|
| 使用角色 | B组组长 |
| 工具与任务 | Codex；准备当前可独立完成的Implicit基线、无效候选恢复和复跑脚本 |
| 提示摘要 | 创建feature/e3-verification，按已确定分工完成当前能做的工作，暂不与A组沟通 |
| AI建议 | 自建GNU Make小样本，生成.d依赖；在隔离副本验证旧结果、修复、再次增量更新和候选拒绝恢复 |
| 人工选择 | 组长授权采用推荐方式先做独立实验；沿用三人分工，其他成员输入后续接入 |
| 调整与验证 | 首次开发预演发现无效Patch换行格式错误，修正后完整基线通过；脚本针对错误输出、缺失命令、超时及缺失产物检查失败判定 |
| 来源与限制 | 自建答案标记B_GROUP_ORACLE；Mac运行证据不代表Linux跟踪结果；未运行自动MDFixer或DRAFT，未生成A组确认 |
| 关联材料 | e3/verification/README.md、verify.py、fixtures、patches、evidence；文件哈希和运行基准SHA记录于证据目录 |

| 项目 | 记录 |
|---|---|
| 使用角色 | B组 |
| 工具 | OpenAI Codex desktop agent；底层精确模型未向会话暴露 |
| 任务 | 阅读E2课件和四篇论文，生成接口契约、Schema、样例、ADR和Backlog |
| 提示摘要 | 按PPT完成A/B协作材料，只保留课程要求，不写个人姓名 |
| AI建议 | 使用异步Job、Artifact URI、统一错误语义；选择clibs/clib及C0/C1/C2 |
| 人工采纳 | 采纳上述接口结构、项目、commit和验收责任 |
| 人工修改 | 删除个人姓名；将39个工程化文件精简为PPT要求的核心文件；初始阶段按要求暂不提交，材料确认后完成首次提交 |
| 人工拒绝 | 不把契约样例描述为真实工具运行结果；未获得明确授权时不创建GitHub远端 |
| 后续变更 | 获得明确授权后创建Private研究仓库，接收A组PR #1并完成E2-09记录 |
| 验证 | JSON Schema验证有效样例；确认无效任务类型、缺baseline和RD修复请求被拒绝 |

## 论文到设计的对应

论文名称、文件位置和字段级映射见 `REFERENCES.md`。本次采用的对应关系是：

- ICSE 2026 DRAFT：支持迭代次数、迭代日志、Dockerfile、镜像和最终验证结果；
- TSE BuildChecker：支持实际图、声明图以及 MD/RD finding；
- ISSTA 2024 EChecker：支持 base commit、历史 baseline 和增量 finding 变化；
- ASE 2025 MDfixer：支持确认后的 MD、声明风格、Patch 和独立复检。

## A组契约复核

| 项目 | 记录 |
|---|---|
| 使用角色 | A组 |
| 工具 | OpenAI Codex desktop agent；底层精确模型未向会话暴露 |
| 任务 | 复核FULL_CHECK、INCREMENTAL_CHECK、MD/RD格式和环境交接，准备A组PR |
| 提示摘要 | 在共同仓库补齐A组检测侧契约，说明如何校验和交付，不伪造E2-09确认或E3运行结果 |
| AI建议 | 为四类成功响应定义输出Schema；检测finding允许MD/RD；REPAIR只接受已确认MD；增加跨字段版本一致性检查 |
| 人工采纳 | A组确认采用四类成功响应的输出约束、检测侧MD/RD区分、REPAIR仅接收已确认MD，以及baseline、finding与任务的版本一致性校验 |
| 人工修改 | A组明确所有JSON均为E2契约样例，不代表真实工具结果；修正A/B构建与复检职责；完成E2-09三轮演练记录，E3实际环境信息在真实运行后补充 |
| 人工拒绝 | 在三轮演练完成前不提前把E2-09标记为DONE；不把JSON样例写成真实工具输出 |
| 验证 | 运行`validate.py`检查有效请求/响应、输出必填字段、非法任务、缺baseline、RD修复请求和版本不匹配 |

## A组全量检测Artifact补充

| 项目 | 记录 |
|---|---|
| 使用角色 | A组 |
| 工具 | OpenAI Codex desktop agent；底层精确模型未向会话暴露 |
| 任务 | 按课件BuildChecker要求重做全量检测Artifact交付，覆盖原先只有URI的占位内容 |
| 提示摘要 | 重做 A 组 BuildChecker 的全量检测 Artifact 交付，用可读取的实际图、声明图、MD/RD 报告和 finding 证据 JSON 替换原有 URI 占位内容，补充 Artifact Schema 及跨文件一致性校验 |
| AI建议 | 将实际图、声明图、ERROR_REPORT和finding证据落为可读取JSON，并单独定义Artifact Schema |
| 人工采纳 | 采用上述文件边界；所有样例标记`sample_only=true`，避免把E2契约样例写成真实检测结果 |
| 验证 | `validate.py`同时校验任务Schema、Artifact Schema、URI可读性、版本一致性和报告finding一致性 |

## E3：A组测试基线与交付整理（2026-10-11）

| 项目 | 记录 |
|---|---|
| 使用角色／工具 | A组；OpenAI Codex desktop agent |
| 任务 | 准备BuildChecker、EChecker测试基线，生成MD/RD输入及人工答案、真实C0/C1/C2历史、构建与Linux跟踪证据，并整理提交材料 |
| 提示摘要 | 依据E3课件要求，先拉取既有协作仓库，再完成A组任务；后续将分支改名为 `e3-A-baselines`，使用通用README，并按照B组格式补充贡献与AI使用记录 |
| 人工输入与选择 | 提供作业课件、协作仓库位置及A组身份，说明B组已完成；指定分支名称和文档表达要求；个人任务归属按 `CONTRIBUTIONS.md` 中的记录整理 |
| AI建议与实施 | 采用课件允许的小型GNU Make项目，限定目标 `main.o` 和项目文件依赖范围；生成独立实验副本、人工预期图、统一运行脚本、真实Git历史及离线bundle；在Ubuntu WSL中执行实验，整理环境、命令、输出、退出码和证据哈希 |
| 全量检测基线辅助 | 构造缺少 `config.h` 声明及冗余 `unused.h` 声明的样例，保存源码与Makefile快照，编写MD/RD人工依据及预期图；使用 `gcc -MM` 核对项目头文件依赖 |
| 增量检测基线辅助 | 生成声明正确的C0、增加include但遗漏 `feature.h` 声明的C1、只增加 `-DMODE=7` 编译选项的C2；保存真实SHA、提交差异、命令快照、人工预期和离线Git历史 |
| Linux验证辅助 | 执行完整与增量构建、运行程序并检查输出；保存 `make -pn` 声明数据库、strace文件与进程系统调用及头文件访问摘录 |
| 交付整理辅助 | 编写 `A_GROUP_E3_SUBMISSION.md`、运行说明、贡献与AI记录，补充Backlog；核验原有契约和证据哈希，导出提交ZIP；README改用仓库相对路径和通用命令 |
| 实际验证 | 最终证据 `e3/a-baselines/evidence/20261011T101819667460Z/` 中18项行为断言、62条命令通过；原有 `validate.py` 契约检查通过，Windows、Linux及提交ZIP中的证据哈希核验通过 |
| 失败与修正 | 首轮构建基线17项通过，但strace不可用；准备strace时出现解包命令问题及缺少libunwind运行库，修正后完成跟踪。原契约校验缺少jsonschema，使用隔离依赖完成验证。打包检查发现证据清单使用Windows路径分隔符，改为POSIX相对路径后重新核验通过 |
| 人工调整 | 分支名称改为 `e3-A-baselines`；移除README中的个人电脑路径及面向当前使用者的会话表述；按贡献记录列出个人任务范围 |
| 来源与限制 | 人工答案标记 `INSTRUCTOR_ORACLE`，依据课件示例，与实际运行日志分别保存。原始系统调用不是完整检测器结果；未运行真实BuildChecker/EChecker，未计算准确率、性能或完成E12跨组联调。A组小项目SHA与E2、B组clib上游SHA分别管理 |
| 贡献边界 | 脚本、样例、文档编写和命令执行采用AI辅助。成员任务归属依据贡献表；不将AI实施改写为成员手工编码，也不据此推定成员已各自独立复跑或完成评审 |

### 与A组贡献记录的对应

| 贡献记录负责人 | 任务范围 | AI辅助内容 | 核验材料 |
|---|---|---|---|
| 韩瑞 | 全量检测输入基线 | 生成MD/RD源码及Makefile、人工标签、预期依赖图和构建行为对照 | `e3/a-baselines/fixtures/md-rd-initial/`、`expected-graphs.json`、最终证据中的 `md-rd-oracle.json` |
| 付志伟 | 增量检测历史基线 | 生成C0/C1/C2真实提交、版本差异、命令快照和离线Git历史 | `e3/a-baselines/fixtures/C0/`、`fixtures/C1/`、`fixtures/C2/`；最终证据中的 `commits.json`、`history.bundle`、`history-oracle.json` |
| 徐鑫杰 | 构建行为与Linux验证 | 编写行为断言并执行Ubuntu WSL实验，采集Make数据库和文件、进程跟踪 | 最终证据中的 `commands.json`、`observations.json`、编号日志、`trace.log.*`、`trace-header-access.json` |
| 韩瑞 | 复跑与交付整理 | 编写运行、跟踪准备及哈希校验入口，整理提交索引和文档，完成契约回归与打包核验 | `e3/a-baselines/run.py`、`prepare_trace.py`、`verify_manifest.py`、`contract-validation.txt`、`A_GROUP_E3_SUBMISSION.md` |

### 实测结果摘要

- MD：初始输出1，修改 `config.h` 后普通增量构建仍输出1，完整重建输出2。
- RD：修改未使用的 `unused.h` 触发额外编译，功能输出仍为2。
- C0：项目依赖声明正确，输出10。
- C1：新增 `feature.h` 后基准输出12；将FEATURE改为3后，增量输出12，完整重建输出13。
- C2：仅改变编译命令，保留C1产物时增量输出12，完整重建输出19。

详细贡献见 [CONTRIBUTIONS.md](CONTRIBUTIONS.md)，课件要求与产物对应见 [A_GROUP_E3_SUBMISSION.md](A_GROUP_E3_SUBMISSION.md)。
