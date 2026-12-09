# 缺陷 Issue 与修复 PR（E13—E14）

按 `labs/e13e14/templates/缺陷Issue与修复PR.md` 整理。三个 Issue 均已关闭；#45、#48 有修复 PR，#50 为基础设施阻断、无代码 PR。事实来源为 Issue 正文与评论、对应 PR 的文件与合并记录、以及 `docs/students/241051006/e13-e14/` 内的证据；未改写历史陈述。

## Issue #45：E13准备：四角色healthy但宿主RPC端口不可达

### Issue

- 用例编号与发现方：准备阶段四服务预检（非 C1—C8 正式用例）；B 组长 241051006 于 2026-12-01 独立预检发现。本 Issue 是准备分支缺陷的补录追踪，不冒充首次发现时已先建 Issue。
- 输入仓库及完整 SHA：集成仓库准备分支 `33a200d070c4eb60f707e585efce66bb46de14cf`；被测真实项目为 clib C0 `29b81162e796c6efa45d2ad42db8b191a04f771f`。
- 预期 / 实际：预期四个本地 RPC 端口 127.0.0.1:28081—28084 可访问且不开放公网端口；实际四容器内部 health 均成功，但宿主端口未发布，orchestrate 首个 DRAFT 请求 Connection refused，五阶段不能开始。
- 失败阶段、错误码和原始日志路径：失败阶段为四服务编排的首个 DRAFT 请求；错误为 Connection refused（传输层，未产生业务错误码）；原始日志在服务器 `e13-e14-leader-33a200d/work/leader/sample-01`（job-41f7415aef084863941d7c76e19fe3c3、trace-50dbe83fe5e64cd6baf33ccc8f917641；http-records.json、first-ps.log、first-services.log 与 compose 配置），未入 Git。
- 严重度（阻断 / 非阻断）与理由：阻断（准备阶段）。四服务宿主端口不可达，E13/E14 编排与五阶段无法开始。核对《任务与交付》发布阻断五项（真实密钥泄露、错误提交或哈希的报告被接受、超时任务继续运行、失败后原仓库被修改、错误结果被标成成功）均不属；本项按阶段阻断处理，已修复关闭。
- 最小复现步骤：以 `33a200d` 的 Compose 配置启动四角色 → 容器 health 全部 ok → 宿主访问 127.0.0.1:28081—28084 失败 → 提交任一 DRAFT 请求返回 Connection refused。
- 是否影响其他任务或原仓库：不影响原仓库（clib 未被修改）；影响本组 E13 准备与 E14 四服务联调，不影响其他成员容器与共享服务。

### PR #43

- 关联 Issue：#45。PR #43（head `teaching/e13-e14`），2026-12-01 16:05 UTC 合并，合并提交 `54c60688bfd54df78b30aedaaa619eb390660297`。
- 修改文件与原因：新增 `labs/e13e14/compose.yaml`（控制服务使用独立 Compose 网络并发布 loopback 端口，原生工作容器仍禁网）、`labs/e13e14/service.py`、`labs/e13e14/runtime_http.py`、`labs/e13e14/orchestrate.py`、`labs/e13e14/handoff_a_to_b.py`、`labs/e13e14/scan_runtime_logs.py`、`labs/e13e14/PROVENANCE.json`、`labs/e13e14/README.md`、三个模板（交叉测试记录/候选发布说明/缺陷Issue与修复PR）、`labs/e13e14/tests/test_handoff.py`、`labs/e13e14/tests/test_leader_transport.py`、`.github/workflows/e13e14.yml`；修改 `labs/e11e12/pipeline.py`（+8/−5）与 `B_GROUP_ASSIGNMENT.md`。
- 失败前证据 / 修复后同一测试证据：失败前为上述 `sample-01` 原始记录（服务器保留，Issue 原文注明原失败证据未覆盖入库）；修复后在固定源码 `fd73c8191a3101e40495c4e554c60b83f54d2c4d` 与最终运行 `44edb9fa28d7db88b2e5ab5574cac11de33d7bf4` 上，四 health、样例与 clib 五阶段、超时/构建失败与新任务恢复均通过，117 项测试通过。
- 新增或修改的回归测试：PR #43 新增 `test_handoff.py`、`test_leader_transport.py`；准备分支 117 项测试通过。
- 原始仓库修复前后 SHA 核对：clib 原仓库未修改（HEAD 保持 `29b81162…`）；集成仓库 `33a200d` → `fd73c81` → `44edb9f` → PR #43 合并提交 `54c6068`。
- CI 门禁链接与审查人：公共分支 `098ae0fe633395a4a9f4147b178222474e5eebd0` 五项 CI 通过；PR #43 已合并。审查人：无同伴 review 记录（分支保护要求 0 approvals），如实记录。
- 剩余风险：修复在准备分支与固定源码上验证；正式窗口 B 云机四服务重跑通过（见交叉记录 §1/§3）。A 云侧四服务直调许可未追加，按约定采用“文件交接 + 各自本机运行”模式。

