# E5组长准备记录

负责人：B组组长241051006。日期：2026年10月28日。

- 实测代码SHA：`e899a9d5ad3ce4ffde4f2f110f4c5ac5a02f1189`。后续文档与合并提交另记，不冒充实测代码SHA。
- 服务器克隆：`/home/s241051006/241051006/e5-preparation-20261028`。
- 最终证据：上述克隆的 `e5/B-draft/work/leader-preparation-final-20261028/`。
- 首次完整下载构建及Docker Hub超时记录：同级 `leader-preparation-20261028/`，代码为准备初版49d5e9d。
- 本地备份：`Reproduction/server-access/preparation-evidence/e5-preparation-20261028/`。
- 最终服务镜像：`course1027-draft:241051006`；ID为 `sha256:1bd3bf6df9b6ca5906257efb17e1776777b0b9e2578c8ee5f055a77cb8e5c1d3`。

| 检查 | 实际结果 | 最终证据目录内的位置 |
|---|---|---|
| 默认环境自检 | 退出1，真实可见内存1.7 GiB低于默认4 GiB | doctor-default/env.json |
| 显式低配自检 | `--min-mem-gib 1.5`退出0，记录adapted=true | doctor-lowmem/env.json |
| 服务器脚本回归 | 22项通过 | runner-tests.log |
| 正式镜像构建和容器内测试 | 退出0，36项通过，无临时Dockerfile覆盖 | build/build/、build/image/、build/unit-tests/ |
| 课堂初始失败探针 | 真实shell报告make缺失，docker build退出1，采集脚本退出0 | fixture-probe/iter-01/、fixture-probe.log |
| 两类提示生成 | 各请求3个候选；未调用模型 | fixture-probe/iter-01/prompt-*.txt |
| 源码、Git历史及镜像扫描 | 通过 | scan.log |
| 版本与工作区 | source.json为实测SHA，工作区干净 | 各阶段source.json、clean-worktree.log |

本地同版本服务36项及脚本22项通过，原有E2契约检查通过。E3/E4及A组文件未修改。

使用教师正式Dockerfile的清华Debian/PyPI源。课堂失败样例原始Docker Hub路径在服务器连接超时，替换为镜像站路径，保持`70729b…5678c2f`完整digest不变；教师原候选、改动和哈希保存在`fixtures/ci-candidates/`。组员以实际采集的初始FROM为准。

本次仅完成组长B-01/B-02准备与环境探针，不算成员1或成员2完成正式E5候选实验。2 GB低配下小样例可运行，不代表满足默认资源验收或支持大型项目与并发构建。组员共同入口及命令见本目录README，错峰构建。
