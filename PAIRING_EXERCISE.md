# E2-09 配对接口演练

- 状态：PENDING
- 日期：待填写
- A组确认人：待填写
- B组确认人：待填写

只有双方完成下面三轮解释并确认后，才能将状态改为`DONE`，并同步更新`BACKLOG.md`。

## 第一轮：环境交接

B组用`contract-examples.json`中的DRAFT成功响应说明以下产物：

- 完整仓库commit和`configuration_id`
- Dockerfile URI和镜像URI
- 项目根目录、clean/build/verify命令
- 迭代日志及最终验证结果

A组说明接收检查：commit和配置一致、Artifact可读、命令明确、镜像具备检测所需的构建及进程跟踪能力。

记录：待双方演练后填写。

## 第二轮：检测与修复交接

A组用FULL_CHECK成功响应说明MD/RD的共同字段，并选取`MD-CLIB-001`组成REPAIR请求。

B组说明接收检查：只接受`CONFIRMED MISSING`，finding、仓库和环境的commit及配置必须一致；完成后返回Patch、修复报告、声明风格、构建和测试结果，等待A组复检。

记录：待双方演练后填写。

## 第三轮：失败输入

双方解释以下失败样例：

1. INCREMENTAL_CHECK缺少baseline，使用`BASELINE_2001`拒绝。
2. baseline commit与`base_commit`不一致，使用`BASELINE_2002`拒绝。
3. REPAIR收到`REDUNDANT`，使用`REPAIR_6001`拒绝。

这些属于请求或执行错误，不得记录为正常MD/RD finding。

记录：待双方演练后填写。

## 双方结论

待填写。建议至少确认：候选项目和commit、环境交付内容、Artifact实际读取方式、Patch交付方式、双方负责人。
