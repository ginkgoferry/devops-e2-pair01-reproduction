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

## E3：B组组长真实clib接入（2026-10-02）

- 在`feature/e3-verification`继续工作，不合并或代改成员2分支；固定读取成员2提交`bdf5b3888e48b50516dda3ddaaf8df4fb51e5938`。
- AI辅助新增真实clib验证模块及参考Patch：独立复核C0源码缺失依赖与成员宏补丁，在同一项目复现头文件漏重建，再验证Implicit自动依赖、两次头文件增量更新和默认9个二进制构建。
- 在真实clib上验证B-10：无效候选可应用但构建退出2，记录REJECT，恢复Makefile哈希并重新构建、功能验证。
- 更新B-11统一运行入口、环境与证据记录、脚本判据测试、交接说明；新增开发失败日志和最终通过证据`e3/verification/evidence/20261002T134555730811Z/`。
- 本次AI辅助实现与实际运行不写成组长本人手工编码；人工授权与AI执行边界见`AI_USAGE.md`。其他成员贡献由其本人确认。
- B-12只完成当前本人的记录与待办整理。成员1DRAFT、成员2修正版最终验收、组内评审、最终合并版本和ZIP尚未完成；未替A组生成复核结论。本次按代码、运行证据和文档分步提交到`feature/e3-verification`，仅推送该分支，暂不开PR。
