# E5 B组组长复现与最终验收

负责人：241051006。实际收尾：2026年10月29日。范围：B组DRAFT基础样例，E6/E7不在本次验收中。

## 最终结果

- 成员1交付6756fe2已通过PR #17合并；成员2交付15fd7f6已通过PR #18合并。
- 最终采用成员1错误驱动候选2的华为源适配版本；候选2、3原文相同，R2依据成立。两类输入与实际初始Dockerfile一致，候选和来源对比见selection.json及error/context-review.json。
- 候选SHA256：`10d91d7f4e7da233711c19da1492a71380ca86384f3df8cec0c09a0333e9463d`。
- 正式实测代码：`54880419bcd6c760085a4c3c7d3de01dfb28ef09`；后续只更新报告，不把文档或合并SHA冒充实测SHA。
- 最终镜像：`sha256:a6985f873b737981875748bec91dbc5932faabe826acce0c26443cd8ebf1664d`。
- 服务器Ubuntu 22.04、x86_64、2核、可见内存约1.7 GiB；显式最低1.5 GiB配置通过，默认4 GiB自检失败如实保留。

## 正式证据

组长克隆：`/home/s241051006/241051006/e5-final-20261029`；下表相对其`e5/B-draft/work/final-acceptance-20261029/`。

| 检查 | 实际结果 | 证据 |
|---|---|---|
| 环境 | 默认自检退出1；显式1.5 GiB自检退出0 | doctor-default/、doctor-lowmem/ |
| 执行链路 | 30项脚本回归通过 | runner-tests.log |
| 整合服务构建及容器测试 | 退出0，36项通过 | service/build/、service/image/、service/unit-tests/ |
| 原始失败 | Docker build退出1，真实make缺失；采集脚本退出0 | initial/iter-01/、initial-failure.log |
| 两类候选复核 | 错误驱动候选2/3相同；上下文3个候选无多数 | error-review.json、context-review.json |
| 最终候选独立复建 | 退出0，输入副本及哈希与已接收候选一致 | final-build/ |
| 同镜像ID功能验证 | 退出0，stdout为hello E3 | final-verify/ |
| 源码、历史及镜像扫描 | 服务镜像与最终镜像均通过 | service-scan.log、final-image-scan.log |
| 源码溯源 | 各阶段source.json同SHA且工作区干净 | 各阶段source.json、status.log |

完整命令、退出码与耗时见commands.json；Docker共享缓存按正常构建使用，未声称无缓存构建。

成员2账号复核：`/home/s241250096/241250096/e5-final-review-20261029/e5/B-draft/work/final-review-20261029/`。同一实测SHA、候选哈希和最终镜像ID核对一致；程序退出0、输出hello E3，扫描通过。此次技术复核由Codex按组长授权在s241250096账号代执行，comparison.json注明执行人，不冒写成员2本人确认；其本人原始实验与贡献以已合并交付为准。

## 论文步骤、实际做法与差异

| 项目 | 本次实际情况 |
|---|---|
| 输入 | Tiny Greeting及教师失败起点；未复现论文35项目统计或提高项目集合 |
| 错误反馈 | 真实构建日志、关键词及末50行；根因提取针对缺make课堂样例 |
| 错误驱动 | DeepSeek网页，三次对话各一个候选；实际型号未知。digest来源不确定及人工补全说明按组长确认口径保留 |
| 上下文驱动 | 一次Codex生成3个候选，来源明确；人工偏好候选1，未执行R4，作为方法差异保留 |
| 方法比较 | 两类使用不同模型和交互方式，只比较候选和实际运行结果，不据此宣称README上下文提升效果 |
| 选择与复建 | R1按各次修复实验记录；最终采用错误侧R2方案。独立验收重建已选方案，不当成新的修复迭代 |
| 环境与过程 | 镜像站固定digest、软件源适配、低配服务器与共享Docker缓存；手工分步构建/验证不等同E6自动流程 |

## 归档与复跑

最终输入在final-inputs/，清单含实际字节哈希；两名成员原始work和组长最终证据在本地及服务器归档中保留。交付入口为仓库根目录E5_SUBMISSION.md，归档为B01-E5-20261029.tar.gz，SHA256随包提供。原报告修订提交与实测代码SHA分别记录。

本轮组内技术验收按显式低配及已声明方法差异完成，不宣称默认4 GiB资源检查通过或两类均严格执行R1—R4。原预演仅留历史记录，未替代本次正式结果。


## 组长预演

2026年10月28日预演通过，代码SHA为`bffe6b90265c8317a88afa8d6d495fda6d215248`；后续报告提交另记，不冒充实测代码SHA。

- 服务器克隆：`/home/s241051006/241051006/e5-leader-verification-20261028`。
- 证据目录：上述克隆的`e5/B-draft/work/leader-rehearsal-20261028/`。
- 本地备份：`Reproduction/server-access/preparation-evidence/e5-leader-verification-20261028/`。
- 来源：教师已记录DeepSeek候选，未新调用模型；仅将候选Debian源切换至清华源，FROM digest和项目指令不变，原文及修改保存在证据目录。

| 检查 | 结果 | 证据目录内路径 |
|---|---|---|
| 脚本回归与低配环境 | 30项通过；显式1.5 GiB配置通过 | runner-tests.log、doctor/env.json |
| 输入与构建 | 保存候选/项目副本及哈希，构建退出0，约330秒 | rehearsal-source.json、build/inputs.json、build/build/ |
| 镜像与运行 | 按同一镜像ID运行，退出0，stdout为hello E3 | build/result.json、verify/result.json、verify/verify/ |
| 扫描与版本 | 仓库、历史及镜像扫描通过，工作区干净 | scan.log、各阶段source.json、status.log |

镜像ID：`sha256:c780713e7daec4a2e06bc5e8cae82e31697845fa1385983bee3baf7d116f5f57`。
候选SHA256：`96b25e7e55ebc165a7c7154471785732cc43308d420becec64100e7a4fb69c4d`。
已交叉核对源码SHA、原始输入哈希、构建与运行的镜像ID及输出。本地服务36项及原有E2契约检查通过。

该结果只证明组长记录与复建流程可运行，不填入正式候选验收表。预演候选哈希保存在selection.json的已知历史中，正式R1评审时一并核对。
