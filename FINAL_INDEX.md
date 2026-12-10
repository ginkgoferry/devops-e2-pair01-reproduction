# 期末导航索引（FINAL_INDEX）

本文件是期末验收的唯一入口：把《DevOps期末项目报告与汇报要求_2026秋》的三类材料与报告 7 项章节，映射到本仓库的实际文件、PR、Issue 与 CI 运行。历史阶段文档一律保留，不做删除式整理；被取代的文档在抬头注明去向。

- 集成仓库：https://github.com/ginkgoferry/devops-e2-pair01-reproduction （public，课程要求，保持不变）
- 整理 PR 合并前的 main：`bf6ba1ac178c448ba47656658ec8756a6d743035`（PR #56 合并，五项必需 CI 全绿）；本文件合并后 main 以仓库实际 HEAD 为准
- 仓库任何变更后，最终提交 ZIP 必须重建并重新自校验；ZIP 与其 `.sha256`、`.verification.json` 随交付件存放，不入库。

## 1. 三类提交材料

| 类别 | 位置 | 状态 |
| --- | --- | --- |
| 期末项目报告（电子版，正文建议 6–10 页） | 仓库外，报告定稿后随交付提交 | 待完成（截止 2026-12-20） |
| 项目本体 | 本仓库：源码、README、构建与 CI 配置、可运行成果 | 已具备 |
| 过程证据 | 本仓库 + Git 历史 + Actions 运行 + Issue/PR | 已具备，索引见下 |

## 2. 报告 7 项章节 → 证据定位

| 报告章节 | 主要证据 | 备注 |
| --- | --- | --- |
| 1 项目概述与完成目标 | README.md、BACKLOG.md、B_GROUP_ASSIGNMENT.md、各阶段 `*_SUBMISSION.md` | 2026-12-09 已补跑教师新发三项目（H1–H3）并闭环 Issue #58，E13 门禁通过、进入 `v0.9-rc` 发布 |
| 2 系统设计与核心实现 | INTERFACE.md、task.schema.json、artifact.schema.json、contract-examples.json、ADR.md、labs/e11e12/、labs/e13e14/、docs/students/241051006/e13-e14/ADR.md | 架构图/模块关系图需新画（仓库内目前没有任何图） |
| 3 DevOps 工程实践 | 版本管理与协作：PR #1—#57（其中 #45/#48/#50 为 Issue）、CONTRIBUTIONS.md、B_GROUP_ASSIGNMENT.md；构建与依赖：e4/、e5/、e6/ 与对应 `*_SUBMISSION.md`；测试与质量保障：E3_SUBMISSION.md、E10_E12_B_FINAL.md、docs/students/241051006/e13-e14/followup-20261202/verification.json；持续集成与交付：.github/workflows/ 五项必需检查、docs/students/241051006/e13-e14/候选发布说明.md | 每环节按“方法—解决的问题—证据”写 |
| 4 功能验证与项目结果 | docs/students/241051006/e13-e14/交叉记录_20261206晚_正式窗口.md（C1–C8 与四服务全链路）、候选发布说明.md、evidence-index.json、evidence/ | 代表性用例表（输入/预期/实际/环境）待从现有证据整理 |
| 5 项目问题、迭代与反思 | Issue #45/#48/#50 与 PR #43/#44/#49；docs/students/241051006/e13-e14/缺陷Issue与修复PR.md；各阶段 ADR.md | 选 1–2 个真实问题写现象、定位、措施、验证 |
| 6 团队分工与个人贡献 | B_GROUP_ASSIGNMENT.md、CONTRIBUTIONS.md、docs/students/*/个人报告.md | 成员贡献须本人确认，组长不代填 |
| 7 复现与使用说明 | README.md 各阶段运行命令、labs/e13e14/README.md、labs/e11e12/ 说明 | 鉴权只写配置方式，不提交真实密钥或口令 |

## 3. 阶段交付索引

| 阶段 | 最终/现行文档 | 历史记录（保留，不改写） |
| --- | --- | --- |
| E2 契约 | INTERFACE.md、task.schema.json、artifact.schema.json、contract-examples.json、ADR.md、PAIRING_EXERCISE.md | — |
| E3 测试基线 | E3_SUBMISSION.md、A_GROUP_E3_SUBMISSION.md | — |
| E4 工程环境 | e4/B-draft/README.md、e4/B-draft/LEADER_RECORD.md、A_GROUP_E4_SUBMISSION.md | — |
| E5 复现 | E5_SUBMISSION.md、e5/B-draft/ | — |
| E6 自动构建验证 | E6_SUBMISSION.md | — |
| E7 验证与 CI | E7_SUBMISSION.md、A_GROUP_E7_SUBMISSION.md | 远端 `e7-a-buildchecker` 分支仍保留；其唯一提交已由 PR #56（cherry-pick `075d3dc`，作者 241250087）合入 main |
| E8–E9 | E8_E9_B_SUBMISSION.md、E8_E9_B_FINAL_STATE.json、A_GROUP_E8_E9_SUBMISSION.md | — |
| E10–E12 | E10_E12_B_FINAL.md、A_GROUP_E10_E12_SUBMISSION.md、docs/students/*/e11-e12/ | E10_E12_B_PREPARATION.md（准备阶段版本与测试数量） |
| E13–E14 | A_GROUP_E13_E14_SUBMISSION.md、docs/students/241051006/e13-e14/{交叉记录_20261206晚_正式窗口.md,候选发布说明.md,缺陷Issue与修复PR.md,正式签收记录_20261206.md,个人报告.md,evidence-index.json}、docs/students/241250096/e13-e14/、docs/students/241250099/e13-e14/ | docs/students/241051006/e13-e14/交叉记录_20261206.md（技术环节）、后续整合记录_20261202.md（准备与整合） |

