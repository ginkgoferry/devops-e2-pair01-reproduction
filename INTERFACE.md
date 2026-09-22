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

四类创建接口分别为：

- `POST /v1/dockerfile-jobs`：创建`DRAFT`任务；
- `POST /v1/full-check-jobs`：创建`FULL_CHECK`任务；
- `POST /v1/incremental-check-jobs`：创建`INCREMENTAL_CHECK`任务；
- `POST /v1/repair-jobs`：创建`REPAIR`任务；
- `GET /v1/jobs/{job_id}`：查询统一Job状态。

## DRAFT：B组发送

输入：仓库、完整commit、`configuration_id`、构建命令、验证命令、迭代和时间限制。

输出：Dockerfile引用、OCI镜像引用、每轮日志、修改和选择理由、最终构建与验证结果。

A组检查：commit和配置匹配，构建命令明确，`./clib -V`成功。

## FULL_CHECK：A组发送

输入：固定仓库和commit、DRAFT镜像、`configuration_id`、clean build命令、项目根目录。

输出：实际依赖图、声明依赖图、MD/RD报告、文件和声明位置证据。每条finding必须记录完整commit、`configuration_id`和证据URI。

图统一为JSON `nodes`/`edges`，项目文件使用仓库相对路径，外部文件标记`external=true`。

## INCREMENTAL_CHECK：A组内部并向B组输出

输入：`base_commit`、新commit、DRAFT镜像、项目根目录、历史实际图、`configuration_id`和构建命令。

输出：更新后的实际图、当前findings、新增findings和消除finding ID。C1输出的更新图作为C2的baseline，不能一直复用C0图。

缺少baseline、baseline commit不匹配或配置不匹配时拒绝任务。BuildChecker到EChecker的格式转换由A组负责。

## REPAIR：A组发送，B组处理

输入：当前仓库和commit、确认后的MD报告、Makefile、环境、构建和验证命令。

检测报告允许`MISSING`和`REDUNDANT`；MDFixer只接受：

- `type=MISSING`
- `review_status=CONFIRMED`
- finding commit与源码commit一致

输出：Patch、声明风格、修复说明、构建测试结果和重检结果。RD不进入MDFixer。

## Artifact

大文件通过引用交接：

```text
artifact://pair01/{job_id}/{file}
```

E2中该URI映射到双方共享目录；镜像使用`oci://local/clib:c0`，不内嵌到JSON。E3开始前，双方还需把“共享目录”落实为同一仓库目录、对象存储或下载接口之一。

当前可读取样例：`artifact://pair01/artifacts/full-c0/actual.json`映射为本目录的`artifacts/full-c0/actual.json`。全量检测的实际图、声明图、错误报告和两条finding证据均使用`artifact.schema.json`校验，并明确标记为契约样例。

Artifact 元数据至少包含：

```json
{
  "artifact_id": "graph-001",
  "type": "ACTUAL_GRAPH",
  "uri": "artifact://pair01/full-c0/actual.json",
  "media_type": "application/json",
  "producer_job_id": "job-full-c0",
  "commit": "29b81162e796c6efa45d2ad42db8b191a04f771f",
  "configuration_id": "ubuntu22.04-gcc-make-default"
}
```

接收方先校验 URI 可读，再校验 producer job、commit 和配置是否与当前任务一致。E2 不要求实现真实下载服务。

## 环境交接检查

B组交付Dockerfile或镜像引用、完整commit、`configuration_id`、项目根目录、clean/build/verify命令和日志。A组在运行检测前检查这些信息是否一致。

BuildChecker和EChecker需要跟踪构建进程与文件操作。E3联调时，双方应确认容器具备检测工具要求的跟踪权限；如果需要`SYS_PTRACE`或其他安全选项，应写入环境运行说明。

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

B组负责生成可构建环境、修复后的构建和测试；A组在BuildChecker/EChecker中执行全量或增量构建监控，并负责Patch独立复检；双方共同决定：

- `ACCEPT`：构建、测试、复检全部通过
- `REVISE`：方向正确但需要修改
- `REJECT`：原错误未消失或引入新问题
- `INCONCLUSIVE`：环境或工具未正常完成，证据不足

本目录中的结果均为契约样例，不得描述为真实工具运行结果。真实结论必须附带E3日志和Artifact。