## Issue #48：E13/E14：长运行操作阻塞角色服务健康检查

### Issue

- 用例编号与发现方：内部可复现健康缺陷（非 C1—C8 正式用例）；B 组长 241051006 于 2026-12-01 发现。
- 输入仓库及完整 SHA：集成仓库组长整合分支 `6b8c9040ed7dd633e17d6899fbd6f9ca29aea56f`（原 `service.py` 使用同步 HTTPServer）。
- 预期 / 实际：预期 DRAFT/检测/验证执行长任务时 GET /health 仍能及时响应，原生操作保持串行以避免同一运行目录并发写入；实际一个 POST 阻塞期间 /health 在 0.5 秒超时（TimeoutError）。
- 失败阶段、错误码和原始日志路径：失败阶段为角色服务健康检查；错误为 TimeoutError（新增用例在修复前记录）；日志 `server-access/preparation-evidence/e13-e14-followup-20261201/health-before.log` 与 `health-after.log`（仓库内副本 `docs/students/241051006/e13-e14/followup-20261202/health-before.log`、`health-after.log`）；用例 `labs/e13e14/tests/test_leader_health.py`。
- 严重度（阻断 / 非阻断）与理由：阻断（阶段内）。长任务期间健康检查不可用会影响四服务编排与 E14 门禁核对；不属《任务与交付》发布阻断五项；已修复并回归关闭。
- 最小复现步骤：以 `6b8c904` 启动角色服务 → 提交一个长运行 POST → 期间 GET /health 在 0.5 秒超时；或直接运行 `labs/e13e14/tests/test_leader_health.py`（修复前 TimeoutError）。
- 是否影响其他任务或原仓库：不影响原仓库；影响四服务健康检查与 E14 编排，不影响其他成员容器与共享服务。

### PR #44

- 关联 Issue：#48。PR #44（head `student/241051006/e13-e14`），2026-12-01 16:26 UTC 合并，合并提交 `94f0c454d79100ef9643e5dec71295190c6c820a`。
- 修改文件与原因：`labs/e13e14/service.py`（+20/−2，健康请求可并行响应，POST 仍按服务串行执行，保留原任务身份、路径、镜像及角色校验）；新增 `labs/e13e14/tests/test_leader_health.py`（+70）、`labs/e13e14/leader_checks.py`、`labs/e13e14/leader_service_fault.py`、`labs/e13e14/member1_c5.py`；`labs/e13e14/tests/test_leader_transport.py`（+2/−1）；`.github/workflows/e13e14.yml`（+4/−3）；以及组长 E13—E14 文档与 `followup-20261202/` 证据。
- 失败前证据 / 修复后同一测试证据：失败前为 `health-before.log` 与用例修复前的 TimeoutError；修复后为 `health-after.log`。合并后在服务器新克隆 `94f0c45…` 重跑同一个 `test_leader_health.py`，1/1 通过；65 份受测 Python 文件与完整 122 项云端实测源码逐字节一致；真实 clib 单服务恢复期间 214 轮四角色健康采样全部通过。
- 新增或修改的回归测试：新增 `test_leader_health.py`；`followup-20261202/verification.json` 记录 122 项云端实测。
- 原始仓库修复前后 SHA 核对：clib 原仓库未修改；集成仓库 `6b8c904` → PR #44 合并后 main `94f0c454d79100ef9643e5dec71295190c6c820a`。
- CI 门禁链接与审查人：main 的 E13 检查 https://github.com/ginkgoferry/devops-e2-pair01-reproduction/actions/runs/46691195027 ；最终 PR 与 main 各五项 CI 通过。审查人：无同伴 review 记录（分支保护要求 0 approvals），如实记录。
- 剩余风险：并发健康请求与串行 POST 的边界由服务内串行保证；正式跨组 C1—C8 与教师隐藏测试未覆盖该用例。

## Issue #50：E13 A云：B原候选固定基础镜像元数据获取阻断C1构建

### Issue

