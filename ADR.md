# ADR：E2接口设计决策

- 状态：Proposed，待A/B完成E2-09后共同确认
- 参与角色：A组、B组
- 日期：2026-09-16

## Context

四个工具执行时间可能较长，产物格式不同，图和日志可能较大。A组和B组需要在真实联调前约定任务状态、交接文件和失败处理。

## Decision

1. 使用统一异步Job，POST返回202，GET查询状态。
2. 使用`trace_id`串联DRAFT、全量检测、增量检测、修复和复检。
3. 大文件通过Artifact URI交接，不内嵌到响应。
4. E2契约样例暂用`clibs/clib`及C0、C1、C2；E3前验证三个commit的顺序、可构建性和预期错误变化。
5. BuildChecker和EChecker之间的图转换由A组负责。
6. MDFixer只消费确认后的MD，不处理RD。
7. B组负责构建测试，A组负责独立复检。
8. 检测发现与工具执行错误分开表示。
9. FULL_CHECK输出允许`MISSING`和`REDUNDANT`；REPAIR只接受`CONFIRMED MISSING`。
10. Schema约束四类成功输出；校验脚本额外检查baseline、finding与任务之间的commit和配置一致性。

## Alternatives

- 同步HTTP：实现简单，但容易超时，无法表达排队和后台状态。
- 响应内嵌所有产物：小样例方便，但不适合镜像、大图和完整日志。
- 四个服务各自定义模型：自由度高，但A/B需要维护四套状态和错误语义。
- 人工构造项目：更稳定，但与论文真实项目的一致性较弱。

## Consequences

- 双方需要遵守相同Schema和Artifact读取规则。
- A组需要实现或提供图格式转换。
- 所有任务必须携带完整commit和`configuration_id`。
- Schema破坏性修改需要同步更新样例和校验脚本。
- E2-09未确认前，相关Backlog保持`REVIEW`或`TODO`，不得提前标记完成。

## Verification

- 四类有效请求与响应通过Schema。
- `job_type=ABC`被拒绝。
- INCREMENTAL_CHECK缺少baseline被拒绝。
- REPAIR输入REDUNDANT被拒绝。
- FULL_CHECK检测到MD时仍可返回`SUCCEEDED`。
- FULL_CHECK结果缺少实际图等必填Artifact时被拒绝。
- baseline commit或finding commit与任务版本不匹配时被拒绝。

