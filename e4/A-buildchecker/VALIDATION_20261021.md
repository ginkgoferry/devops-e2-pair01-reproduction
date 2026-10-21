# A组 E4 容器验证记录（2026-10-21）

## 版本与范围

基于远端A组分支 `codex/e4-a-buildchecker` 的 `20094d6`，补强源码后在Ubuntu WSL的Linux文件系统中创建新克隆进行验证。每轮 `source.json` 保存完整基准SHA及未提交输入的SHA256。后续文档更新不作为新的容器行为验证。

验证范围为本机Docker，命令为：

```sh
cd e4/A-buildchecker
make DOCTOR_FLAGS=--local-validation STUDENT_ID=local-e4 all
```

`LOCAL_ONLY` 和 `PASS_LOCAL` 专用于记录本机技术验证。`local-e4` 不是学号；未将本机执行记录写成课程服务器、实名成员或第二名组员的独立复跑。

## 补强内容与判断依据

| 问题 | 处理 |
|---|---|
| root宿主机原来的UID映射会让冒烟以root执行 | root宿主机映射到10001，其他环境沿用宿主机非root UID；服务默认用户继续为app |
| 有Compose声明不代表限制已生效 | 读取实际cgroup、UID、网络接口、no-new-privileges及ptrace能力边界，保存runtime-policy.json |
| 暂存区内容可能与工作文件不同 | 额外扫描git diff --cached，避免工作文件已清理但暂存区仍有泄露 |
| work/被忽略后日志不在普通源码扫描范围 | 明确扫描本次证据目录，增加日志负例测试 |
| 构建可能因网络问题长期阻塞 | 构建阶段增加可配置超时，保留原始构建日志 |
| 证据需要完整性与结论 | 完整流程结束后输出summary.json与sha256.json；比较脚本逐项核对两份证据 |

## 已知失败与修正

- 首次环境准备发现WSL的linux-libc-dev安装损坏；修复该包后安装Docker Engine、Compose和buildx。
- Windows挂载目录中的Linux Git扫描耗时较长；正式技术复验放在Linux文件系统的新克隆中进行。
- 首轮所有服务步骤通过后，新增运行检查错误地要求非root进程的有效SYS_PTRACE位必须存在。实际有效集为空，但能力边界允许ptrace且自身子进程跟踪成功，修正检查后再整体复跑。失败输出摘录保留在交付证据说明中；早期临时目录被WSL清理，因此最终验证改用持久目录并立即复制原始日志。

## 正式验收待办

- 在课程服务器设置本仓库学号身份，以普通make all执行。
- 另一名A组成员从同一代码输入独立克隆运行，填写RERUN_RECORD.md并对照结果。
- B组仅按README执行互查，回填CROSS_CHECK.md。

原始work/不提交Git，随本次验证压缩包交付；所用版本和补丁摘要以其中source.json及input记录为准。历史Windows验证记录保留在LOCAL_VALIDATION.md。
