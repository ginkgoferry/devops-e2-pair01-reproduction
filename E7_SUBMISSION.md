# B组E7最终交付

完成日期：2026年11月9日。范围：DRAFT课堂验证与CI。实测源码 `ce78b3593bf7e3127520fa0224ea54fa5bc22ac4`，独立服务器工作区干净。最终main另记于提交包SUBMISSION_VERSION.txt；报告和合并不改变已验收代码及输入。

## 三人实际贡献

| 人员 | 交付 |
|---|---|
| 成员1 241250099 | 多阶段候选拒绝测试，个人重建58项测试及六项gate；PR #27 |
| 成员2 241250096 | 5项故障边界测试，个人重建64项测试及六项gate、清理证明；PR #28 |
| 组长 241051006 | 1项服务边界、13项脚本回归、独立判定/证据校验、CI与保护、PR #26失败恢复及最终整合验收 |

两名成员提交由组长代建PR，保留原提交作者。成员1基于较早共同起点，最终整合保留main新增实现；成员2为旧HEAD加未跟踪复制快照，关键代码/测试哈希核对一致，不伪称在新提交的干净克隆执行。个人历史数量不追改为最终总数。

## 最终服务器验收

目录：`/home/s241051006/241051006/e7-final-20261109/e5/B-draft`。统一候选 `docs/241250099/e6/candidate/Dockerfile`，SHA256为 `76b94594ca6952bcc2ffc8eb4e053b426d878b12537f5ff40b8f6ac97830c7f7`；来源及原始回复沿用E6和已冻结E5记录，无新模型生成。

以下命令均使用python3；完整命令与真实退出码保存在 `work/final-20261109/summary.json`。

| 命令 | 实际 |
|---|---|
| scripts/course.py doctor --out work/final-default | 退出1，实际约1.7 GiB低于默认4 GiB |
| scripts/course.py doctor --min-mem-gib 1.5 --out work/final-lowmem | 退出0，显式低配通过 |
| -m unittest discover -s scripts/tests -v | 退出0，53项脚本测试 |
| scripts/course.py build --out work/final-build --build-timeout 1200 | 退出0，65项容器服务测试 |
| docker run --rm --network none course1027-draft:241051006 pytest tests/test_e7_candidate_boundary.py tests/test_fault_injection_boundaries.py tests/test_e7_leader_boundary.py -q | 退出0，7项定向测试 |
| scripts/course.py gate --candidate docs/241250099/e6/candidate/Dockerfile --out work/final-gate --build-timeout 600 | 退出0，六项全部passed=true |
| scripts/verify_e7_b_evidence.py --run-dir work/final-gate/gate | 退出0，passed=true |
| scripts/secret_scan.py . --history --image course1027-draft:241051006 | 退出0 |

| case | 实际工具状态/退出码 | 判定证据 |
|---|---|---|
| unit-tests | 成功/0 | 65 passed |
| success | SUCCEEDED/0 | 初始真实MISSING_MAKE，候选构建0，同image_id禁网运行0且hello E3 |
| wrong-output | FAILED/1 | 程序仍输出hello E3、退出0，output_matches=false |
| invalid-candidate | FAILED/1 | 修改CMD后构建前拒绝，无构建轮次 |
| build-failed | FAILED/1 | 第二轮RUN exit 23真实失败，build_exit_code=1，无verification |
| runtime-timeout | TIMED_OUT/1 | 第二轮先构建成功，同ID运行1秒预算超时124；保存容器ID并确认已移除 |

超时初始与候选均注入sleep 10的CMD，fault-injection.json记录预算及修改文件；项目源码不变。status、工具退出码与case.passed分别判断，故障场景符合预期即PASS，下载/构建超时不算运行超时。各场景保存command、stdout/stderr、输入副本、两轮Dockerfile/构建日志、result及verify、image inspect和清理核验。JSON/CSV一致。

## CI、保护与同PR恢复

- `.github/workflows/e7-quality-gate.yml`：push、PR、手动触发；记录实际checkout SHA及Docker版本，语法/脚本测试、源码与历史扫描、服务重建/inspect、镜像扫描、完整gate及离线校验。成功失败均上传artifact，保留14天，已下载备份。
- 首次正常main：运行42151237729，源码6d67e2e，成功。
- main必需检查 `e7-b-quality-gate`，真实GitHub Actions App ID=15368；strict=true、enforce_admins=true、审批人数0。配置前无A组规则；未来A组启用检查时追加，不能替换现有B检查。
- 同一演示PR #26：失败提交fd1f843，PR运行42151419496实际assert 0 == 1失败；普通合并退出1，明确分支策略拒绝，PR为OPEN/BLOCKED。
- 同PR恢复：提交05d58af将预期改回0，PR运行42151714904成功、59项测试；普通合并为0921734，2026-11-06T02:42:25Z，MERGED。未使用--admin或--auto绕过。
- PR artifact中commit.txt可能是GitHub合成的测试合并提交；run.json.headSha是源分支提交，分别保存，不混作同一SHA。最终整合与文档PR的CI运行另外归档于EVIDENCE/E7-B/final-ci/。

共享CI由组长电脑现有认证下的Codex代执行，真实Docker同时在服务器及GitHub Ubuntu runner验证，不冒写成员个人操作。历史离线校验故障及修复artifact保留，不冒充最终成功。

## 报告、证据及提交

- [成员1报告](e5/B-draft/docs/241250099/e7/E7实验报告.md)、[成员2报告](e5/B-draft/docs/241250096/e7/e7-b.md)、[组长独立记录](e5/B-draft/docs/241051006/e7/report.md)。
- [最终验收表](e5/B-draft/docs/241051006/e7/E7最终验收记录.csv)、[服务器状态](e5/B-draft/docs/241051006/e7/final-state.json)。新增测试输入、预期与实际均在个人报告说明。
- 本地证据位于 `Reproduction/server-access/preparation-evidence/e7-final-20261109/`，成员分别为同级review-member1-e7-6ded36c与review-member2-e7-46a52c9，共享CI为e7-leader-20261106/ci。服务器独立验收目录保留完整work。
- 最终ZIP包含最新main源码和Git bundle、个人/最终原始结果、CI正常/失败/恢复artifact、保护与拒绝合并快照、哈希清单。电脑和服务器双端备份；work不进入Git。

本次完成B组E7，不将A组E7写成已完成。已有A/B E5/E6材料保留。默认资源失败与已声明的低配适配口径分别记录。
