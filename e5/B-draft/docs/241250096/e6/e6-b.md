# E6 实验报告（成员2：自动构建负责人）

- 学号：241250096
- 轨道：B（候选构建与运行验证）
- 仓库地址：https://github.com/ginkgoferry/devops-e2-pair01-reproduction
- 分支：`feature/e6-b-autobuild`
- 提交 SHA：d280f05494d62e88d6b52ce1f7ae2a19b484639c
- 实验日期：2026-11-01

## 1. 实验目标与输入

E6 将 E5 的两轮构建与运行验证整理为可重复的 CLI 入口。本人（成员2）负责 B-05～B-06 与 B-08：

- 核对 `services/draft/draft/autobuild.py` 与 E6 参考的两轮构建流程，确认初始构建复现 `MISSING_MAKE`、候选构建成功并记录 `image_id`、失败时停止运行验证；
- 新增未覆盖的构建流程测试（错误分类、超时、失败停止）。

输入：

- 样例：`fixtures/e6-draft/`（原始 `python:3.13-slim` 标签 + 固定 digest `70729b46…`）
- 核心实现：`services/draft/draft/autobuild.py`
- 候选：成员1 已发布正式候选 `docs/241250099/e6/candidate/Dockerfile`（sha256 `76b94594…`）。本报告成功运行所用镜像适配候选与之逐字节一致；另用 `--replay`（包内记录的教师原候选 `DeepSeek-E5.original.Dockerfile`，sha256 `ede21b0f…`）校验流程时因网络超时（见 §3）。

## 2. 实际运行

> 实测版本说明：服务器仓库 git HEAD 为旧 `main` `5c98136`（`Merge pull request #11 …e4-b-setup`），`e5/` 目录是未跟踪的复制文件——由本机 `f3081d3`（E6 准备基线）加新增测试 `test_autobuild_flow.py` 通过 rsync 覆盖而来，不来自任何服务器 git 提交。每次运行的 `source-commit.txt` 记录 HEAD 为 `5c981363a9f23a62afc49a121d5bd56090b1c3e4`。本报告“提交 SHA” `d280f05` 是本机 `feature/e6-b-autobuild` 的源码提交，其 `e5/B-draft` 内容与服务器运行的未跟踪文件逐字节一致（仅 `work/`、`docs/` 证据未同步）。

| 步骤 | 执行目录与完整命令 | 实际退出码 | 报告与原始日志路径 |
|---|---|---|---|
| 镜像构建与服务测试 | `python3 scripts/course.py build --out work/e6-build-241250096-01 --build-timeout 1200` | 0 | `work/e6-build-241250096-01/`（build/、unit-tests/） |
| 两轮构建验证（回放） | `python3 scripts/course.py e6 --replay --out work/e6-replay-241250096-01 --build-timeout 600` | 1（TIMED_OUT） | `work/e6-replay-241250096-01/evidence/result.json` |
| 两轮构建验证（镜像适配候选＝成员1正式候选） | `python3 scripts/course.py e6 --candidate work/e6-local-mirror-verification.Dockerfile --out work/e6-own-241250096-01 --build-timeout 600` | 0 | `work/e6-own-241250096-01/evidence/` |
| B 证据校验 | `python3 scripts/verify_e6_b_evidence.py --run-dir work/e6-own-241250096-01/evidence` | 0 | 校验输出 JSON（passed=true） |

## 3. 结果解释

`result.json` 字段与实际值：

- 初始失败分类：`attempts[0].failure_class = MISSING_MAKE`，`attempts[0].build_exit_code = 1`，原始日志含 `/bin/sh: 1: make: not found`；
- 候选修复内容：新增 `RUN apt-get install build-essential` 后重跑 `RUN make`，保留固定 FROM 与 `CMD ["./hello"]`；
- 两轮构建退出码：第一轮 `build_exit_code=1`，第二轮 `build_exit_code=0`；
- 镜像 ID：`attempts[1].image_id = sha256:18c472058c4cff7e2236a38c46925b6209be2a64ad13951ed282f3282d10edb8`；
- 运行输出与校验：`verification.exit_code = 0`、`actual_output = "hello E3\n"`、`output_matches = true`；
- 整体：`status = SUCCEEDED`，`elapsed_ms ≈ 89635`。

