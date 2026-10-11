# A组 E3：全量与增量检测测试基线

本目录提供 BuildChecker 和 EChecker 后续实验所需的测试输入、人工预期与实际构建记录。样例依据课件中的 MD/RD 和 C0/C1/C2 项目生成，人工答案标记为 `INSTRUCTOR_ORACLE`。本目录的小项目提交历史与 E2、B组使用的 clib 上游提交历史分别管理。

## 环境与运行

运行环境为 Linux，需要 Python 3、Git、GNU Make 和 GCC。Linux 文件访问跟踪另需 strace。所有命令均从仓库根目录执行：

```bash
python3 e3/a-baselines/run.py
```

脚本每次创建独立临时工作区，并将证据保存到 `e3/a-baselines/evidence/<UTC时间>/`。构建使用串行 `make`，分析目标为 `main.o`，人工答案仅包含项目文件依赖。运行结束后打印 `EVIDENCE_DIR`，`LATEST.txt` 记录最近一次成功运行的证据目录名。

已安装 strace 时，脚本自动保存文件与进程系统调用记录。也可指定 strace 可执行文件：

```bash
python3 e3/a-baselines/run.py --strace /path/to/strace
```

Ubuntu 环境可通过以下入口下载并解包 strace 和 libunwind8，然后执行完整实验。该方式需要访问 Ubuntu apt 仓库，无需 sudo，工具保存在独立临时目录中：

```bash
python3 e3/a-baselines/prepare_trace.py
```

构建命令失败或行为断言不通过时，脚本以非零状态退出，并保存 `FAIL` 汇总及已执行命令的日志。未提供 strace 时，构建实验仍可运行，跟踪状态记录为 `UNAVAILABLE`。

## 测试输入与判断依据

`fixtures/` 保存固定源码和 Makefile 快照。`run.py` 按同一规则生成实验副本，`expected-graphs.json` 保存人工预期的声明边、实际依赖边及编译命令变化。

| 场景 | 人工预期 | 构建行为判据 |
|---|---|---|
| MD/RD | main.o 漏声明 config.h，多声明 unused.h | 初始输出1；修改 config.h 后增量输出1、完整重建输出2；修改 unused.h 触发额外编译，输出仍为2 |
| C0 | 项目文件范围内无 MD/RD | 输出10；main.o 声明 main.c 和 config.h |
| C1 | 新增 main.o 对 feature.h 的缺失依赖 | 输出12；将 FEATURE 改为3后，增量输出12、完整重建输出13 |
| C2 | 保留 C1 的缺失依赖，源码不变，编译命令新增 -DMODE=7 | 保留 C1 产物时增量输出12；完整重建输出19 |

`gcc -MM` 用于核对编译器读取的项目头文件，`make -pn` 保存 Make 声明数据库，strace 保存原始文件与进程系统调用。这些材料为后续构图提供依据。人工预期与实际观察分别保存，当前实验不计算检测准确率或性能。

## 证据文件

每次运行生成以下文件：

| 文件 | 内容 |
|---|---|
| `md-rd-oracle.json` | MD/RD 人工标签、范围及判断依据 |
| `history-oracle.json` | C0/C1/C2 人工预期和历史变化 |
| `commits.json` | 该次运行的真实提交 SHA |
| `history.bundle` | 包含 C0/C1/C2 提交与标签的离线 Git 历史 |
| `snapshots/` | 各阶段源码与 Makefile 快照 |
| `commands.json`、编号日志 | 命令、工作目录、退出码、标准输出及标准错误 |
| `observations.json` | 逐项行为断言及实际结果 |
| `environment.json` | 系统、架构、工具版本、构建配置和运行脚本哈希 |
| `trace.log.*`、`trace-header-access.json` | 原始系统调用及头文件访问摘录 |
| `summary.json` | 运行状态和检查数量 |
| `sha256.json` | 证据文件的 SHA256 清单 |

原始日志保留实际运行路径，人工图使用相对 POSIX 路径。可从仓库根目录核验证据文件：

```bash
python3 e3/a-baselines/verify_manifest.py
```

## 固定版本与离线复现

已验证证据位于 `e3/a-baselines/evidence/20261011T101819667460Z/`，包含18项通过的行为断言、62条命令和 Linux 文件、进程跟踪。

| 标签 | 提交 SHA |
|---|---|
| C0 | `89fea69af9213f9604d130fc0c2e98d5a899f8d0` |
| C1 | `e2eb6a08560e03dc919b54a4937932bc22adbdca` |
| C2 | `02e306fd8f60bc4bbf898fdf3551d697cedf4d38` |

以上 SHA 对应该证据目录中的 `history.bundle`。重新生成实验时，SHA 可能变化，应以新证据目录中的 `commits.json` 为准。

从仓库根目录恢复固定历史到一个尚不存在的目录：

```bash
git clone e3/a-baselines/evidence/20261011T101819667460Z/history.bundle ../e3-a-replay
cd ../e3-a-replay
git checkout C0
make
./app
# 保留构建产物进入下一版本，等待时间用于避免文件时间戳精度影响
sleep 2
git checkout C1
make
./app
sleep 2
git checkout C2
make
./app
make clean
make
./app
```

预期输出依次为 `10`、`12`、`12`、`19`。重新执行时应选择独立目录并保留每次运行记录。

## 验证范围与贡献记录

本实验使用课件允许的小型 GNU Make 项目，验证 MD/RD 的构建后果及历史版本中的依赖、命令变化。真实检测器报告、全量与增量结果一致性、耗时比较及跨组联调按后续实验安排开展。

脚本、样例、文档和实验执行采用 AI 辅助。贡献与使用记录见仓库根目录的 [CONTRIBUTIONS.md](../../CONTRIBUTIONS.md) 和 [AI_USAGE.md](../../AI_USAGE.md)。样例提交作者标记为 `E3 A baseline generator`，用于区分生成的实验历史与研究仓库贡献记录。
