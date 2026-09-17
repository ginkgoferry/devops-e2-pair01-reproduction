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

