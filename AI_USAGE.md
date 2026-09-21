# AI_USAGE

| 项目 | 记录 |
|---|---|
| 使用角色 | B组 |
| 工具 | OpenAI Codex desktop agent；底层精确模型未向会话暴露 |
| 任务 | 阅读E2课件和四篇论文，生成接口契约、Schema、样例、ADR和Backlog |
| 提示摘要 | 按PPT完成A/B协作材料，只保留课程要求，不写个人姓名 |
| AI建议 | 使用异步Job、Artifact URI、统一错误语义；选择clibs/clib及C0/C1/C2 |
| 人工采纳 | 采纳上述接口结构、项目、commit和验收责任 |
| 人工修改 | 删除个人姓名；将39个工程化文件精简为PPT要求的核心文件；暂不commit |
| 人工拒绝 | 不把契约样例描述为真实工具运行结果；不创建GitHub远端 |
| 验证 | JSON Schema验证有效样例；确认无效任务类型、缺baseline和RD修复请求被拒绝 |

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
| 人工拒绝 | 不提前把E2-09标记为DONE；不把JSON样例写成真实工具输出 |
| 验证 | 运行`validate.py`检查有效请求/响应、输出必填字段、非法任务、缺baseline、RD修复请求和版本不匹配 |

