# E5/E6 B组：DRAFT复现入口

从仓库根目录进入 `e5/B-draft/` 执行。E4原目录与证据保留，A组文件不变。

## 个人准备

在自己的服务器克隆中拉取组长发布的共同版本，仓库内设置身份：

```bash
git config --local user.name <本人学号>
git config --local user.email <本人邮箱>
cd e5/B-draft
python3 scripts/course.py doctor --out work/doctor-default-01
```

新版默认最低可见内存4 GiB；现有2 GB实例约可见1.7 GiB，默认检查会失败。
经组长确认，本次暂以显式低配参数试跑，不代表满足默认资源验收：

```bash
python3 scripts/course.py doctor --min-mem-gib 1.5 --out work/doctor-lowmem-01
python3 scripts/course.py build --out work/build-01 --build-timeout 1200
```

每次使用新输出目录。doctor保存真实资源及适配参数；各阶段保存 `source.json`、`source-commit.txt`、`invocation.json` 和命令/退出码。构建标签为 `course1027-draft:<学号>`，三人错峰构建。

参考包原服务测试24项，保留本组15项CLI/冒烟回归替换原3项，合计36项。E5原验收为 `36 passed`；E6整合新增21项服务测试，最终为 `57 passed`。脚本回归另运行：

```bash
python3 -m unittest discover -s scripts/tests -v
```

## E5实验

成员1采集初始失败并共享两类提示：

```bash
python3 scripts/course.py e5 --out work/e5-01 --build-timeout 1200
```

采集成功退出0；内部docker build预期退出1，真实日志含shell报告的make缺失。两类提示各请求3个候选，分别使用新对话，保存完整提示、原始回复和来源；包内DeepSeek候选仅为已记录的教学参考，不能记作本人生成。

各自手工构建候选，使用本次 `work/e5-01/project` 作为上下文，随后按镜像ID、`--network none`验证退出0且输出 `hello E3`。具体命令及验收按老师《E5 B组操作手册》，分工见仓库根目录 `B_GROUP_ASSIGNMENT.md`。

个人报告放在 `docs/<学号>/e5-b.md`，采用 `course-support/templates/` 内模板，注明SHA、输入、来源、选择、人工修改、镜像ID、命令、结果及服务器证据路径。`work/`不提交Git，另行备份。

提交前检查整个仓库与历史（需要扫描镜像时加 `--image course1027-draft:<学号>`）：

```bash
python3 scripts/secret_scan.py . --history
```

## 接入说明

来源为老师10月28日GitHub统一包 `07_实验包/E5E7/B-draft`。保留本组E4的冒烟误判修复、超时、扫描、资源适配及执行链路回归。默认内存阈值使用新版4 GiB；course.py支持显式低配doctor参数，输出保留源码溯源。提示生成改为每类3个候选，并拒绝伪造错误字符串及超时输入。

初始样例的Docker Hub直连在服务器超时，已改为镜像站同一digest。教师原候选保存在 `fixtures/ci-candidates/DeepSeek-E5.original.Dockerfile`，镜像路径改动及哈希见同目录 `provenance.json`；模型候选必须沿用本次实际初始FROM。

E6参考代码与组内改动已完成整合验收，见下方入口；E7尚未开展。E7 workflow保存为 `course-support/ci/*.template`，本周不启用CI与分支门禁。

## 组长评审与手工复建

正式候选到齐后，填 `docs/241051006/selection.json`。每类3个候选分别运行只读比较，例如：

```bash
python3 scripts/review_e5_candidates.py --baseline work/e5-01/iter-01/Dockerfile \
  --candidate work/error-01/Dockerfile --candidate work/error-02/Dockerfile \
  --candidate work/error-03/Dockerfile --out work/error-review-01.json
```

R1已有构建记录时，逐项追加 `--built-normalized-sha256`。R2分组、R3额外指令命中和build-essential提示只作为人工选择依据；R4需要另存模型回复。模型来源、原始回复与成员运行日志按报告逐项人工核对。

确定候选及项目副本后，可分别执行以下单次留证命令，代替手工重定向日志；它们不选择候选、不调用模型、不执行迭代修复：

