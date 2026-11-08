# E7组长独立工作记录

学号：241051006。实际执行日期：2026-11-06；计划周期11月7日至11日。两名成员E7交付及最终整合尚待完成。

## 实现与新增测试

- `scripts/e7_b_oracle.py`：独立判定五种报告；拒绝把构建超时当作运行超时，核对完整镜像ID及运行超时记录。status、工具退出码、case.passed分别判断。
- `scripts/run_e7_b_gate.py`：接入原始标签E6样例和统一候选，核对完整项目哈希与候选哈希，保留各场景原始日志及超时容器移除检查。
- `scripts/verify_e7_b_evidence.py`：离线核对六行JSON/CSV、CLI与落盘报告、场景日志及运行超时注入/清理记录；不声称独立重跑Docker。
- `services/draft/tests/test_e7_leader_boundary.py`：输入重复两行hello E3且退出0，预期失败并保留原始stdout；实际通过。不是修改预期文本的原有场景重复。
- `scripts/tests/test_e7_oracle.py`：8项独立判定测试；`test_e7_saved_evidence.py`：5项CSV、报告、清理证据及场景变量覆盖回归。服务合计58项、脚本合计53项。
- `.github/workflows/e7-quality-gate.yml`：push/PR及手动触发，固定Action提交；保存触发SHA、语法/版本、脚本回归、源码/历史扫描、服务重建/inspect、镜像扫描、完整gate和离线校验；成功失败均归档14天。B检查名为e7-b-quality-gate，未改A组代码。

## 服务器实测

实测源码：`027c86fb03c30bef66b4df3a883975571cf6a9a3`，工作区干净；后续报告提交不改变实测代码。
执行目录：`/home/s241051006/241051006/e7-leader-20261106/e5/B-draft`。
完整命令、退出码及日志：`work/leader-verified-20261106/summary.json`。

| 阶段 | 实际 |
|---|---|
| 默认doctor / 显式1.5 GiB doctor | 分别退出1 / 0，内存约1.7 GiB |
| 服务重建与测试 | 退出0，58 passed，work/e7-v3-build |
| 定向新增服务测试 | 退出0，1 passed |
| 脚本测试 | 退出0，53 tests OK |
| 完整gate | 退出0，六项全部passed=true，work/e7-v3-leader/gate |
| 离线证据校验 | 退出0，passed=true |
| 源码/历史及服务镜像扫描 | 退出0 |

正常场景SUCCEEDED/0，wrong-output和invalid-candidate为FAILED/1；build-failed第二轮真实exit23导致Docker构建退出1，无程序验证；runtime-timeout第二轮构建成功后1秒运行预算超时，工具TIMED_OUT/1，容器ID已由inspect证实不存在。全部场景符合预期，因此case.passed=true；不是把工具退出1当整体失败。

候选沿用E6成员1正式文件，SHA256为76b94594ca6952bcc2ffc8eb4e053b426d878b12537f5ff40b8f6ac97830c7f7，不生成新模型回复。

## 历史失败与证据

初版be4545c已在服务器跑通六项gate。增加离线检查后，0a456ad版本暴露场景变量被哈希循环覆盖，清理证明未生成，离线校验失败；027c86f修复并补回归后全流程重跑通过。早期CI成功不替代修复后的最终结果，历史失败artifact和日志保留。

本地备份：`Reproduction/server-access/preparation-evidence/e7-leader-20261106/`；服务器work中同时保留初版、失败版和最新通过版。CI首次正常、main保护及失败恢复结果另按实际运行补充，不伪写未完成操作。


## 已验证的远程CI与保护

- 准备PR #24、组长实现PR #25已合并；main正常运行42151237729成功，SHA为6d67e2eb7912f6b61b8c76223e6d0834446593c5，artifact已下载。
- 修复版实现PR运行42150974100成功，源码027c86f；此前0a456ad离线校验失败artifact保留。
- main真实检查e7-b-quality-gate，GitHub Actions App ID=15368；strict=true、enforce_admins=true、审批人数0。配置前main无保护，没有覆盖A组已有规则；A组将来启用自己的检查时追加，不能替换B检查。
- 同一演示PR #26：失败提交fd1f843，将version返回码预期故意设为1，push运行42151301458失败。普通gh pr merge --merge --match-head-commit返回1，明确因base branch policy拒绝；PR保持OPEN/BLOCKED。未使用--admin或--auto绕过。
- 所有CI与保护操作由Codex在组长电脑现有GitHub认证下代执行；真实Docker gate同时在组长Linux服务器及GitHub Ubuntu runner运行，不冒写为成员个人操作。


## 同PR恢复与后续工作

失败PR运行42151419496已完成，结果failure，日志中的version断言为assert 0 == 1，artifact已下载。现在同一PR恢复为期望0；该提交保留正常的version测试，因此服务测试由58增为59。只有最新head检查全部通过后才普通合并，不绕过保护。

恢复运行ID、head SHA、保护回读和最终MERGED/mergeCommit/mergedAt写入本地 `server-access/preparation-evidence/e7-leader-20261106/ci/recovery/`；与本报告所在PR #26同一条恢复链。小组共享CI由组长执行，成员引用链接，无需重复演示。

成员1/2仍需各自独立新增测试、重建、定向测试与本人修改版本完整gate。其交付后组长固定最终整合SHA重新验收、更新全组报告和提交ZIP；本次不标记全组E7完成。
