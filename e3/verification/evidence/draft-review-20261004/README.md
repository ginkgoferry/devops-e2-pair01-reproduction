# 成员1首次独立交叉复跑（历史记录）

固定成员提交：`b37b292896abea728f2f4a096e6bd4683f20e77f`。使用临时源码副本在Mac Docker Desktop执行`linux/amd64`构建，未执行Windows PowerShell脚本。

- `review-evidence/`：失败候选在基础镜像元数据阶段网络超时；参考候选已编译并输出版本，但导出阶段被本次复核主动中断。该轮不作为通过证据。
- `review-evidence-rerun/`：第二轮完整通过；缺make失败、成功构建、容器输出2.8.5和退出0、源码C0和可执行文件均验证。
- `review-runner.py`：最终修订的复跑脚本快照，新增实时日志输出；并非首次运行时脚本逐字节快照。两个日志目录保留原始结果。

成员最终提交`737d09a366d0fc2e6a3010b0fe59f08ef89a1c8a`仅调整文档、预期和Windows脚本等，Dockerfile未变化。最终整合版本另通过`verify_draft.py`运行，不能把本目录改标为最终提交的实测。
