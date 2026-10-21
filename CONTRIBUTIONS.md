# A/B组贡献

| 组别 | 负责内容 | E2产物 | E3工作 |
|---|---|---|---|
| A组 | BuildChecker、EChecker及检测侧接口 | FULL_CHECK和INCREMENTAL_CHECK契约、图和错误报告格式 | 全量检测、增量检测、Patch复检 |
| B组 | DRAFT、MDFixer及环境和修复侧接口 | DRAFT和REPAIR契约、环境与修复产物格式 | 生成环境、修复MD、构建测试 |
| A/B共同 | 公共任务模型和架构决策 | Schema、错误码、ADR、Backlog | 联调并决定是否接受Patch |

## 当前可追溯记录

- B组初始提交`6a4158e`：建立E2契约、Schema、样例、ADR和Backlog草稿。
- A组通过PR #1补充FULL_CHECK和INCREMENTAL_CHECK输出约束，区分检测侧MD/RD与修复侧MD，增加版本一致性校验、环境交接说明并完成E2-09记录；合并提交为`e1f8a08`。
- A组后续重做BuildChecker全量检测Artifact交付：补齐实际图、声明图、MD/RD报告及证据文件，为其增加独立Schema和跨文件一致性校验。
- B组在A组PR合并后核对课件要求，统一状态、记录与验证结果。

各组通过自己的分支和PR提交，不在文档中把契约样例描述为真实工具结果。作者和提交说明由Git历史保留；E3阶段继续记录工具运行日志和Artifact。

## E3：B组组长（2026-09-30）

- 分支：`feature/e3-verification`。
- 实现：自建Implicit小样本、固定人工答案、参考Patch、无效候选Patch、统一复跑脚本和脚本失败判据测试。
- 实验：在Mac重现漏重建，验证两次修复后增量更新、main.d、无效候选拒绝及Makefile恢复；保存日志和源码快照。
- 证据：`e3/verification/evidence/20260930T133131628923Z/`；原始开发失败记录也保留，原因见实验README。
- 整理：三人分工、环境说明、自己的AI记录和Backlog。未代填其他两人的贡献；接入其材料和最终打包仍待完成。

## E3：B组三人最终汇总（2026-10-04）

| 负责人 | 完成工作 | 证据与版本 |
|---|---|---|
| 成员1 | B-01～B-05，clib C0 DRAFT失败／成功环境与功能验证 | e3/draft；最终737d09a；个人贡献和AI使用以其目录记录为准 |
| 成员2 | B-06～B-09，固定MD、Macro参考修复与漏重建／增量验证 | e3/repair；最终2790d1a；个人贡献和AI使用以其目录记录为准 |
| B组组长 | Implicit扩展、B-10拒绝恢复、B-11跨平台复跑入口、B-12材料核验与打包 | e3/verification、E3_SUBMISSION.md；最终整合复跑全部通过 |

组长在Mac独立验证成员1Ubuntu amd64容器，保留历史网络／中断记录；再次复跑成员2真实clib和小样本。AI辅助脚本与材料整合如实记录在AI_USAGE，不代填其他成员的人工声明。打包Git历史保留三人提交作者和文件变化。本次用户授权组长PR创建后直接合并，不另声称获得成员或A组批准。

## E3：B组组长最终交付复核（2026-10-03，历史记录）

- 按组长授权合并成员2 PR #8，保留成员提交历史；将main通过merge同步到`feature/e3-verification`，`.gitignore`冲突保留双方规则。
- 更新固定输入为成员2最终提交`2790d1a7718726d3e6f1a040c3e821f80e0acd75`，最终证据`e3/verification/evidence/20261003T110339603885Z/`：91项检查、54条命令通过，脚本9项单元测试通过。修正脚本硬编码的旧验收状态，开发失败和旧证据未覆盖。
- AI执行同步、复跑和状态整理；未代填成员贡献或A组确认。成员1DRAFT、组长分支评审和最终ZIP仍待完成，本次不开组长PR。

## E3：B组组长真实clib接入（2026-10-02，历史记录）

