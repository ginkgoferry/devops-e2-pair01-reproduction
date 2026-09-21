# E2 / E3 Backlog

| ID | 任务 | 责任组 | 产物 | 验收条件 | 状态 |
|---|---|---|---|---|---|
| E2-01 | 统一任务模型 | A/B共同 | `task.schema.json` | 四类任务可表达 | DONE |
| E2-02 | 定义DRAFT契约 | B组 | DRAFT请求/响应样例 | 缺验证命令被拒绝 | DONE |
| E2-03 | 定义全量检测契约 | A组 | FULL_CHECK输入、输出、图、MD/RD及证据样例 | 输出与Artifact均受Schema约束，引用可读取，成功结果可包含MD/RD | DONE |
| E2-04 | 定义增量检测契约 | A组 | INCREMENTAL_CHECK输入、输出及基线检查 | 缺baseline或基线不匹配被拒绝 | DONE |
| E2-05 | 定义修复契约 | B组 | REPAIR样例 | 只接受CONFIRMED MISSING | DONE |
| E2-06 | 定义Artifact和错误码 | A/B共同 | `INTERFACE.md`、样例 | 另一组能解释读取方式 | DONE |
| E2-07 | 记录架构决策 | A/B共同 | `ADR.md` | 包含选择、替代方案和代价 | DONE |
| E2-08 | 记录AI使用 | B组 | `AI_USAGE.md` | 有AI建议、人工判断和验证 | DONE |
| E2-09 | 配对课堂演练 | A/B共同 | 双方口头解释同一请求/响应 | 完成三轮交换 | DONE |
| E2-10 | A组契约复核 | A组 | Schema、样例、校验脚本和复核记录 | PR通过校验并由B组确认 | DONE |
| E3-B01 | DRAFT真实运行 | B组 | Dockerfile、镜像、日志 | 构建和验证通过 | TODO |
| E3-A01 | C0全量检测 | A组 | 实际图、声明图、MD/RD | commit和配置匹配 | TODO |
| E3-A02 | C0→C1→C2增量检测 | A组 | 更新图和错误变化 | 基线可追溯 | TODO |
| E3-B02 | MDFixer真实修复 | B组 | Patch和修复报告 | 构建、测试和A组复检通过 | TODO |
