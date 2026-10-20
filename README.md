# A01 / B01 E2契约与E3测试基线

本仓库保存E2接口设计及A、B两组的E3测试基线。A组负责 BuildChecker 和 EChecker，B组负责 DRAFT 和 MDFixer。E2只定义任务模型、接口、样例和设计记录，不要求部署API，也不把样例当作真实工具结果。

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

## 验证

```bash
python3 -m pip install -r requirements.txt
python3 validate.py
```

预期结果：四类请求和响应通过；未知任务类型、缺少baseline、REPAIR输入RD均被拒绝；检测到MD仍是`SUCCEEDED`；BuildChecker的图、报告与证据Artifact可读取且跨文件一致。

## 当前状态

- B组已提交E2契约初稿，A组已通过PR #1完成检测侧契约复核。
- FULL_CHECK输入输出已连接到可读取的实际图、声明图、MD/RD报告和证据样例；INCREMENTAL_CHECK及REPAIR边界已有可校验样例。
- E2-09三轮接口交换已经完成，结论记录在`PAIRING_EXERCISE.md`。
- B组E3参考测试基线已完成：DRAFT失败／成功环境样本、固定MD及参考修复、Implicit扩展、拒绝与恢复；自动工具实现属于后续实验。
- A组E3测试基线已新增到 `e3/a-baselines/`：MD/RD、真实C0/C1/C2、Linux运行与跟踪；E2图与报告仍为契约样例，不作为E3实测。

## 可追溯记录

- Private研究仓库：`https://github.com/ginkgoferry/devops-e2-pair01-reproduction`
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

B组环境位于 `e4/B-draft/`；进入该目录后按README操作。三人成果已整合，成员1、成员2在完整SHA `69adec66d8697adeb66686c8e7229bb4936a4ce6` 上分别执行 `make MIN_MEM_GIB=1.5 all`，构建、15项单测、冒烟及扫描通过，工具版本和结果对照一致；三人假Key检查完成。默认资源门槛仍为3.5 GiB，仅显式适配教师分配的标称2 GB服务器，实际可见1.7 GiB。B组内部收尾完成，外组README重跑和低配验收确认仍待反馈；不宣称原资源配置验收通过。分工见 [B_GROUP_ASSIGNMENT.md](B_GROUP_ASSIGNMENT.md)，复跑说明见 [e4/B-draft/README.md](e4/B-draft/README.md)，三人贡献及证据索引见 [LEADER_RECORD.md](e4/B-draft/LEADER_RECORD.md)。A/B既有E2/E3成果保留，未代填A组E4状态。