- 在`feature/e3-verification`继续工作，不合并或代改成员2分支；固定读取成员2提交`bdf5b3888e48b50516dda3ddaaf8df4fb51e5938`。
- AI辅助新增真实clib验证模块及参考Patch：独立复核C0源码缺失依赖与成员宏补丁，在同一项目复现头文件漏重建，再验证Implicit自动依赖、两次头文件增量更新和默认9个二进制构建。
- 在真实clib上验证B-10：无效候选可应用但构建退出2，记录REJECT，恢复Makefile哈希并重新构建、功能验证。
- 更新B-11统一运行入口、环境与证据记录、脚本判据测试、交接说明；新增开发失败日志和最终通过证据`e3/verification/evidence/20261002T134555730811Z/`。
- 本次AI辅助实现与实际运行不写成组长本人手工编码；人工授权与AI执行边界见`AI_USAGE.md`。其他成员贡献由其本人确认。
- B-12只完成当前本人的记录与待办整理。成员1DRAFT、成员2修正版最终验收、组内评审、最终合并版本和ZIP尚未完成；未替A组生成复核结论。本次按代码、运行证据和文档分步提交到`feature/e3-verification`，仅推送该分支，暂不开PR。

## E3：A组测试基线（2026-10-11）

- 分支：`e3-A-baselines`。
- 实现：依据课件建立 MD/RD 小项目及 C0/C1/C2 历史样例，编写统一运行入口、人工预期图、环境记录和证据哈希校验脚本。
- 实验：在 Ubuntu WSL 中重现缺失依赖导致的漏重建、冗余依赖导致的额外编译，以及只修改编译命令后的过期产物；保存构建输出、退出码、源码快照和 Linux 原始系统调用跟踪。
- 证据：`e3/a-baselines/evidence/20261011T101819667460Z/`；18项行为断言、62条命令通过。首轮未跟踪记录及 strace 准备过程的失败说明保留在相应证据目录。
- 整理：提交索引、复跑说明、AI使用记录与Backlog补充；完成原有E2契约回归及提交包证据哈希核验。

## E3：A组交付汇总（2026-10-11）

| 负责人 | 完成工作 | 证据与版本 |
|---|---|---|
| 韩瑞 | 全量检测输入基线：准备 main.o 缺少 config.h、多声明 unused.h 的样例，记录人工判断依据及声明图、实际依赖图预期 | `e3/a-baselines/fixtures/md-rd-initial/`、`expected-graphs.json`、最终证据中的 `md-rd-oracle.json`；|
| 付志伟 | 增量检测历史基线：生成声明正确的C0、增加include但遗漏声明的C1、仅修改编译命令的C2，保存真实提交和离线历史 | `fixtures/C0/`、`fixtures/C1/`、`fixtures/C2/`；最终证据中的 `commits.json`、`history.bundle`、`history-oracle.json` |
| 徐鑫杰 | 构建行为与Linux验证：核对编译器头文件依赖，复现MD、RD及命令变化的构建后果，保存Make声明数据库和文件、进程跟踪 | 最终证据中的 `commands.json`、`observations.json`、编号日志、`trace.log.*`、`trace-header-access.json`；18项断言通过 |
| 韩瑞 | 复跑与交付整理：提供运行和跟踪准备入口、环境及哈希清单、课件对照、贡献和AI记录，核验契约与压缩包 | `run.py`、`prepare_trace.py`、`verify_manifest.py`、`contract-validation.txt`、`A_GROUP_E3_SUBMISSION.md`；|



### 固定历史版本

以下SHA属于A组课件小项目，保存在最终证据目录的 `history.bundle` 中，与E2及B组clib上游版本分别管理。

| 版本 | 提交SHA | 验证结果 |
|---|---|---|
| C0 | `89fea69af9213f9604d130fc0c2e98d5a899f8d0` | 声明与项目依赖对应，输出10 |
| C1 | `e2eb6a08560e03dc919b54a4937932bc22adbdca` | 新增 feature.h 缺失依赖；基准输出12，修改头文件后增量12、完整重建13 |
| C2 | `02e306fd8f60bc4bbf898fdf3551d697cedf4d38` | 仅增加编译选项 -DMODE=7；保留C1产物时增量12、完整重建19 |

本次交付范围为测试基线、人工预期与实际构建观察。原始系统调用与人工图分别保存；真实BuildChecker/EChecker报告、检测结果一致性和性能比较按后续实验安排开展。提交入口见 [A_GROUP_E3_SUBMISSION.md](A_GROUP_E3_SUBMISSION.md)，运行说明见 [e3/a-baselines/README.md](e3/a-baselines/README.md)。

## E4：B组成员2服务与测试（2026-10-16至17日）

