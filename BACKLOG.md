# E2 / E3 / E4 Backlog

| ID | 任务 | 责任组 | 产物 | 验收条件 | 状态 |
|---|---|---|---|---|---|
| E2-01 | 统一任务模型 | A/B共同 | `task.schema.json` | 四类任务可表达 | DONE |
| E2-02 | 定义DRAFT契约 | B组 | DRAFT请求/响应样例 | 缺验证命令被拒绝 | DONE |
| E2-03 | 定义全量检测契约 | A组 | FULL_CHECK输入、输出、图、MD/RD及证据样例 | 输出与Artifact均受Schema约束，引用可读取，成功结果可包含MD/RD | DONE |
| E2-04 | 定义增量检测契约 | A组 | INCREMENTAL_CHECK输入、输出及基线检查 | 缺baseline或基线不匹配被拒绝 | DONE |
| E2-05 | 定义修复契约 | B组 | REPAIR样例 | 只接受CONFIRMED MISSING | DONE |
| E2-06 | 定义Artifact和错误码 | A/B共同 | `INTERFACE.md`、样例 | 另一组能解释读取方式 | DONE |
| E2-07 | 记录架构决策 | A/B共同 | `ADR.md` | 包含选择、替代方案和代价 | DONE |
| E2-08 | 记录AI使用 | B组 | `AI_USAGE.md` | 有AI建议、人工判断和验证 | DONE |
| E2-09 | 配对课堂演练 | A/B共同 | 双方口头解释同一请求/响应 | 完成三轮交换 | DONE |
| E2-10 | A组契约复核 | A组 | Schema、样例、校验脚本和复核记录 | PR通过校验并由B组确认 | DONE |
| E3-B01 | DRAFT参考环境基线 | B组 | Dockerfile、镜像记录、日志 | 缺工具链失败，参考构建和版本验证通过 | DONE |
| E3-A01 | C0全量检测 | A组 | 实际图、声明图、MD/RD | commit和配置匹配 | TODO |
| E3-A02 | C0→C1→C2增量检测 | A组 | 更新图和错误变化 | 基线可追溯 | TODO |
| E3-B02 | MDFixer固定输入与参考修复基线 | B组 | ORACLE、Patch和修复报告 | 漏重建、修复后增量更新及拒绝恢复通过 | DONE |

## E3组长独立基线

E3准备参考测试基线，不把参考Patch通过写成MDFixer自动修复已经实现。A组E3基线已交付；上方A组TODO行描述后续真实检测器输出，自动工具和真实跨组复检属于后续实验。

| ID | 任务 | 责任方 | 产物 | 验收条件 | 状态 |
|---|---|---|---|---|---|
| E3-L01 | B-08/B-09 Implicit参考修复 | B组组长 | fixtures、implicit.patch、main.d与日志 | 两次改头文件均触发普通增量重建并得到新结果 | DONE |
| E3-L02 | B-10无效候选拒绝与恢复 | B组组长 | invalid.patch、决策记录、恢复日志 | 构建失败候选被拒绝，恢复哈希一致且输出3 | DONE |
| E3-L03 | B-11复跑脚本及环境记录 | B组组长 | verify.py、环境与命令记录、脚本测试 | 基线通过；错误输出、缺失命令、超时和缺失产物被正确拒绝 | DONE |
| E3-L04 | 其他成员基线接入及B-12提交准备 | B组组长 | 交叉复跑记录、贡献汇总、提交索引 | B组材料到齐、核验完成，可从最终main导出ZIP | DONE |
| E3-L05 | 真实clib参考基线接入及组长扩展 | B组组长 | clib_baseline.py、固定ORACLE、Implicit／无效Patch、真实日志、HANDOFF.md | 独立复核成员2宏修复；两次改头文件增量正确；默认全构建、无效候选拒绝与恢复通过 | DONE |

成员1最终交付`737d09a366d0fc2e6a3010b0fe59f08ef89a1c8a`与成员2最终交付`2790d1a7718726d3e6f1a040c3e821f80e0acd75`已验收。B组证据入口见`E3_SUBMISSION.md`；A组已合并的基线入口见`A_GROUP_E3_SUBMISSION.md`，双方原始记录保留。基线交付不代表自动工具实现或E12跨组联调完成。

## A组E3基线补充（2026-10-11）

E3-A01/A02原行描述真实检测器输出，属于后续工具阶段，继续保留TODO。PPT本次要求的测试输入、人工预期与构建实测已完成：e3/a-baselines，18项断言通过，含真实C0/C1/C2及Linux原始跟踪。

## E4 B组收尾（2026-10-20）

| ID | 工作 | 结果 | 状态 |
|---|---|---|---|
| E4-B01 | 初始化、模板、镜像digest/依赖及Compose | 成员工程改动合入；非root及Docker socket运行通过 | DONE |
| E4-B02 | CLI、单测及冒烟 | 15项通过；真实make缺失识别、异常/超时回归完成 | DONE |
| E4-B03 | 一键执行、自检、扫描及低配适配 | 默认3.5 GiB保留；显式1.5 GiB配置全流程通过 | DONE |
| E4-B04 | 成员独立复跑、假Key及结果对照 | 两成员同69adec6完整SHA、同参数；工具清单一致，三人假Key均检出且清理复扫通过 | DONE |
| E4-B05 | 贡献、AI使用、证据索引与提交整理 | 见LEADER_RECORD.md、CONTRIBUTIONS.md、AI_USAGE.md；原始work不提交Git | DONE |
| E4-EXT01 | 相邻组仅按README重跑 | 未收到外组实测反馈 | TODO |
| E4-EXT02 | 低配适配验收确认 | 待教师/助教反馈，不默认视为批准 | TODO |

## E4 A组 BuildChecker（2026-10-20）

| ID | 工作 | 结果 | 状态 |
|---|---|---|---|
| E4-A01 | BuildChecker镜像、Compose、锁文件与非root环境 | 固定摘要镜像已在Ubuntu WSL Docker构建，运行约束核验通过；课程服务器待验收 | IN REVIEW |
| E4-A02 | CLI、单元测试与MD/RD固定样例 | 容器13项服务测试、宿主机8项脚本测试通过；课程服务器复跑待补 | IN REVIEW |
| E4-A03 | strace冒烟、工具版本和一键证据链 | 两轮新克隆本机make all退出0，冒烟/扫描/约束通过；正式服务器流程待补 | IN REVIEW |
| E4-A04 | 密钥检查及另一名成员独立复跑对照 | 本机工作区/暂存区/日志/历史/镜像扫描及假Key清理通过，真人独立复跑未完成 | TODO |
| E4-A05 | README、交接与提交索引 | 已完成，不代填运行结论 | DONE |
| E4-A06 | B组按A组README交叉检查 | 命令、预期结果、故障排查及CROSS_CHECK.md已备齐；B组组长表示后续运行，结果待回填 | TODO |

## E4 A组本机容器验证（2026-10-21）

本机技术验证已完成，标记LOCAL_ONLY/PASS_LOCAL。源码、依赖、容器13项测试、宿主机8项测试、strace冒烟和实际运行约束已核验；同机新克隆对照不替代两名成员独立复跑。服务器入口与学号身份尚待提供，E4-A01～A04的正式课程验收不提前标记DONE。
