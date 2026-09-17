# A/B组贡献

| 组别 | 负责内容 | E2产物 | E3工作 |
|---|---|---|---|
| A组 | BuildChecker、EChecker及检测侧接口 | FULL_CHECK和INCREMENTAL_CHECK契约、图和错误报告格式 | 全量检测、增量检测、Patch复检 |
| B组 | DRAFT、MDFixer及环境和修复侧接口 | DRAFT和REPAIR契约、环境与修复产物格式 | 生成环境、修复MD、构建测试 |
| A/B共同 | 公共任务模型和架构决策 | Schema、错误码、ADR、Backlog | 联调并决定是否接受Patch |

## 当前可追溯记录

- B组初始提交：建立E2契约、Schema、样例、ADR和Backlog草稿。
- A组审核分支：补充FULL_CHECK和INCREMENTAL_CHECK输出约束，区分检测侧MD/RD与修复侧MD，增加版本一致性校验、环境交接说明及E2-09记录模板。

各组通过自己的分支和PR提交，不在文档中把契约样例描述为真实工具结果。PR合并后补充提交SHA、作者和验证结果；E3阶段继续记录工具运行日志和Artifact。