```bash
python3 scripts/manual_e5.py build --candidate "$CANDIDATE_FILE" \
  --project "$PROJECT_DIR" --out work/leader-build-01 --timeout 1200
python3 scripts/manual_e5.py verify --build work/leader-build-01 --out work/leader-verify-01
```

先确认build成功再执行verify。每次使用新目录；工具保存输入副本、哈希、命令、退出码及源码记录，并按本次镜像ID验证hello E3。组长报告见 `docs/241051006/e5-b.md`；正式结果与教师候选预演分别记录。

最终方案、完整复跑命令及归档入口见仓库根目录 [E5_SUBMISSION.md](../../E5_SUBMISSION.md)，正式实测源码为5488041；原准备与预演记录仅作历史留存。


## E6：自动两轮构建与运行验证

在本目录、本人服务器克隆中执行，先设置数字学号Git身份。首次运行：

```bash
python3 scripts/course.py doctor --out work/e6-doctor-default-01
python3 scripts/course.py doctor --min-mem-gib 1.5 --out work/e6-doctor-lowmem-01
python3 scripts/course.py build --out work/e6-build-01 --build-timeout 1200
```

默认doctor在现有低配服务器上预期失败；显式低配结果单独保存。正式候选由成员1发布，需符合原始 `python:3.13-slim` 标签和固定digest；E5镜像站前缀不能直接通过原始标签检查。先核对本机同digest镜像，必要时添加原始标签，不放宽候选约束。

候选未发布时可用教师记录回放检查流程（不算本人模型生成）：

```bash
python3 scripts/course.py e6 --replay --out work/e6-replay-01 --build-timeout 600
python3 scripts/verify_e6_b_evidence.py --run-dir work/e6-replay-01/evidence
```

正式统一候选运行：

```bash
python3 scripts/course.py e6 --candidate docs/241250099/e6/candidate/Dockerfile --out work/e6-own-01 --build-timeout 600
python3 scripts/verify_e6_b_evidence.py --run-dir work/e6-own-01/evidence
```

新增测试放在 `services/draft/tests/`，修改后重新build，再用新的work目录运行E6。报告使用 `course-support/templates/e6/` 模板，保存到 `docs/<学号>/e6/`。记录源码位置、测试输入/预期/实际结果、命令和退出码。整个work目录下载备份，不进Git；证据校验只检查一致性，不替代实际运行。构建错峰，保留他人镜像。

组长独立实现历史见 [实验记录](docs/241051006/e6/report.md)；三人最终整合验收、57项服务及40项脚本测试结果见 [E6_SUBMISSION.md](../../E6_SUBMISSION.md)。


## E7：六项门禁

在本人服务器克隆中，从本目录执行，先按前文完成Git身份、doctor及镜像构建。E7沿用E6原始FROM标签与统一候选，不修改E5输入。

```bash
python3 scripts/course.py build --out work/e7-build-01 --build-timeout 1200
python3 scripts/course.py gate --candidate docs/241250099/e6/candidate/Dockerfile --out work/e7-01 --build-timeout 1200
python3 -m json.tool work/e7-01/gate/gate-result.json
cat work/e7-01/gate/results.csv
python3 scripts/verify_e7_b_evidence.py --run-dir work/e7-01/gate
```

服务测试加success、wrong-output、invalid-candidate、build-failed、runtime-timeout共六行必须全部passed=true，整体退出0。故障场景工具退出1但case通过是预期；构建下载超时不能替代运行超时。每人新增独立边界测试，重建后定向运行，再用新work目录跑完整gate；镜像标签带学号，构建错峰。

分工见根目录B_GROUP_ASSIGNMENT.md。个人报告放docs/学号/e7/，注明测试目的、输入/预期/实际、源码SHA及镜像ID、完整命令和证据路径；work另行备份不进Git。组长负责共享CI及保护规则，成员引用同一演示PR和运行链接。

E7三人最终结果及复跑证据见 [E7_SUBMISSION.md](../../E7_SUBMISSION.md)；最终65项服务测试、53项脚本测试，原个人历史数量保留。