## 4. 缺陷 Issue 与修复 PR

| Issue | 标题 | 状态 | 修复 PR |
| --- | --- | --- | --- |
| #45 | E13准备：四角色healthy但宿主RPC端口不可达 | CLOSED | #43 |
| #48 | E13/E14：长运行操作阻塞角色服务健康检查 | CLOSED | #44 |
| #50 | E13 A云：B原候选固定基础镜像元数据获取阻断C1构建 | CLOSED | 无代码 PR（基础设施阻断：B 交付同 digest 基础镜像 tar + A 侧镜像源适配） |
| #58 | E13 教师新发三项目（H1-jsmn/H2-inih/H3-tiny-aes）：DRAFT镜像缺git/strace导致00-probe阻断 | CLOSED | 修复分支 `fix/e13-upstream-runtime-fallback-20261209`（含单测与三项目复测证据 `evidence/20261209-h1-h3/`） |

按 `labs/e13e14/templates/缺陷Issue与修复PR.md` 整理的完整记录：`docs/students/241051006/e13-e14/缺陷Issue与修复PR.md`。

## 5. 必需 CI

main 分支保护：strict + enforce_admins，五项必需检查（App ID 15368），要求 0 approvals。

| 检查名 | 工作流 |
| --- | --- |
| e7-a-quality-gate | .github/workflows/e7-a-quality-gate.yml |
| e7-b-quality-gate | .github/workflows/e7-quality-gate.yml |
| e8e10-quality-gate | .github/workflows/e8e10.yml |
| e11e12-integration | .github/workflows/e11e12.yml |
| e13e14-integration | .github/workflows/e13e14.yml |

## 6. 待补清单（按责任方）

### B 组可自行完成

- 期末报告正文（封面/目录/附录）与架构图
- 20 分钟汇报材料（演示脚本 + 可运行演示或截图/录屏）
- 代表性功能验证用例表（从现有证据整理，无需重跑）
- 顶层 AI_USAGE.md 的 E13–E14 汇总（本次已补）
- 提交打包；仓库变更后重建 ZIP 并全项自校验

### 已于 2026-12-10 补齐（原“需成员本人补”项）

- 241250099：本人已通过提交 `c473643` 补齐 `docs/students/241250099/e13-e14/个人报告.md`、`AI_USAGE.md` 及 `CONTRIBUTIONS.md` 个人贡献补记（核对 `B_GROUP_ASSIGNMENT.md` 无误）
- 241250096：本人已通过提交 `593b678` 在 `CONTRIBUTIONS.md` 完成 E13–E14 个人贡献及全部个人记录确认

### 已于 2026-12-09 闭环（原“需教师 / 课程验收者”项）

- 教师新发三项目（H1-jsmn、H2-inih、H3-tiny-aes）已在云机实测、闭环 Issue #58 并复测全绿（`evidence/20261209-h1-h3/`）
- E13 门禁已通过（A/B 双方组长线下确认），并将在本次 PR 合并与 5 项必需 CI 全绿后打标发布 `v0.9-rc`
- 非阻断已知问题已登记于 `候选发布说明.md`，随 RC 披露

### 外部待归档 / 知悉

- A 组书面签收凭据（A/B 双方组长已线下确认；正式签收记录_20261206.md 书面截图待补归档）
- A 组 `docs/students/241250087/e13-e14/` 无 AI_USAGE.md（A 组范围，B 不代填）
- 课件门禁第 6 项要求“PR 经审查后合并”，而分支保护要求 0 approvals，PR #43/#44/#49/#56/#57 均无同伴 review 记录；如实记录，不补造审查
