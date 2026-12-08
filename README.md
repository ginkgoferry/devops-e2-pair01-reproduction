# A01 / B01：DevOps 课程集成仓库（E2—E14）

本仓库保存A/B两组的课程实验成果：E2接口契约、E3测试基线、E4工程环境、E5—E7复现与CI、E8—E10检测/修复实现、E11—E12五阶段流水线与真实项目接入、E13交叉测试与质量门禁、E14集成候选发布。A组负责 BuildChecker 和 EChecker，B组负责 DRAFT 和 MDFixer。E2只定义契约，E3提供参考测试基线，E4建立可重复运行的服务骨架；后续实验在此基础上实现并验证自动工具。期末验收统一从 [FINAL_INDEX.md](FINAL_INDEX.md) 进入。

## 从哪里开始

| 目的 | 入口 |
|---|---|
| 期末报告、汇报与提交材料导航 | [FINAL_INDEX.md](FINAL_INDEX.md) |
| 查看E13—E14交叉记录、门禁与候选发布 | [交叉记录](docs/students/241051006/e13-e14/交叉记录_20261206晚_正式窗口.md)、[候选发布说明](docs/students/241051006/e13-e14/候选发布说明.md)、[缺陷Issue与修复PR](docs/students/241051006/e13-e14/缺陷Issue与修复PR.md) |
| 查看E10—E12最终验收 | [E10_E12_B_FINAL.md](E10_E12_B_FINAL.md)、[A组E10—E12](A_GROUP_E10_E12_SUBMISSION.md) |
| 运行或检查A组E4环境 | [e4/A-buildchecker/README.md](e4/A-buildchecker/README.md) |
| 查看A组E4交付范围 | [A_GROUP_E4_SUBMISSION.md](A_GROUP_E4_SUBMISSION.md) |
| 查看A组241250102复跑与两轮对照 | [个人复跑报告](e4/A-buildchecker/MEMBER_241250102_VALIDATION.md)、[两轮记录](e4/A-buildchecker/RERUN_RECORD.md) |
| 运行或检查B组E4环境 | [e4/B-draft/README.md](e4/B-draft/README.md) |
| 查看E4三人结果、版本、证据和重跑对照 | [e4/B-draft/LEADER_RECORD.md](e4/B-draft/LEADER_RECORD.md) |
| 查看分工、个人贡献及AI记录 | [B_GROUP_ASSIGNMENT.md](B_GROUP_ASSIGNMENT.md)、[CONTRIBUTIONS.md](CONTRIBUTIONS.md)、[AI_USAGE.md](AI_USAGE.md) |
| 查看E3 A/B交付 | [A_GROUP_E3_SUBMISSION.md](A_GROUP_E3_SUBMISSION.md)、[E3_SUBMISSION.md](E3_SUBMISSION.md) |
| 查看E2接口约定 | [INTERFACE.md](INTERFACE.md) |

截至2026年10月21日，B组E4内部工程、独立复跑、结果对照及假Key检查已完成，结论为**低配适配配置下全流程通过**。A组韩瑞241250087首轮与241250102本人授权AI辅助的个人新克隆复跑均退出0；同SHA、同资源参数，13项服务/9项脚本测试通过，8项技术对照一致，原始日志已回收核验。详细参与方式与验收范围见A组交付索引。

B检查A的一侧已完成：对A组PR #14分支提交baec67c，授权bundle导入后按其README运行通过；这份记录对应该历史分支版本，不作为合并后版本另一次实测。B组记录中的A检查B反馈及B组低配验收确认仍待取得，详见组长记录。

## 研究对象

A/B双方选定以下项目和提交用于E2契约及E3复现。三个commit已确认存在且顺序连续；可构建性和预期错误变化由E3真实运行验证。

- 项目：`https://github.com/clibs/clib.git`
- C0：`29b81162e796c6efa45d2ad42db8b191a04f771f`
- C1：`2e8f12fe76f21fb5f0fb09338f06743a17a7592e`
- C2：`99a5d33a1b597267b22374edd5b0eef9ce3d1275`
- 配置：`ubuntu22.04-gcc-make-default`
- 构建：`make clean && make -j2`
- E2约定验证入口：`./clib -V`；E3实际执行范围见下方提交索引，不声称已运行完整上游测试套件。

## 文件

