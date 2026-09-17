# 四服务接口与交接

## 统一任务模型

公共字段：`schema_version`、`job_id`、`trace_id`、`job_type`、`status`、`input`、`output`、`error`。

任务类型：

- `DRAFT`
- `FULL_CHECK`
- `INCREMENTAL_CHECK`
- `REPAIR`

状态：`QUEUED`、`RUNNING`、`SUCCEEDED`、`FAILED`、`TIMED_OUT`、`CANCELLED`。

创建任务采用异步模式：POST接受任务后返回202和`job_id`，客户端通过`GET /v1/jobs/{job_id}`查询。

## DRAFT：B组发送

输入：仓库、完整commit、`configuration_id`、构建命令、验证命令、迭代和时间限制。

输出：Dockerfile引用、OCI镜像引用、每轮日志、修改和选择理由、最终构建与验证结果。

A组检查：commit和配置匹配，构建命令明确，`./clib -V`成功。

## FULL_CHECK：A组发送

输入：固定仓库和commit、DRAFT环境、clean build命令、项目根目录。

输出：实际依赖图、声明依赖图、MD/RD报告、文件和声明位置证据。

图统一为JSON `nodes`/`edges`，项目文件使用仓库相对路径，外部文件标记`external=true`。

## INCREMENTAL_CHECK：A组内部并向B组输出

输入：`base_commit`、新commit、历史实际图、`configuration_id`和构建命令。

输出：更新后的实际图、当前findings、新增findings和消除findings。

缺少baseline、baseline commit不匹配或配置不匹配时拒绝任务。BuildChecker到EChecker的格式转换由A组负责。

## REPAIR：A组发送，B组处理

输入：当前仓库和commit、确认后的MD报告、Makefile、环境、构建和验证命令。

MDFixer只接受：

- `type=MISSING`
- `review_status=CONFIRMED`
- finding commit与源码commit一致

输出：Patch、声明风格、修复说明、构建测试结果和重检结果。RD不进入MDFixer。

## Artifact

大文件通过引用交接：

```text
artifact://pair01/{job_id}/{file}
```

E2中该URI映射到双方共享目录；镜像使用`oci://local/clib:c0`，不内嵌到JSON。

当前可读取样例：`artifact://pair01/contract-examples.json`映射为本目录的`contract-examples.json`。

## 检测发现和执行错误

- `MISSING`、`REDUNDANT`是正常分析结果，写入`findings`，Job仍可为`SUCCEEDED`。
- 工具未完成才写入`job.error`。

| 错误码 | 含义 |
|---|---|
| `VALIDATION_1001` | 请求不符合Schema |
| `BASELINE_2001` | 缺少历史图 |
| `BASELINE_2002` | baseline commit不匹配 |
| `CONFIG_2003` | 构建配置不匹配 |
| `ARTIFACT_2004` | 产物不可读 |
| `ENV_3002` | 环境或镜像构建失败 |
| `EXEC_4002` | 执行超时 |
| `ANALYSIS_5001` | 分析器失败 |
| `REPAIR_6001` | REPAIR收到非MD报告 |
| `VERIFY_7001` | Patch验证失败 |

## 验收

B组负责clean build、incremental build和测试；A组负责重新检测；双方共同决定：

- `ACCEPT`：构建、测试、复检全部通过
- `REVISE`：方向正确但需要修改
- `REJECT`：原错误未消失或引入新问题
- `INCONCLUSIVE`：环境或工具未正常完成，证据不足