- 用例编号与发现方：C1（A 云侧构建）；A 组 241250087（RuiHan-Wlyy）于 2026-12-06 提出。
- 输入仓库及完整 SHA：集成仓库基线 main `94f0c454d79100ef9643e5dec71295190c6c820a`、A 组 PR #49；B 于 2026-12-05 交接的原 `candidate.Dockerfile`（SHA256 `e11de792a1fae3cf604ddee3afd5848dabd7afcc00b24f8057d9f5f2a4c62a6f`）；clib C0 `29b81162e796c6efa45d2ad42db8b191a04f771f`。
- 预期 / 实际：预期取得可验证的同 digest 基础镜像或镜像源后，用新 OUT 重跑并附原始证据；实际 `job-2a976eab96134415807ff9fc65668e10` 在 `docker.io/library/python:3.13-slim@sha256:70729b46c69b4f1e97c4822c1af3df53a1476cf5ddc6c087c0c10bc3a5678c2f` 元数据获取阶段失败，未进入缺 make 判断。
- 失败阶段、错误码和原始日志路径：失败阶段为 draft-build 的基础镜像元数据获取；无业务错误码（未计为 MISSING_MAKE）；日志 `work/a-partner-four-03/draft-build/iter-01/build-stderr.log`（随 A 阶段包提供，未入本仓库）。
- 严重度（阻断 / 非阻断）与理由：阻断（A 云侧 C1 构建）。B 原候选在 A 云四服务技术重跑被阻断；属基础设施阻断，不属《任务与交付》发布阻断五项；已解除并关闭。
- 最小复现步骤：在 A 云机用 B 原 `candidate.Dockerfile`（SHA256 `e11de792…`）与 clib C0 触发 DRAFT 构建 → 基础镜像元数据获取失败。
- 是否影响其他任务或原仓库：影响 B 原候选在 A 云的技术重跑；不影响原仓库；A 对本轮 B 输入的全量/增量与 C2—C8 已通过。

### 处置（无修复 PR）

- 关联 Issue：#50。无修复 PR：属基础设施阻断，非代码缺陷，未修改本仓库代码。
- 修改文件与原因：B 侧交付同 digest 基础镜像 tar `python-3.13-slim-70729b46.tar`（45,282,304 bytes，SHA256 `70dbd5ac5640829e43c2b4ccf01a37331e4692238f405fef369abc3f48e01af1`，双端核对一致），inspect 的 RepoDigests 为 `python@sha256:70729b46…`，与候选固定 digest 一致；另给出 DaoCloud 同 index digest 镜像源方案。A 侧采用镜像源适配（FROM 改 daocloud 前缀、index digest 仍为 `70729b46…`、apt 改 tuna），请求逐字节不变。仓库内可见的 A 镜像源脚本为 `labs/e13e14/a_prepare_241250087.py`，但它生成的是 A 自己项目的 candidate（base digest `f82c96458eedc847b233e582eb31336f4954b39cae020b6dcf5b3ed0e5cbcd74`，与 B 候选的 `70729b46…` 不同）；B 候选的 A 侧适配件未在仓库内出现，以 A 记录为准。
- 失败前证据 / 修复后同一测试证据：失败前为上述 `build-stderr.log`；修复后为 A 正式窗口 2026-12-06 20:27:19—20:29:41（操作者 241250087）C1—C8 全部通过（A 自报，B 核验身份）。B 核验 A 回传包 zip SHA256 `78c854a03326d6a0c40ad6b49ef60a27c8279e6017eef103c967ce0649acb101` 包内 30/30 哈希 OK；A 执行镜像 tar `a-draft-0f4b24eb.tar`（194,481,664 bytes，SHA256 `bd5daff370ee0449bc3fd7aa2e38dcc65307998e5addd48cbbd70ff88ae3b4ec`）云机 load exit 0、inspect Id == `sha256:0f4b24eb…`。B 侧完整消费 `work/e13-pair/C1-forward-02`：SUCCEEDED、accepted=true、6 检查全过、final findings 仅 REDUNDANT 8 / MISSING 0、CONSUMER_EXIT=0；原始输出归档 `e13-pair-out-round2.tar.gz` SHA256 `f7b042ffa928343f8a71c9e0233fdf41a1a0833f437f9889db8844ee9d243368`。
- 新增或修改的回归测试：无新增代码回归测试；以 A 侧正式窗口 C1—C8 重跑与 B 侧当次报告消费作为回归证据。
- 原始仓库修复前后 SHA 核对：目标提交与候选 SHA 未更换（`e11de792…` 不变）；clib C0 `29b81162…` 不变；集成仓库基线 `94f0c45…`，A 组交付件经 PR #49 合并（合并提交 `7b734095499fda1a32af2647622c3fbacf749e3b`）。
- CI 门禁链接与审查人：无独立 PR。Issue 由 B 组长 241051006 经仓库 owner 授权于 2026-12-08 代为关闭；Issue 作者为 A 侧，如有异议可直接重开。
- 剩余风险：A 云机基础镜像可达性依赖镜像源适配或离线 tar；正式 RC 在目标环境仍需复核基础镜像可达性。本次关闭仅针对该基础设施阻断，教师隐藏测试与 E13 门禁最终判定仍为 PENDING。

