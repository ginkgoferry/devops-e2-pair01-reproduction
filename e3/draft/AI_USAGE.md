# E3 成员1 AI 使用记录

| 项目 | 记录 |
|---|---|
| 使用角色 | B组成员1，DRAFT负责人 |
| 工具 | OpenAI Codex desktop agent |
| 任务范围 | B-01～B-05 |
| AI协助内容 | 阅读 E3 PPT、检查 E2 项目、生成最小 Make 项目、编写 Dockerfile 和复跑脚本 |
| 人工判断 | 选择 Tiny Greeting 作为最小 DRAFT 测试项目，确定 `make`、`./hello`、预期输出和退出码 |
| 人工验证 | 检查 Dockerfile 内容，实际运行失败构建、成功构建和容器功能验证 |
| 失败处理 | 首次成功 Dockerfile 的 COPY 路径错误，依据真实日志修正为 `./src/main.c` 后重新运行 |
| 网络问题 | Clash Verge 代理初始无法访问 Docker Hub，调整代理后重新拉取 `ubuntu:22.04` |
| 验证结论 | 失败构建返回预期错误；参考镜像构建和容器功能验证均通过 |

AI 生成的文件和建议均经过人工检查，Docker 日志、退出码、镜像 ID 和容器输出均来自实际命令执行。
