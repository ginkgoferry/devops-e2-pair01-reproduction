# E7 实验报告（成员2：构建失败与超时负责人）

- 学号：241250096
- 轨道：B（候选构建与运行验证）
- 仓库地址：https://github.com/ginkgoferry/devops-e2-pair01-reproduction
- 分支：`feature/e7-b-faults`
- 提交 SHA：`0b5fdc2`（`test(e7): add fault-injection boundary tests for build-failure and runtime-timeout`）
- 实验日期：2026-11-07

## 1. 实验目标与输入

E7 在 E6 两轮构建流程上，用统一候选跑通五个真实场景。本人（成员2）负责 B-06（候选构建失败）与 B-07（运行超时），并完成个人 B-02（新增边界测试）与 B-12（个人报告与验收）。

输入：

- 样例：`fixtures/e6-draft/`（原始 `python:3.13-slim` 标签，`Dockerfile.broken` 缺 make）
- 统一候选：沿用 E6 成员1 正式候选，sha256 `76b94594ca6952bcc2ffc8eb4e053b426d878b12537f5ff40b8f6ac97830c7f7`（服务器文件 `work/e6-local-mirror-verification.Dockerfile`），不生成新模型回复
- 公共入口：`scripts/run_e7_b_gate.py`（组长 B-01 已接入 `fixtures/e6-draft` 样例、`scripts/e7_b_oracle.py` 独立判定与 `scripts/verify_e7_b_evidence.py` 离线校验）
- 核心实现：`services/draft/draft/autobuild.py`（含 E6 验证重构 `verify_built_image`）

服务器：`s241250096@117.78.5.76`，执行目录 `/home/s241250096/241250096/research-repo/e5/B-draft`。该目录的 `e5/B-draft` 为未跟踪的 rsync 副本（git HEAD 停在 `5c981363`，`source-commit.txt` 记此值；实际代码为本机 `0b5fdc2` 同步而来），与 E6 报告一致。

## 2. 实际运行

| 步骤 | 执行目录与完整命令 | 实际退出码 | 报告与原始日志路径 |
|---|---|---|---|
| 服务镜像重建 | `python3 scripts/course.py build --out work/e7-build-241250096-02 --build-timeout 1200` | 0 | `work/e7-build-241250096-02/`（build/、image/、unit-tests/ 64 passed） |
| 完整 gate（六项） | `python3 scripts/run_e7_b_gate.py --image course1027-draft:241250096 --candidate work/e6-local-mirror-verification.Dockerfile --out work/e7-gate-241250096-02 --build-timeout 600` | 0 | `work/e7-gate-241250096-02/`（gate-result.json、results.csv、各场景 evidence/） |
| 离线证据校验 | `python3 scripts/verify_e7_b_evidence.py --run-dir work/e7-gate-241250096-02` | 0 | 输出 `{"passed": true, "cases": 6}` |

完整 gate 六行结果：`unit-tests`(0)、`success`(0/SUCCEEDED)、`wrong-output`(1/FAILED)、`invalid-candidate`(1/FAILED)、`build-failed`(1/FAILED)、`runtime-timeout`(1/TIMED_OUT)，全部 `passed=true`。

## 3. 结果解释（B-06 / B-07）

### B-06 候选构建失败（注入 `RUN exit 23`）

`scripts/run_e7_b_gate.py` 把候选的 `RUN make` 注入为 `RUN exit 23\nRUN make`，候选第二行构建在 `exit 23` 处失败。

`work/e7-gate-241250096-02/build-failed/evidence/result.json`：

- `status = FAILED`，`trace_id = e6-b-516c28e9f5aa4c3e9d23f0740084ae36`；
- `attempts[0]`：`build_exit_code = 1`、`failure_class = MISSING_MAKE`（基线缺 make，符合预期）；
- `attempts[1]`：`build_exit_code = 1`，无 `image_id`，无 `verification` 字段（构建失败即停止，不执行程序验证）；
- `error = "Repair candidate build failed; inspect iter-02 logs"`；
- 第二轮真实失败日志 `iter-02/build-stderr.log` 保留：
  `#9 ERROR: process "/bin/sh -c exit 23" did not complete successfully: exit code: 23`；
- 工具退出码 1（`gate-result.json` 中 `build-failed.exit_code = 1`）。

### B-07 运行超时（初始与候选 CMD 均加 `sleep 10`，运行预算 1 秒）

