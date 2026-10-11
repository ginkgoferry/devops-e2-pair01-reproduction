# A组 E3：全量与增量检测测试基线

本目录实现测试输入、人工预期和实际构建观察，不实现 BuildChecker / EChecker。使用课件允许的容易构建的小项目，源码来自课件 MD/RD 与 C0/C1/C2 示例；ORACLE 来源为 INSTRUCTOR_ORACLE。这里的 C0/C1/C2 是本目录真实 Git 历史，不能与 E2/B组 clib 上游 SHA 混用。

## 一键复跑

Linux 需要 Python 3、Git、GNU Make、GCC。每次在 Linux `/tmp/e3-a-*` 新建工作区，证据追加到本目录 `evidence/<UTC时间>/`，不会覆盖历史。构建为串行 `make`，目标范围 `main.o`，项目头文件范围，不计系统头文件。WSL 运行：

```bash
cd /mnt/c/Users/31740/Desktop/devops/cowork1/devops-e2-pair01-reproduction
python3 e3/a-baselines/run.py
# 已安装 strace 时自动跟踪；也可以指定可执行路径
python3 e3/a-baselines/run.py --strace /path/to/strace
```

最后打印 EVIDENCE_DIR。`LATEST.txt` 指向最近成功运行。工具缺失或行为断言失败会退出非零并保存 FAIL summary、已执行命令和日志；不会把失败记录改成通过。未安装 strace 时其他实验可以运行，但 trace-status 为 UNAVAILABLE。

本机 strace 从 Ubuntu apt 仓库下载 strace、libunwind8 并用 dpkg-deb 解包到 `/tmp`，未执行系统安装。下载和缺失运行库失败记录保存在最终 evidence 的 preparation/。复用这种方式见 `prepare_trace.py`，不需要 sudo；需要 apt 网络，临时工具只供本次运行，未来可直接使用系统 strace。

## 固定输入与人工依据

`fixtures/` 保存首次实际运行对应的源码、Makefile快照，`expected-graphs.json` 为人工预期，包含声明边、实际项目读取边及命令变化依据。`run.py` 每次重新生成同样的输入。

| 场景 | 人工预期 | 实际行为判据 |
|---|---|---|
| MD/RD | main.o 漏声明 config.h，多声明 unused.h | 初始1；改 config.h 后增量1、clean2；改 unused.h 后多编译，仍2 |
| C0 | 项目范围无 MD/RD | 输出10，main.o声明 main.c/config.h |
| C1 | 新增 main.o → feature.h MD | 输出12；改 feature.h 为3时增量12、clean13 |
| C2 | C1的 MD 保留，源码不变，命令新增 -DMODE=7 | 保留C1产物增量12；clean19 |

`gcc -MM` 用于交叉检查项目头文件读取。Linux strace 原始日志和 make -pn 声明数据库另存；原始文件访问不是完整检测图，不把人工标签当工具输出，不计算准确率或性能。

每次 `history-oracle.json`、`md-rd-oracle.json` 保存预期，`commands.json` 与编号日志保存命令/输出/退出码，`observations.json` 保存逐项对照，`environment.json` 保存系统/架构/工具版本/配置及运行脚本哈希，`sha256.json` 固定证据文件。原始日志含临时工作区绝对路径，人工图使用相对 POSIX 路径。

## 真实版本与离线重跑

最终实际运行：`evidence/20261011T101819667460Z/`，18项断言、62条命令通过，含Linux文件/进程跟踪。

- C0：89fea69af9213f9604d130fc0c2e98d5a899f8d0
- C1：e2eb6a08560e03dc919b54a4937932bc22adbdca
- C2：02e306fd8f60bc4bbf898fdf3551d697cedf4d38

以上 SHA 属于该轮 `history.bundle`，包含真实提交和 tags。新一轮 SHA 可不同，按该轮 commits.json 核验。可恢复已固定历史：

```bash
git clone e3/a-baselines/evidence/20261011T101819667460Z/history.bundle /tmp/e3-a-replay-unique
cd /tmp/e3-a-replay-unique
git checkout C0
make && ./app
# 保留产物依次切到 C1/C2；确认源码时间戳比产物晚，避免秒级时间戳误差
sleep 2; git checkout C1; make; ./app
sleep 2; git checkout C2; make; ./app
make clean; make; ./app
```

该小项目初始声明正确，不能把存在缺失依赖的上游 clib C0 当作同一正确历史基线。B组上游材料继续独立保存。真实检测器报告、一致性与耗时比较属于后续 E5/E8/E10，真实跨组联调属于 E12。

## 贡献与AI使用

2026-10-11用户授权以A组身份拉取仓库并完成本次作业。Codex生成脚本/样例/文档，执行WSL实测并整合证据；未声明用户手工编码或已完成组员评审，未虚构其他A组成员姓名或分工。Git合成样本作者标为 E3 A baseline generator，不冒充研究仓库个人作者。