网络说明（回放超时原因）：包内记录的教师原候选 `DeepSeek-E5.original.Dockerfile`（sha256 `ede21b0f…`）的 `apt-get` 直连 `deb.debian.org`，在本华为云服务器上极慢（索引下载约 18 KB/s），第二轮构建在 600s 超时，`status=TIMED_OUT`、`error="Docker client command exceeded 600s"`。这是基础设施问题，不是构建流程缺陷；`auto_build` 已按设计把它记录为超时并保留两轮日志。

成功候选与正式候选一致：本人成功运行所用的镜像适配候选（`sed deb.debian.org→repo.huaweicloud.com` 后 `apt-get install build-essential`，sha256 `76b94594…`）与成员1 已发布的正式候选 `docs/241250099/e6/candidate/Dockerfile` 逐字节一致。成员1 在其来源记录中把该 apt 源切换列为“服务器访问官方 Debian 软件源超时”的环境适配人工修改；组长准备与成员2 E5 亦分别用 `repo.huaweicloud.com` / `mirrors.tuna.tsinghua.edu.cn` 适配。

## 4. 自己的代码修改与新增测试

- 文件与位置：`services/draft/tests/test_autobuild_flow.py`（新增独立测试文件；未改动既有测试与 `autobuild.py` 源码）
- 修改内容：新增 15 项构建流程测试，覆盖 E5 基线 `test_workflow_failures.py` 未覆盖的前置校验、第二轮构建超时、镜像检查失败/超时、产物落盘与错误分类变体。

新增测试的输入、预期与结果：

| 测试 | 输入 | 预期 | 实际 |
|---|---|---|---|
| `test_non_posix_rejected` | `os.name="nt"` | 抛 `ValueError` | 通过 |
| `test_non_positive_timeout_rejected` | `timeout=0` | 抛 `ValueError` | 通过 |
| `test_missing_fixture_rejected` | fixture 不存在 | 抛 `ValueError` | 通过 |
| `test_missing_candidate_rejected` | candidate 不存在 | 抛 `ValueError` | 通过 |
| `test_output_inside_fixture_rejected` | output 在 fixture 内 | 抛 `ValueError` | 通过 |
| `test_nonempty_output_rejected` | 非空 output | 抛 `ValueError` | 通过 |
| `test_symlink_fixture_rejected` | fixture 含符号链接 | 抛 `ValueError` | 通过 |
| `test_candidate_build_timeout_is_terminal` | 第二轮构建超时 | `TIMED_OUT`，无 verification | 通过 |
| `test_image_inspect_failure_stops_before_verification` | inspect 退出 1 | `FAILED`，无 verification | 通过 |
| `test_image_inspect_timeout_is_terminal` | inspect 超时 | `TIMED_OUT` | 通过 |
| `test_both_dockerfiles_and_logs_are_saved` | 成功流程 | 两轮 Dockerfile/日志落盘，image_id 正确 | 通过 |
| `test_command_not_found_variant` | `/bin/sh: 1: make: command not found` | `MISSING_MAKE` | 通过 |
| `test_infrastructure_connection_reset` | `connection reset by peer` | `INFRASTRUCTURE` | 通过 |
| `test_infrastructure_no_such_host` | `no such host` | `INFRASTRUCTURE` | 通过 |
| `test_infrastructure_failed_request` | `failed to do request` | `INFRASTRUCTURE` | 通过 |

- 重建后的服务测试数量：51 passed（基线 36 + 新增 15）；本地 `python3 -m pytest` 与服务器镜像内 `pytest` 均为 51 passed。

## 5. 提交文件索引

- 输入与候选：`e5/B-draft/fixtures/e6-draft/`、`e5/B-draft/fixtures/ci-candidates/DeepSeek-E5.original.Dockerfile`
- 报告：`e5/B-draft/docs/241250096/e6/e6-b.md`
- 候选来源记录：`e5/B-draft/docs/241250096/e6/候选来源记录.json`
- 验收记录：`e5/B-draft/docs/241250096/e6/E6验收记录.csv`
- 源码：`e5/B-draft/services/draft/draft/autobuild.py`
- 新增测试：`e5/B-draft/services/draft/tests/test_autobuild_flow.py`
- 原始日志（服务器 work，另行备份不进 Git）：`work/e6-build-241250096-01/`、`work/e6-replay-241250096-01/`、`work/e6-own-241250096-01/`
