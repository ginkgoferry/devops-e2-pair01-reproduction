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
