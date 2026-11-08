# E5 成员2 AI使用记录

| 项目 | 记录 |
|---|---|
| 角色 | B组成员2，学号241250096 |
| 工具 | OpenAI Codex coding agent；尝试使用本机豆包桌面客户端发送独立模型对话 |
| 代码与材料输入 | E5 PPTX讲稿、远端共同起点、真实 `build-retry.log`、项目 README、固定 Dockerfile 和课程模板 |
| 已完成的AI辅助 | 阅读并提取PPT任务；核对E5共同起点；上传服务器执行低配doctor和初始失败采集；生成上下文提示；在用户授权后自生成三份候选 Dockerfile；计算哈希并执行 R1-R3 只读评审；整理报告和证据索引 |
| 模型候选状态 | 用户明确授权后由 Codex 自生成3个候选；完整自生成文本保存在 `context-candidates/model-response-codex-self-generated.txt`。这不是外部模型响应，也不是3个独立模型会话 |
| 人工判断 | R2无多数一致；选1是人工工程判断，候选1未字面命中 make，候选2、3命中；未执行R4，属于待复核的流程偏差。选择草案1，因为它直接安装 `build-essential` 并切换到可达 Debian 镜像，保留项目指令；选择记录见 `context-selection.json` |
| 验证结果 | 初始失败、候选构建和同镜像隔离运行均有真实服务器证据；构建退出0，运行退出0，stdout为 `hello E3` |
| 环境修正 | 第一次构建因 `deb.debian.org` 下载阻塞而中止；保留原始日志。候选1在不改变 FROM digest 和项目输入的前提下加入清华 Debian 镜像源，第二次构建通过 |

AI没有声称论文结果，没有把组长预演或教师回放写成成员2生成，也没有修改E4既有成果。自生成候选的来源和用户授权已单独记录。

2026年10月29日，Codex按用户反馈只读复核服务器证据，补充候选对比、首次超时退出124及修订哈希，统一r2成功路径；将本地参考SHA与服务器实际HEAD、复制文件快照分开记录。未重新生成候选或执行模型裁决，未改写原始work证据。

# E7 成员2 AI使用记录（2026-11-07）

| 项目 | 记录 |
|---|---|
| 工具 | Claude Code（Anthropic，本机 CLI） |
| 角色 | B组成员2，学号241250096，负责 B-06/B-07、个人 B-02/B-12 |
| 代码与材料输入 | E7 任务分工、`run_e7_b_gate.py`/`autobuild.py`/`e7_b_oracle.py`/`verify_e7_b_evidence.py`、E6 报告与候选来源、服务器 `s241250096@117.78.5.76` 上的既有 work 证据 |
| 已完成的AI辅助 | 阅读任务与代码，定位 B-01 fixture 路径阻塞（`fixtures/draft`→`fixtures/e6-draft`）；新增 `test_fault_injection_boundaries.py` 5 项边界测试；rsync 同步代码、重建镜像、跑完整 gate 与离线校验；整理报告/验收表/候选来源 |
| 模型候选状态 | 未生成任何模型候选；候选沿用 E6 成员1 正式候选（sha256 `76b94594…`），不重新生成模型回复 |
| 人工判断 | 新增测试与报告由 Claude Code 起草，成员2 复核后确认；fixture 路径修复属于组长 B-01，成员2 未自行改动公共 gate 脚本，改为先 pull 组长已合并的 B-01 修复 |
| 验证结果 | 完整 gate 六行全部 passed=true（build-failed FAILED/1、runtime-timeout TIMED_OUT/1），离线校验 `passed=true`，服务测试 64 passed；均为服务器真实 Docker 运行证据 |

AI 未声称论文结果，未把组长预演/CI/保护/恢复写成成员2 个人操作，未改写他人 work 证据。成员2 只交付 B-06/B-07 场景与个人测试/报告，公共 gate、CI 与 main 保护由组长负责。
