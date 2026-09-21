# 论文依据与契约映射

本文件记录 E2 契约设计参考的四篇论文。论文中的实验结果属于论文原文，不代表本仓库已经完成 E3 实际运行。

## 1. DRAFT

**论文**：Automatic Dockerfile Generation with Large Language Models  
**文件**：`_ICSE_2026__Dockerfile_auto_generation.pdf`

论文中的 DRAFT 通过多轮生成、构建反馈和修补，逐步得到可执行的 Dockerfile。对应到本仓库：

- `DRAFT.input.max_iterations`：限制迭代次数；
- `DRAFT.input.timeout_seconds`：限制单次任务时间；
- `DRAFT.output.iteration_log_uri`：交接每轮日志；
- `DRAFT.output.dockerfile_uri` 和 `image_uri`：交接构建环境；
- `DRAFT.output.verification`：记录最终验证是否通过。

E2 只约定这些字段和交接规则，不声明 DRAFT 已经真实生成镜像。

## 2. BuildChecker

**论文**：Detecting Build Dependency Errors by Dynamic Analysis of Build Execution against Declaration  
**文件**：`_TSE__BuildChecker.pdf`

论文将构建执行中的实际依赖与构建脚本中的声明依赖进行比较，识别 Missing Dependencies 和 Redundant Dependencies。对应到本仓库：

- `FULL_CHECK.output.actual_graph_uri`：实际依赖图；
- `FULL_CHECK.output.declared_graph_uri`：声明依赖图；
- `FULL_CHECK.output.findings[].type`：区分 `MISSING` 和 `REDUNDANT`；
- 每条 finding 携带 commit、`configuration_id` 和证据 URI，保证结果可追溯。

## 3. EChecker

**论文**：Detecting Build Dependency Errors in Incremental Builds  
**文件**：`_ISSTA_2024__Detecting_Build_Dependency_Error.pdf`

论文关注使用历史信息和提交变化降低全量构建成本。对应到本仓库：

- `INCREMENTAL_CHECK.input.base_commit`：标识增量起点；
- `INCREMENTAL_CHECK.input.baseline`：提供与起点提交匹配的历史实际图；
- `updated_actual_graph_uri`：保存本次更新后的实际图；
- `added_findings` 与 `resolved_finding_ids`：记录差异，而不是重复返回 C0 的结果。

因此，缺少 baseline、baseline 提交不匹配或配置不匹配时，任务必须被拒绝。

## 4. MDFixer

**论文**：Automatic Fixing of Missing Dependency Errors  
**文件**：`_ASE_2025__Auto_fix_missing_dependency_errors.pdf`

论文强调识别 Makefile 的声明风格，并按原有风格生成补丁。对应到本仓库：

- REPAIR 只接受 `type=MISSING` 且 `review_status=CONFIRMED`；
- `repairOutput.declaration_style` 记录修复采用的声明风格；
- `patch_uri` 和 `repair_report_uri` 交接补丁及说明；
- 构建、测试和 A 组独立复检分别记录，避免把生成补丁等同于修复成功。

## 设计边界

四篇论文用于支持 E2 的任务划分和字段设计。E2 样例是契约样例，不是论文实验复现结果；真实构建、检测、修复和复检结果需要在 E3 中附带日志与 Artifact。