`scripts/run_e7_b_gate.py` 把初始与候选的 `CMD ["./hello"]` 都注入为 `CMD ["sh","-c","sleep 10; exec ./hello"]`，并以 `--verify-timeout 1` 运行。

`work/e7-gate-241250096-02/runtime-timeout/evidence/result.json`：

- `status = TIMED_OUT`，`trace_id = e6-b-5f633bff774047bb830e80b421450244`；
- `attempts[0]`：`build_exit_code = 1`、`failure_class = MISSING_MAKE`；
- `attempts[1]`：`build_exit_code = 0`、`image_id = sha256:70e6dff67cfdb5ee8bdffa71e912f45117704508f1167cc861af9fe4b8031716`（第二轮先构建成功）；
- `verification = { exit_code: 124, timed_out: true, actual_output: "", output_matches: false }`（1 秒预算超时，无程序输出）；
- `error = "Docker client command exceeded 1s"`；
- 工具退出码 1（`gate-result.json` 中 `runtime-timeout.exit_code = 1`）。

注入与清理证据：

- `fault-injection.json`：`{"type":"DELAYED_CONTAINER_START","delay_seconds":10,"verify_timeout_seconds":1,"source_files_changed":[],"changed_files":["fixture/Dockerfile.broken","candidate.Dockerfile"]}`；
- 容器 ID（`verify-container-id.txt`）：`331763a08900c7e922270492c32e2cb10f7917d2052dc75b9f163108c87bf6da`；
- 清理核验（`evidence/cleanup-check/stderr.log`）：`Error response from daemon: No such container: 331763…`，超时运行容器已由 `auto_build` 的 finally 清理移除，未残留。

以上均通过 `e7_b_oracle.evaluate` 的独立判定（status、工具退出码、case.passed 分开判断）与 `check_artifacts` 的哈希/日志/清理核验。

## 4. 自己的代码修改与新增测试

- 文件与位置：`services/draft/tests/test_fault_injection_boundaries.py`（新增独立测试文件；未改动既有测试与 `autobuild.py` 源码）
- 修改内容：新增 5 项边界测试，覆盖 E5/E6 基线未覆盖、且正对应 B-06/B-07 的路径——运行超时后的容器清理（用 cidfile 内容驱动 `docker rm -f`、`rm` 失败时记 `cleanup_warning` 而非崩溃），以及构建前候选拒绝边界（多阶段、空候选、只改 FROM 不加修复）。

新增测试的输入、预期与实际：

| 测试 | 输入 | 预期 | 实际 |
|---|---|---|---|
| `test_cleanup_targets_saved_container_id` | verify 超时，cidfile 写 `c*64` | `TIMED_OUT`，`docker rm -f` 用保存的 cid | 通过 |
| `test_cleanup_failure_records_warning_not_crash` | `docker rm -f` 抛 OSError | `TIMED_OUT` 且 `cleanup_warning` 被记录 | 通过 |
| `test_multistage_candidate_rejected` | 候选含两个 FROM | 抛 `ValueError`（single-stage） | 通过 |
| `test_empty_candidate_rejected` | 空候选 | 抛 `ValueError`（Empty Dockerfile） | 通过 |
| `test_candidate_without_repair_rejected` | 只改 FROM 不加 RUN | 抛 `ValueError`（supplied no repair） | 通过 |

- 定向测试：`python3 -m pytest tests/test_fault_injection_boundaries.py` → 5 passed
- 重建后完整服务测试数量：**64 passed**（基线 59 + 本人新增 5；`work/e7-build-241250096-02/unit-tests/stdout.log`）

## 5. 提交文件索引

- 输入与候选：`fixtures/e6-draft/`、服务器 `work/e6-local-mirror-verification.Dockerfile`（sha256 `76b94594…`）
- 报告：`docs/241250096/e7/e7-b.md`
- 验收记录：`docs/241250096/e7/E7验收记录.csv`
- 新增测试：`services/draft/tests/test_fault_injection_boundaries.py`
- 原始日志（服务器 work，另行备份不进 Git）：`work/e7-build-241250096-02/`、`work/e7-gate-241250096-02/`

> 本人（成员2）只交付 B-06/B-07 场景、个人 B-02 测试与 B-12 报告。公共 gate 入口、独立判定/离线校验、CI、main 保护与失败恢复由组长（241051006）完成；success/wrong-output/invalid-candidate 三场景由成员1（241250099）负责。候选沿用 E6 统一候选，未重新生成模型回复。
