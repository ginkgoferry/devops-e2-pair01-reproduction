# A组 E3 提交索引

本次交付：PPT A组 MD/RD 与增量历史测试基线。入口为 e3/a-baselines/README.md。B组既有材料和历史结论保留在 E3_SUBMISSION.md。

| PPT要求 | 交付 |
|---|---|
| 一个MD、一个RD及依据 | fixtures/md-rd-initial、md-rd-oracle.json、expected-graphs.json |
| 声明正确的初始C0、配置 | C0源码快照、environment.json、真实tag及commits.json |
| C1新增include | feature.h缺失边，新增include提交diff、12/13行为对照 |
| C2只改编译命令 | C1/C2仅Makefile变化，命令快照，增量12/clean19 |
| 真实SHA、预期报告 | commits.json、history.bundle、history-oracle.json |
| 实际命令与输出 | commands.json、62条编号日志、18项observations断言 |
| Linux跟踪 | trace.log.*、trace-header-access.json、make -pn输出 |
| 环境、贡献、AI记录 | README、environment.json、根目录CONTRIBUTIONS与AI_USAGE |
| 失败和限制 | 第一轮无strace；临时strace最初缺libunwind，补齐后最终通过；未执行真实检测器 |

最终证据目录：e3/a-baselines/evidence/20261011T101819667460Z/。18项通过，62条命令。C0/C1/C2来自课件允许的小项目，和E2上游clib提交编号独立。系统头文件不纳入人工答案；原始系统调用不等于完整实际依赖图。后续E5/E8/E10接入真实工具，E12跨组联调。

用户以A组身份授权，Codex辅助编写与执行，不虚构个人手工工作或其他成员贡献。提交包同时保留B组材料，A组入口以本索引为准。