## Issue #58：E13 教师新发三项目（H1-jsmn/H2-inih/H3-tiny-aes）：DRAFT镜像缺git/strace导致00-probe阻断

### Issue

- 用例编号与发现方：H1-jsmn / H2-inih / H3-tiny-aes（2026-11-16 教师新发未知上游测试项目）；B 组长 241051006 于 2026-12-09 云机实测发现。
- 输入仓库及完整 SHA：集成仓库 `main` `9f94a719d72564bbf52cea06c59998769a4d0bff`；三个被测项目目标提交分别为 H1-jsmn `948a1d30cd758d32d45a50f788e5a95fb1d89c69`、H2-inih `3aadb81763c79651e4dfa99b725ba921ee2b8a39`、H3-tiny-aes `5640bb69a01e64559207e9f74d15a9ae71a4d0f3`。
- 预期 / 实际：预期在集成流水线上完成 `draft → full-check → incremental-check → repair → recheck`；实际三项目 `draft` 均成功，但在 `00-probe` 失败退出码 1，错误码 `RUNTIME_FAILED`，`runtime/00-probe/result.json` 报 `MISSING_RUNTIME_TOOLS: git, strace`。
- 失败阶段、错误码和原始日志路径：`00-probe` / `RUNTIME_FAILED`；原始日志在云机 `~/241051006/e13-upstream-9f94a71-20261209/repo/work/e13-H*-01/`（归档 SHA256 `d13d106e9f64ffeabf7c7e916a7d77788875a98ea2389d704748542dd192b9a7`），紧凑副本在 `docs/students/241051006/e13-e14/evidence/20261209-h1-h3/*/before-*`。
- 严重度（阻断 / 非阻断）与理由：阻断（E13 出口门禁第 2 项与 E14 发布前核对表第 3 项均要求三项目通过或闭环）。
- 最小复现步骤：按 `03_E13三个项目运行指南.md` 解压 `e13-upstream-student.zip` 并运行 `python3 run_e11e12.py run --request data/e13-upstream-student/H1-jsmn/request-e12.json --out work/e13-H1-jsmn-01`。
- 是否影响其他任务或原仓库：不影响原仓库与 `clib-e3-posix` 链路；仅阻断不含 `git`/`strace` 的最小 C 项目 DRAFT 镜像。

### 修复 PR（`fix/e13-upstream-runtime-fallback-20261209`）

- 关联 Issue：#58。
- 修改文件与原因：
  - `labs/e11e12/pipeline.py`：新增 `_analysis_tools_only_missing()`；仅当 `classroom` profile 的 DRAFT 镜像通过构建验证且 `00-probe` 明确仅缺失分析工具（`git`/`strace`）时，保留 `00-probe` 证据并显式记录 `runtime_fallback`，改由控制容器执行检测/修复/复检；`clib-e3-posix` 及缺失 `gcc`/`make` 或镜像不一致仍严格失败。
  - `labs/e11e12/test_leader_runtime.py`：新增 `test_analysis_tools_only_missing_filter` 回归单测。
  - `labs/e13e14/scan_runtime_logs.py`：同步 2026-11-16 学生包新版（放行 C parser 指针/函数/数组赋值误报）。
- 失败前证据 / 修复后同一测试证据：失败前见 `evidence/20261209-h1-h3/*/before-*`（三项均 `FAILED / RUNTIME_FAILED`）；修复提交 `33a1a16a9daffe01edf5f33c6fc62d5b551a615f` 上同一三项目复测（`work/e13-H*-03`）全部五阶段 `SUCCEEDED`、各 189 个产物 `bad_hash=0`、`recheck accepted=true`、0 `MISSING`，新版 `scan_runtime_logs.py` 三项均 `LOG_SCAN_EXIT=0`（各 179 文件 0 命中）；69/69 单元测试通过。
- 原始仓库修复前后 SHA 核对：H1/H2/H3 三个测试仓库 C0/C1 SHA 全程不变；集成仓库 `9f94a71` → 修复提交 `33a1a16` → PR 合并提交。
- 剩余风险：回退到控制容器时，检测/验证运行在 `course-e11e12` 工具链环境而非 DRAFT 镜像内（已在 `result.json` 的 `runtime_fallback` 字段显式披露，DRAFT 镜像仍负责构建与 `./app` 功能验证）。

