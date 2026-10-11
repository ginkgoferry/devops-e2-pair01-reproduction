# B组组长 E3 验证基线

本目录保存组长的B-10、B-11及B-08/B-09 Implicit扩展。保留原GNU Make小样本，并接入成员2提供的真实`clibs/clib` C0与宏修复，再在同一项目验证头文件依赖、Implicit扩展及拒绝恢复。人工答案来源为`B_GROUP_ORACLE`；这是参考补丁与构建行为实验，不是自动MDFixer执行结果。

## 真实clib复跑（组长当前主要入口）

准备一个本地上游克隆，再运行：

```bash
# 已有clib克隆时无需重新下载；首次准备使用独立目录。
clib_source_dir="$(mktemp -d)"
git clone https://github.com/clibs/clib.git "$clib_source_dir"
python3 e3/verification/verify.py --clib-source "$clib_source_dir"
```

需要Python 3、Git、GNU Make、C编译器、libcurl开发文件与`curl-config`。脚本只从该克隆本地复制，检出C0并核验哈希，不改原克隆或当前研究分支；初次下载之外不需要网络或Docker。每次使用新临时工作区和独立证据目录，临时二进制不提交。

默认固定成员2最终交付SHA为`2790d1a7718726d3e6f1a040c3e821f80e0acd75`，PR #8已验收并合入main。本地研究仓库需要有该提交（可先`git fetch origin`）；后续版本变化可使用`--repair-ref <新的完整SHA>`独立重跑。脚本从固定提交读取原始Patch、PINNED和报告，保存哈希与副本；不代改成员材料或代填本人确认。

| 场景 | 独立验收判据 |
|---|---|
| 成员2原始MD | C0改`clib-settings.c`后增量不重建，`clib.json`仍成功；clean后返回244，而匹配的新manifest再次成功 |
| 成员2宏修复 | `git apply --check`及应用通过；Makefile逐字节等于上游C1；同样改`.c`后增量更新功能行为 |
| 宏修复边界 | 改`src/version.h`后仍输出旧版2.8.5；clean对照输出9.9.1 |
| 组长Implicit扩展 | 编译项目`.o`，用`-MMD -MP`生成并包含`.d`；`src/clib-configure.d`包含`src/version.h` |
| 连续头文件更新 | 不clean分别改为9.9.2、9.9.3，两次均重新编译并输出对应版本，退出0；扩展后`make all`生成9个默认二进制 |
| 无效候选与恢复 | 候选可应用；`make -B clib-configure`退出2且出现专用标记；拒绝后恢复Makefile哈希，重建和功能验证再次通过 |

版本测试使用`clib-configure --version`，它在解析参数时即退出，不走`clib -V`的在线发布检查；与成员2的manifest行为测试互相补充。所有构建成功都要求退出0；预期失败使用精确退出码，命令不存在、超时和其他异常不会冒充通过。

范围：默认POSIX配置，功能断言集中于`clib-configure`，另外检查扩展后和恢复后`make all`成功。不声称完整上游测试、Windows EXE、STATIC、DEBUG或其他配置都已验证。Implicit参考Patch会把项目源码改成先编译对象再链接，改动比成员2的一行宏修复大，必须以本目录的行为实验独立验收。

交接与范围见`HANDOFF.md`。两位成员已验收并合并；B组E3提交入口见根目录`E3_SUBMISSION.md`。DRAFT容器Ubuntu实测与Mac修复实测分开记录，尚未获得A组确认。

## DRAFT独立复跑（Mac／Linux／Windows Python）

在研究仓库根目录执行`python3 e3/verification/verify_draft.py`，需要Python 3和已运行的Docker引擎。默认构建并运行`linux/amd64`，Mac arm64使用模拟运行；可用`--platform`选择其他平台并单独记录。每轮独立证据目录，包含输入哈希、环境、原始日志、镜像元数据、源码版本及可执行文件检查、精确标准输出与退出码。Windows成员的`run.ps1`是其独立入口，本脚本不代表在Windows执行过该脚本。

首次构建需要访问Docker Hub、Ubuntu软件源和GitHub。失败候选必须为缺make，网络错误不作为预期失败。`clib -V`可能在标准错误输出更新提示，功能判据仅对标准输出2.8.5和退出0做精确检查。镜像为本轮唯一标签，日志取回后保留本地镜像供核验，不在ZIP中附大体积镜像。

### 最终交付复核（2026-10-03）

- PR #8已合并，main合并提交为`f12d0bf4fcf6c7faad729d14bb340ec29634ab7f`；组长分支通过merge同步，不重写成员提交。
- 默认输入已更新为成员2最终SHA `2790d1a7718726d3e6f1a040c3e821f80e0acd75`。最终证据：`evidence/20261003T110339603885Z/`，91项检查、54条命令全部通过；脚本9项单元测试通过。
- `20261003T110048029105Z`行为检查通过，但成员验收状态仍为脚本写死的旧待办；修正为读取固定ORACLE状态后重新运行。修正过程`20261003T110329192288Z`因变量名错误失败，修正后生成以上最终证据；两个目录均保留，不替代最终证据。
- 当日环境为Darwin 25.6.0 arm64、Apple clang 21、GNU Make 3.81、Python 3.14.6；这份10月3日证据不作为Ubuntu或DRAFT验证结果。10月4日最终整合复核另存，见提交索引。

### 历史实际结果（2026-10-02）