| 文件 | 用途 |
|---|---|
| `INTERFACE.md` | 四服务输入输出、交接文件、状态与错误码 |
| `task.schema.json` | 四类异步任务统一Schema |
| `contract-examples.json` | 请求、响应、错误和Artifact样例 |
| `artifact.schema.json` | BuildChecker图、报告和证据Artifact的Schema |
| `artifacts/full-c0/` | 可读取的全量检测契约样例，不代表真实运行结果 |
| `ADR.md` | 架构决策记录 |
| `BACKLOG.md` | 任务、责任组、产物和验收条件 |
| `AI_USAGE.md` | AI建议、人工判断和验证 |
| `REFERENCES.md` | 四篇论文与E2字段的对应关系 |
| `CONTRIBUTIONS.md` | A组和B组工作划分 |
| `PAIRING_EXERCISE.md` | E2-09三轮接口交换记录 |
| `validate.py` | PPT要求的有效/无效样例检查 |
| `requirements.txt` | 校验依赖 |

## E2契约验证

```bash
python3 -m pip install -r requirements.txt
python3 validate.py
```

预期结果：四类请求和响应通过；未知任务类型、缺少baseline、REPAIR输入RD均被拒绝；检测到MD仍是`SUCCEEDED`；BuildChecker的图、报告与证据Artifact可读取且跨文件一致。

## E2 / E3完成情况

- B组已提交E2契约初稿，A组已通过PR #1完成检测侧契约复核。
- FULL_CHECK输入输出已连接到可读取的实际图、声明图、MD/RD报告和证据样例；INCREMENTAL_CHECK及REPAIR边界已有可校验样例。
- E2-09三轮接口交换已经完成，结论记录在`PAIRING_EXERCISE.md`。
- B组E3参考测试基线已完成：DRAFT失败／成功环境样本、固定MD及参考修复、Implicit扩展、拒绝与恢复；自动工具实现属于后续实验。
- A组E3测试基线已新增到 `e3/a-baselines/`：MD/RD、真实C0/C1/C2、Linux运行与跟踪；E2图与报告仍为契约样例，不作为E3实测。

## 可追溯记录

- 集成仓库（public，课程要求）：`https://github.com/ginkgoferry/devops-e2-pair01-reproduction`
- B组初始提交：`6a4158e`
- A组契约复核：PR #1
- A组PR合并提交：`e1f8a08`
- 契约验证：`python3 validate.py`

## E3：B组环境与修复测试基线

- 分工与截止时间：[B_GROUP_ASSIGNMENT.md](B_GROUP_ASSIGNMENT.md)。
- 实验、环境、预期与实际日志：[e3/verification/README.md](e3/verification/README.md)。
- 运行：`python3 e3/verification/verify.py`；无需额外Python依赖。
- 原独立小样本已在Mac完成Implicit参考修复、增量重建、无效候选拒绝和恢复；现已增加真实clib C0的成员2修复复核与组长扩展入口：`python3 e3/verification/verify.py --clib-source <clib-source-directory>`。
- 人工预期标明`B_GROUP_ORACLE`，与实际日志分开；成员1、成员2交付已验收并合并。DRAFT已在Ubuntu容器独立验证，修复基线为Mac实测，不等于修复已在Ubuntu验证。尚未获得A组确认。
- B组提交入口：[E3_SUBMISSION.md](E3_SUBMISSION.md)，包含PPT对照、三人贡献、最终证据、运行命令和范围限制。

## E3：A组测试基线

提交索引：[A_GROUP_E3_SUBMISSION.md](A_GROUP_E3_SUBMISSION.md)。环境、运行方式与证据说明：[e3/a-baselines/README.md](e3/a-baselines/README.md)。

从仓库根目录执行：

```bash
python3 e3/a-baselines/run.py
```

人工预期图与实测记录分别保存，C0/C1/C2真实提交历史可通过Git bundle恢复。该小项目历史独立于上文clib上游历史；真实检测器与跨组联调按后续实验安排开展。

## E4：B组可重复工程环境

在Linux服务器上的个人克隆中，先设置本仓库的学号身份，再从仓库根目录执行：

```sh
cd e4/B-draft
make MIN_MEM_GIB=1.5 all
```

- 本组服务器标称2核、2 GB，实际可见约1.7 GiB。上述参数显式使用1.5 GiB最低可见内存；不传参数仍按课程默认3.5 GiB检查。
- 成员1和成员2的共同实测版本为 `69adec66d8697adeb66686c8e7229bb4936a4ce6`，两人工作区干净、完整流程退出0，均15项单测通过，冒烟和扫描通过，工具清单一致。
- 组长实测输入为上述提交前的同运行代码补丁，已记录摘要及版本差异，未写成三人完全同SHA。后续收尾提交仅修改文档，不需要因提交号变化重复实验。
- 三人假Key检出、清理复扫及个人贡献均有索引；个人 `work/`、`.env`、密钥和镜像层不提交Git。运行条件、证据读取和外组检查方法见 [B组E4 README](e4/B-draft/README.md)。

## E4：A组容器验证补强（2026-10-21）

