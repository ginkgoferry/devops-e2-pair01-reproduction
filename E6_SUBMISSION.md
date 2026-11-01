# B组E6交付与验收

完成日期：2026年11月1日。范围：DRAFT课堂MVP自动两轮构建与运行验证；使用现有2 GB服务器的显式1.5 GiB配置，默认4 GiB自检失败另存。

## 三人交付

| 负责人 | 交付 |
|---|---|
| 成员1 241250099 | 候选、来源、删除RUN make拒绝测试，个人37项容器测试与两轮运行；PR #21 |
| 成员2 241250096 | 15项自动构建流程测试，个人51项容器测试与两轮运行、版本及来源更正；PR #22（组长代建，保留原提交作者） |
| 组长 241051006 | 运行验证、超时留证、证据校验、5项服务及10项脚本测试、最终整合与备份；准备PR #19、整合PR #20 |

实测源码完整SHA：`a65754ef006975f00ba442e89a4da135d017a437`。服务器工作区干净；后续报告和合并提交不改变运行代码、测试及输入。
统一候选：`e5/B-draft/docs/241250099/e6/candidate/Dockerfile`。
候选SHA256：`76b94594ca6952bcc2ffc8eb4e053b426d878b12537f5ff40b8f6ac97830c7f7`。
最终镜像ID：`sha256:9cb5bff48b8972f2d5e8d2ad723475840a007b02975389b4a518971f8c873cf1`。

## 最终服务器结果

执行目录：`/home/s241051006/241051006/e6-final-20261101/e5/B-draft`。
下列命令均使用python3，完整命令、退出码和阶段日志集中在 `work/final-acceptance-20261101/summary.json`。

| 命令 | 退出码 | 结果/证据 |
|---|---|---|
| scripts/course.py doctor --out work/e6-final-doctor-default | 1 | 实际约1.7 GiB，低于默认4 GiB |
| scripts/course.py doctor --min-mem-gib 1.5 --out work/e6-final-doctor-lowmem | 0 | 显式低配通过 |
| -m unittest discover -s scripts/tests -v | 0 | 40项脚本测试通过 |
| scripts/course.py build --out work/e6-final-build --build-timeout 1200 | 0 | 服务镜像重建，容器内57项测试通过 |
| scripts/course.py e6 --candidate docs/241250099/e6/candidate/Dockerfile --out work/e6-final-own --build-timeout 600 | 0 | 第一轮退出1、MISSING_MAKE；第二轮构建退出0 |
| scripts/verify_e6_b_evidence.py --run-dir work/e6-final-own/evidence | 0 | passed=true |
| scripts/secret_scan.py . --history | 0 | 源码与历史扫描通过 |
| scripts/secret_scan.py . --image course1027-draft:241051006 | 0 | 服务镜像扫描通过 |
| scripts/secret_scan.py . --image sha256:9cb5bff48b8972f2d5e8d2ad723475840a007b02975389b4a518971f8c873cf1 | 0 | 最终候选镜像扫描通过 |

整体status=SUCCEEDED。第二轮image_id与verification.command最后一项相同；程序使用--network none、CPU 1、128m内存、64进程限制运行，exit=0、stdout为hello E3、output_matches=true。首次服务构建和最终验收可使用Docker已有缓存，不声称无缓存构建。

## 核心实现与结果对应

以下位置均位于 `e5/B-draft/services/draft/draft/autobuild.py`：

| 位置 | 实现及证据 |
|---|---|
| instructions、prepare_candidate（13、28行） | 折叠逻辑指令，要求digest固定和原始FROM标签；按顺序匹配必需指令，额外指令仅允许RUN。初始固定Dockerfile与候选分别保存在iter-01/02 |
| classify_failure及auto_build第一轮（61、130行） | 根据shell缺make错误分类；初始成功或其他错误停止，不进入第二轮。超时由execute抛出并写TIMED_OUT |
| auto_build第二轮及image inspect（136行） | 候选构建失败即停止；成功才inspect并把完整Id写入attempts[1].image_id，再传给验证函数 |
| verify_built_image（68行） | 检查完整不可变ID，按同一ID禁网运行；保存verification命令、退出码和原始输出，退出0且输出匹配才成功。超时留124和部分输出，由外层清理容器 |

新增测试放在 `services/draft/tests/`：成员1 `test_candidate_constraints_e6.py` 1项，成员2 `test_autobuild_flow.py` 15项，组长 `test_e6_verification.py` 5项；加既有36项共57项。组长另加 `scripts/tests/test_e6_evidence.py` 10项，脚本共40项。个人报告分别保存测试输入、预期和实际结果；桩测试不代替上述真实Docker运行。

## 输入来源、个人记录与备份

复用E5成员1错误驱动候选2，保留原始模型回复。E6恢复原始FROM前缀、保留70729b46固定摘要，并记录华为apt源修改。统一来源见 [final-candidate-source.json](e5/B-draft/docs/241051006/e6/final-candidate-source.json)，提示与原始回复引用仓库中已冻结的E5文件。成员2先前教师原候选网络超时证据保留，其成功适配候选与成员1正式候选字节一致；本次没有模型API调用。

- [成员1报告](e5/B-draft/docs/241250099/e6/E6实验报告.md)、[成员2报告](e5/B-draft/docs/241250096/e6/e6-b.md)、[组长独立实现记录](e5/B-draft/docs/241051006/e6/report.md)。个人记录是历史运行，本页是最终整合结果。
- [最终验收CSV](e5/B-draft/docs/241051006/e6/E6最终验收记录.csv)、[状态与摘要](e5/B-draft/docs/241051006/e6/final-state.json)。
- 成员1实测30f518b；其单独unittest导入失败日志不算通过，37项容器测试日志有效。成员2实测是旧HEAD 5c98136加复制的未跟踪E6快照，关键实现、测试及输入已与交付分支做哈希核对，不伪称在d280f05干净克隆运行。
- 服务器完整结果：上述执行目录下 `work/e6-final-own/`、`work/e6-final-build/`、`work/e6-final-doctor-*` 和 `work/final-acceptance-20261101/`。输入副本、两轮日志、JSON、inspect及程序stdout/stderr均保留。
- 本地最终备份：`Reproduction/server-access/preparation-evidence/e6-final-20261101/`。成员原始结果分别保留于同级 `review-member1-e6-04640af/`、`review-member2-e6-dc55fd8/`；最终ZIP在 `EVIDENCE/E6-B/` 收录这些记录。

复跑时按 [B组README](e5/B-draft/README.md) 设置数字Git身份、核对固定digest基础镜像，每个--out换新目录，使用同一统一候选。A组E5/E6与E7不属于本次完成范围。