- 最终真实clib运行：`evidence/20261002T134555730811Z/`，全部通过。环境为Darwin 25.6.0 arm64、Apple clang 21、GNU Make 3.81、Python 3.14.6；Docker服务未运行。本次无需云主机，也没有Ubuntu实验结论。
- 成员宏修复、两次头文件更新、默认9个二进制构建、无效候选退出2、拒绝与恢复均通过；恢复后`make all`成功，`clib-configure --version`输出9.9.3，manifest功能回归通过。
- 输入、原始成员交付、人工预期和实际结果分别保存在`input-hashes.json`、`member-inputs/`、`oracle.json`、`commands.json`／逐条日志／`summary.json`；候选决策另存`clib-candidate-decision.json`。开发时未提交的脚本由SHA-256标识，运行时Git基准SHA不冒充修改后的最终提交SHA。
- 中间通过版本`evidence/20261002T134243163123Z/`保留；最终版本增加了默认`make all`和恢复后全构建检查。旧小样本本次复跑见`evidence/20261002T134556855008Z/`，30项检查、23条命令全部通过；脚本自身9项单元测试通过。
- 开发失败记录保留：`20261002T134053806048Z`误把指定目标的“is up to date”文案当作失败，改为检查是否链接、二进制哈希及功能行为；`20261002T134142036315Z`发现新Patch的hunk行数错误，修正后重新完整运行。这两个目录明确标为FAILED，不作为通过证据。

证据快照中的上游源码来自上述clib C0，保留原版权注释；其MIT许可原文位于`fixtures/clib/LICENSE.upstream`。除明确记录的源码故障注入和Makefile参考Patch外，不修改上游程序逻辑。

## 原独立小样本一键运行

在仓库根目录执行：

```bash
python3 e3/verification/verify.py
```

需要Python 3、Git、GNU Make和支持`-MMD -MP`的C编译器（GCC或Clang）。无需额外Python包。脚本在新的临时副本中实验，每次生成独立的`e3/verification/evidence/<UTC时间>/`，最后打印`EVIDENCE_DIR`。通过退出0，任何断言失败退出1。

原始源码保存在`fixtures/implicit/`，参考答案为`oracle.json`，修复和无效候选分别为`patches/implicit.patch`、`patches/invalid.patch`。每次运行记录输入文件SHA-256、运行时Git基准SHA与工作区状态；未提交输入由文件哈希精确标识。

## 预期与实际观察

| 场景 | 验收条件 | 已记录的实际结果 |
|---|---|---|
| 原始版本 | 编译并输出1 | 输出1，退出0 |
| 缺失依赖 | config.h改为2后，普通make仍输出旧值 | 输出1；对照clean build输出2 |
| Implicit参考修复 | 加`-MMD -MP`和`-include main.d` | main.d包含main.o对main.c、config.h的依赖 |
| 增量重建 | 修复后两次改头文件都应重新编译 | 普通make分别输出2、3，日志均出现编译命令 |
| 无效候选 | Patch能应用，但构建命令失败 | git apply --check通过；make退出2，候选判定REJECT |
| 恢复 | 恢复已验证的Makefile，再构建测试 | 恢复前后Makefile哈希一致；构建通过并输出3 |

完整通过的运行：`evidence/20260930T133131628923Z/`。环境为macOS arm64、Apple Clang 21、GNU Make 3.81、Python 3.14.6。Docker客户端可用，服务未运行，详见`environment.json`；本次没有Docker实验结果。Linux环境复跑及性能比较尚未执行。

首次开发预演`evidence/20260930T133109134574Z/`在无效Patch格式检查处失败，原因是补丁换行格式错误；修正后以上新运行全部通过。该目录保留为开发失败记录，不作为通过证据。

证据中包含：环境、输入哈希、逐条命令及退出码/标准输出/错误输出、原始日志、每阶段源码和Makefile快照、生成的main.d、候选拒绝和恢复决策、最终检查摘要。二进制构建产物在临时目录中生成，日志取回后自动清理；可以重新运行生成。

## 接入其他成员的复跑

成员提供JSON命令清单；`cwd`相对于清单所在目录，每条命令使用参数数组。执行前准备独立样本副本，命令会在指定目录实际运行。

```json
{
  "sample_id": "member-case",
  "source_version": "填写源码完整SHA或样本版本",
  "provenance": "填写人工样本来源",
  "steps": [
    {"cwd": "sample-copy", "argv": ["make"], "expected_exit": 0, "expected_files": ["app"]},
    {"cwd": "sample-copy", "argv": ["./app"], "expected_exit": 0, "expected_stdout": "1\n"}
  ]
}
```

```bash
python3 e3/verification/verify.py --manifest path/to/manifest.json
```

失败构建的`expected_exit`可写`"nonzero"`，应同时检查日志定位真实故障。可指定`timeout_seconds`（默认120秒）。功能输出使用`expected_stdout`精确检查；`expected_files`检查产物存在。命令不存在或超时会判为失败，不会伪装成预期构建失败。实际版本和Makefile依据仍需人工复核。

组长实验每次隔开至少1.1秒修改头文件，并检查其时间晚于main.o，兼容Make 3.81的时间戳精度。

## 验证脚本自身

```bash
python3 e3/verification/test_verify.py
```

检查正常输出通过、错误输出失败、缺失命令与超时不能冒充预期失败、缺失产物失败；另检查clib行为的精确退出码、错误成功输出和源码替换前提。

## 完成与范围

- 成员1、成员2交付已验收，独立复跑及最终记录见根目录`E3_SUBMISSION.md`。
- A组E3测试基线已交付并合并，见根目录`A_GROUP_E3_SUBMISSION.md`；对B组补丁的独立复检和E12联调仍按后续任务推进。
- 自动工具、Linux跟踪及完整上游测试不在本次实测结论内。