- 身份：成员2，学号241250096；分支：`feature/e4-b-tests`。
- B-06：核对并完善DRAFT服务CLI，增加可配置的构建超时；2026年10月17日容器内完整单元测试为`15 passed`，日志见`/home/s241250096/241250096/e4-member2-validation-20261017/evidence/test.log`。
- B-07：在服务器容器中使用`Dockerfile.broken`真实冒烟，记录Docker Server 29.1.3、构建退出码1、`/bin/sh: 1: make: not found`，结果`passed=true`。
- B-08：将判据收紧为shell真实命令不存在错误，`RUN echo "make: not found" && exit 42`不再误判；标准样例仍通过。异常样例和1秒真实超时分别见`smoke-echo-regression.log`及`smoke-timeout.log`，均由CLI返回1；缺少Docker等单测见`unit-abnormal-timeout.log`。
- 个人B-10：扫描研究仓库1143个已跟踪文件、Git历史和服务镜像，未发现密钥，见`secret-scan.txt`；假Key检查退出1，随后从索引和文件系统清理，复扫退出0且临时仓库状态为空，见`fake-key-detected.log`及`fake-key-cleanup-rescan.log`。
- 验证版本与运行方式：完整基线SHA为`bbcd55bd05cc2fa7ad612feb484d5122401a65f9`，服务镜像为`e4-draft:241051006`，镜像ID为`sha256:8ee4b235824b8633bf90b4a07bbc6395dd7155947fc6036914f6fc4dac615082`；当前代码从服务器目录`/home/s241250096/241250096/e4-member2-validation-20261017`挂载到容器`/workspace`。完整命令、修订文件哈希和全部日志索引见`e4/B-draft/MEMBER2_VALIDATION.md`。
- 验证边界：服务器约1.7 GiB内存不满足`make doctor`最低要求，未声称`make all`通过。额外镜像重建因Debian软件源下载过慢而中止；本次服务验证使用组长已构建的固定镜像并挂载当前服务代码。
- 当时待整合项现已完成：成员2于10月20日在69adec6版本独立完整复跑，并由组长与成员1的同版本证据统一对照，最终索引见LEADER_RECORD.md。

## E4：B组组长整合与低配适配（2026-10-18）

- 整合成员交付后，在基线`2e11beb`上增加显式内存门槛参数，保留默认3.5 GiB；同步运行说明、分工、交接与实测索引。
- 使用组长服务器账号执行1.5 GiB适配配置完整流程，构建、容器15项单测、冒烟及仓库/历史/镜像扫描通过；本地和服务器各16项脚本回归通过。
- AI辅助实现、运行和文档整理；实测为未提交补丁输入，详见`e4/B-draft/LEADER_RECORD.md`。不将组长运行冒充组员对照或原配置验收通过。

## E4：最终复跑与核验（2026-10-18至20日）

- 成员1：在本人独立克隆的69adec6版本执行低配完整流程，15项单测、冒烟及扫描通过；完成假Key检出与清理复扫，交付准确SHA及证据目录，已由组长核验。
- 成员2：在本人独立克隆的同一69adec6版本完成相同流程与假Key检查，记录Git bundle导入方式及实际origin，交付运行和清理证据，已由组长核验。
- B组组长：读取并备份两位成员原始证据，逐项比较工具清单、单测与冒烟；本人同运行代码配置的完整流程和假Key补验通过，统一完成状态、贡献、AI说明及提交索引。没有代填外组检查或低配验收批准；代码无需新增功能，收尾提交仅更新文档。
- 三人证据路径、版本差异及组长未提交补丁输入边界见 `e4/B-draft/LEADER_RECORD.md`；两位成员同SHA的对照成立，组长只按实测代码摘要及配置比较，不冒充三人完全同SHA。

## E4：三人实际交付与外组互查索引（2026-10-21）

| 负责人 | 工程交付 | 运行与核验记录 |
|---|---|---|
| 成员1 | 核验基础镜像digest/架构、依赖锁文件、普通用户和Compose socket组权限；提交Debian镜像源适配，PR #13合并 | MEMBER1_VALIDATION.md保留工程历史；69adec6完整复跑与假Key检查见LEADER_RECORD.md |
| 成员2 | 服务CLI、超时及错误判据、测试与真实/伪造错误回归；提交3ae476b已合入main | MEMBER2_VALIDATION.md保留分项历史；69adec6完整复跑与假Key检查见LEADER_RECORD.md |
| B组组长 | 服务器与模板准备、执行链路和扫描、低配配置、成员验收及整合、三人结果核验和汇总、提交包；执行B检查A | 分工见B_GROUP_ASSIGNMENT.md，原始目录及结果见LEADER_RECORD.md；交叉互查基于A分支baec67c而非main |

本次B检查A由B组组长账号执行，AI辅助操作并记录：按A组README运行退出0，13项服务测试、9项脚本测试、strace冒烟、扫描、假Key及运行约束通过，17份证据哈希核验通过。HTTPS获取超时后，经用户明确授权改用完整Git bundle导入；没有修改A组代码或将该外组运行计为A组内部第二名成员复跑。A组PR #14在本次记录时仍OPEN；未在本任务中合并或发布评论。
