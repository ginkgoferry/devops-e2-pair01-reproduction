# E2-09 配对接口演练

- 状态：DONE
- 日期：2026-09-21
- A组确认人：GuKongZhiMeng
- B组确认人：ginkgoferry

只有双方完成下面三轮解释并确认后，才能将状态改为`DONE`，并同步更新`BACKLOG.md`。

## 第一轮：环境交接

B组用`contract-examples.json`中的DRAFT成功响应说明以下产物：

- 完整仓库commit和`configuration_id`
- Dockerfile URI和镜像URI
- 项目根目录、clean/build/verify命令
- 迭代日志及最终验证结果

A组说明接收检查：commit和配置一致、Artifact可读、命令明确、镜像具备检测所需的构建及进程跟踪能力。

记录：B组说明DRAFT交付包含固定commit、配置、Dockerfile或镜像、构建与验证命令及日志；A组确认会在版本和配置一致、Artifact可读、命令明确且环境满足检测权限后启动FULL_CHECK。

## 第二轮：检测与修复交接

A组用FULL_CHECK成功响应说明MD/RD的共同字段，并选取`MD-CLIB-001`组成REPAIR请求。

B组说明接收检查：只接受`CONFIRMED MISSING`，finding、仓库和环境的commit及配置必须一致；完成后返回Patch、修复报告、声明风格、构建和测试结果，等待A组复检。

记录：A组说明FULL_CHECK同时报告MD和RD，并只将`CONFIRMED MISSING`组成REPAIR请求；B组确认会核对版本和配置，返回Patch、修复报告及构建测试结果，再由A组独立复检。

## 第三轮：失败输入

双方解释以下失败样例：

1. INCREMENTAL_CHECK缺少baseline，使用`BASELINE_2001`拒绝。
2. baseline commit与`base_commit`不一致，使用`BASELINE_2002`拒绝。
3. REPAIR收到`REDUNDANT`，使用`REPAIR_6001`拒绝。

这些属于请求或执行错误，不得记录为正常MD/RD finding。

记录：双方确认缺少baseline使用`BASELINE_2001`，baseline commit不匹配使用`BASELINE_2002`，REPAIR收到RD使用`REPAIR_6001`，且这些错误不作为正常finding记录。

## 双方结论

双方能够解释同一份DRAFT、FULL_CHECK、INCREMENTAL_CHECK和REPAIR请求/响应，并确认环境先由B组交付、检测报告由A组交付、Patch由B组返回、最终复检由A组完成。E2使用仓库内契约样例演练；E3实际Artifact位置和运行参数在真实联调时记录。