A组工程入口为 [e4/A-buildchecker/README.md](e4/A-buildchecker/README.md)，作业材料索引见 [A_GROUP_E4_SUBMISSION.md](A_GROUP_E4_SUBMISSION.md)。新增实际运行约束核验、暂存区与日志扫描、证据汇总及比较工具。本机Docker验证和课程服务器/成员独立复跑分别记录，最新进展见A组验证记录。

## E5 B组复现

B组DRAFT后续入口见 [e5/B-draft/README.md](e5/B-draft/README.md)，10月29日至11月2日分工见 [B_GROUP_ASSIGNMENT.md](B_GROUP_ASSIGNMENT.md)。E4原成果保留；两类候选、成员交付及组长最终低配技术验收已完成，详见 [E5_SUBMISSION.md](E5_SUBMISSION.md)。资源与方法差异如实记录；E6结果见下方，E7另行开展。

## E6 B组自动构建验证

三人交付已整合，最终服务器57项容器测试、40项脚本测试、自动两轮构建及同镜像ID禁网运行通过。最终报告、候选来源及证据入口见 [E6_SUBMISSION.md](E6_SUBMISSION.md)。默认4 GiB自检失败与显式1.5 GiB适配结果分别保留；A组任务及E7不在本次范围内。

## E7 B组验证与CI

三人交付整合完成，最终服务器65项服务测试、53项脚本测试及六项gate通过；真实CI保护、失败拦截和同PR恢复记录齐全。交付与证据见 [E7_SUBMISSION.md](E7_SUBMISSION.md)。

## E8—E10：EChecker / MDfixer

课程代码位于 `labs/e8e10/`，E4—E7保持原目录；本次B组先完成E8/E9，计划见 [B_GROUP_ASSIGNMENT.md](B_GROUP_ASSIGNMENT.md)。

在自己的Linux服务器克隆根目录设置数字学号身份，执行：

```bash
git config --local user.name 本人学号
python3 run_lab.py build
source ./classroom_helpers.sh
lab_ready
```

按教师B组手册选择分步或一键路线，输出使用新的 `work/` 子目录。个人文档模板在 `labs/e8e10/templates/`；CI的E10参考自检不代替个人E10验收。

组长E8/E9独立实现、服务器结果及待整合项见 [个人报告](docs/students/241051006/e8-e10/个人报告.md)；成员个人交付及组级最终验收另行完成。

## B组E8—E9最终交付

[验收与提交索引](E8_E9_B_SUBMISSION.md)、[最终状态](E8_E9_B_FINAL_STATE.json)。三人实现已整合；服务器30项测试、三风格补丁与原目录保护通过。E10正式验收后续。

## E10—E12：五阶段流水线与真实项目

课程代码位于 `labs/e8e10/`、`labs/e11e12/`，入口为 `run_e11e12.py`（build/prepare/run/serve/test）。B组完成draft→full-check→incremental-check→repair→recheck五阶段的CLI与HTTP实测、固定样例与真实clib项目接入，以及A组当次报告的独立消费。

- B组最终验收：[E10_E12_B_FINAL.md](E10_E12_B_FINAL.md)；准备阶段版本与测试数量：[E10_E12_B_PREPARATION.md](E10_E12_B_PREPARATION.md)
- A组交付：[A_GROUP_E10_E12_SUBMISSION.md](A_GROUP_E10_E12_SUBMISSION.md)
- 个人报告与证据：`docs/students/*/e11-e12/`

## E13—E14：交叉测试、质量门禁与候选发布

课程代码位于 `labs/e13e14/`，模板位于 `labs/e13e14/templates/`。E13为A/B交叉测试与质量门禁，E14为集成候选发布。

- B侧正式窗口交叉记录（C1—C8、四服务全链路、日志扫描、门禁状态）：[交叉记录_20261206晚_正式窗口.md](docs/students/241051006/e13-e14/交叉记录_20261206晚_正式窗口.md)
- 候选发布说明（v0.9-rc 草稿、已知问题、Release Notes）：[候选发布说明.md](docs/students/241051006/e13-e14/候选发布说明.md)
- 缺陷Issue与修复PR（#45/#48/#50）：[缺陷Issue与修复PR.md](docs/students/241051006/e13-e14/缺陷Issue与修复PR.md)
- 双方签收：[正式签收记录_20261206.md](docs/students/241051006/e13-e14/正式签收记录_20261206.md)
- A组交付：[A_GROUP_E13_E14_SUBMISSION.md](A_GROUP_E13_E14_SUBMISSION.md)
- 状态：教师隐藏测试与E13门禁最终判定为PENDING（教师侧）；`v0.9-rc` 标签未创建。

## 期末验收

报告、汇报与提交材料的导航、报告7项章节的证据定位、阶段交付索引与待补清单见 [FINAL_INDEX.md](FINAL_INDEX.md)。
