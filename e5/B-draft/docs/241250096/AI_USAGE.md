# E5 成员2 AI使用记录

| 项目 | 记录 |
|---|---|
| 角色 | B组成员2，学号241250096 |
| 工具 | OpenAI Codex coding agent；尝试使用本机豆包桌面客户端发送独立模型对话 |
| 代码与材料输入 | E5 PPTX讲稿、远端共同起点、真实 `build-retry.log`、项目 README、固定 Dockerfile 和课程模板 |
| 已完成的AI辅助 | 阅读并提取PPT任务；核对E5共同起点；上传服务器执行低配doctor和初始失败采集；生成上下文提示；在用户授权后自生成三份候选 Dockerfile；计算哈希并执行 R1-R3 只读评审；整理报告和证据索引 |
| 模型候选状态 | 用户明确授权后由 Codex 自生成3个候选；完整自生成文本保存在 `context-candidates/model-response-codex-self-generated.txt`。这不是外部模型响应，也不是3个独立模型会话 |
| 人工判断 | R2无多数一致，R4未触发；选择草案1，因为它直接安装 `build-essential` 并切换到可达 Debian 镜像，保留项目指令；选择记录见 `context-selection.json` |
| 验证结果 | 初始失败、候选构建和同镜像隔离运行均有真实服务器证据；构建退出0，运行退出0，stdout为 `hello E3` |
| 环境修正 | 第一次构建因 `deb.debian.org` 下载阻塞而中止；保留原始日志。候选1在不改变 FROM digest 和项目输入的前提下加入清华 Debian 镜像源，第二次构建通过 |

AI没有声称论文结果，没有把组长预演或教师回放写成成员2生成，也没有修改E4既有成果。自生成候选的来源和用户授权已单独记录。
