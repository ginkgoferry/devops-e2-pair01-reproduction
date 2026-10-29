# E5 B组成员2复现记录

学号：241250096。轨道：B组 DRAFT。分工：上下文驱动与运行验证。记录日期：2026年10月28日。

## 结论

已核对本地参考起点与服务器复制快照的差异，并完成、低配资源检查、真实初始失败采集、上下文驱动提示、3个候选、候选评审（选择规则偏差见下文）、候选构建和功能验证。外部模型独立对话通道不可用后，按用户授权由 Codex 自生成3个候选，并在本记录中明确标注为一次自生成，不冒充3个独立模型会话。

第一次构建因 `deb.debian.org` 软件源索引下载停滞而中止。随后候选1增加可达的清华 Debian 镜像源，使用同一 FROM digest 和项目输入重新构建成功，并使用同一 immutable image ID、`--network none` 完成运行验证。上下文侧构建与功能验证已通过；严格 R1-R4 选择合规性尚待组长或助教复核。

## 输入与环境

| 项目 | 值 |
|---|---|
| 本地参考起点 | `ff0f17c7ffca0e909edad4c29afda6a802133139`，仅标识本地参考版本 |
| 服务器实际 Git HEAD | `5c981363a9f23a62afc49a121d5bd56090b1c3e4`；状态为 `?? e5/`，E5 文件另行复制，非参考 SHA 的干净检出 |
| 实际执行快照 | `work/context-build-member2-20261028-r2/source.json` 的 `changed_inputs` 文件哈希及同目录 `inputs.json`；不能仅凭任一 SHA 重建 |
| 服务器证据根 | `/home/s241250096/241250096/research-repo/e5/B-draft/work/` |
| 初始失败证据 | `e5-01-member2/iter-01/` |
| 服务端 | Docker Server 29.1.3，Ubuntu 22.04，x86_64 |
| 资源 | 2 CPUs，可见内存约1.7 GiB，磁盘约65.2 GiB |
| 适配 | `doctor --min-mem-gib 1.5` 通过；课程默认最低可见内存4 GiB，低配结果不等同默认验收 |
| 本地 Git 身份 | `241250096 <241250096@localhost>` |

## 原始失败与提示

执行：

```text
python3 scripts/course.py doctor --min-mem-gib 1.5 --out work/doctor-member2-20261028
python3 scripts/course.py e5 --out work/e5-01-member2 --build-timeout 1200
```

真实失败为镜像内 `/bin/sh: 1: make: not found`，内部 `RUN make` 退出127，外层采集脚本成功退出0。完整日志为 `work/e5-01-member2/iter-01/build-retry.log`，上下文驱动提示为 `work/e5-01-member2/iter-01/prompt-context-driven.txt`，提示 SHA-256 为 `efe960e071719aa9f34d6917ff64d3288a2f7be171c0d8ca187648d85a082041`。

上下文提示包含同一份失败 Dockerfile、真实失败日志末50行和项目 README。提示要求保持 digest、项目指令和验证输出，返回3份候选 Dockerfile，并禁止绕过构建或伪造输出。

## 候选与选择

三份最终候选及哈希见 `context-selection.json` 和 `context-candidates/`。最终只读评审是 `work/context-review-member2-20261028-r2.json`。R1 应计入失败尝试：首次候选归一化哈希为 `93293de0373f0853c85d83fbe552547d61ec8245209751c3d3898a2625cd6646`；更换源后的候选1哈希不同，尚未尝试。原始 r2 评审的历史列表为空，此处及选择 JSON 补正，原始证据保留。

R2 的归一化规则为删除空行/注释、合并反斜杠续行、折叠空白，保持大小写和指令顺序。三者哈希不同，无多数一致。选择候选1的实际依据如下：

| 候选 | 修复与网络方案 | 评审结论 |
|---|---|---|
| 1 | 清华源 + `build-essential` | 元包包含 make 和 C 编译工具链，可满足 Makefile 的 `cc main.c -o hello`；人工偏好此依赖表达 |
| 2 | 默认源 + `gcc make libc6-dev` | 依赖合理，但默认源在首次尝试出现下载阻塞 |
| 3 | 清华源 + `make gcc libc6-dev` | 同样合理，不能据现有证据认定劣于候选1 |

需要纠正原文“按 R3 选择草案1、未触发 R4”的表述：r2 评审中候选1的 `r3_added_instruction_matches` 为空，`build-essential` 只是依赖提示；候选2、3字面命中 `make`。因此选1是人工工程判断，R3 未唯一选出候选1；没有执行 R4，也没有模型裁决原始回复。这是选择流程偏差，待组长或助教确认接受方式，不能用构建成功倒推规则合规。

候选来源必须特别说明：模型客户端无法提交新消息，本机和服务器也没有配置模型 API 或本地模型。用户随后明确授权由 Codex 自生成三份候选。完整自生成文本保存在 `context-candidates/model-response-codex-self-generated.txt`，并标明这是一次 Codex 生成，不是三个独立模型会话，也不冒充外部模型原始回复。

## 构建与运行

首次尝试命令：

```text
python3 scripts/manual_e5.py build \
  --candidate docs/241250096/context-candidates/Dockerfile.context-draft-01 \
  --project work/e5-01-member2/project \
  --out work/context-build-member2-20261028 --timeout 1200
```

候选 Dockerfile 保留实际 FROM digest、`WORKDIR /work`、`COPY main.c Makefile ./`、`RUN make` 和 `CMD ["./hello"]`，只增加依赖安装步骤。第一次构建日志停在：

```text
#8 [4/5] RUN apt-get update && apt-get install -y --no-install-recommends build-essential ...
#8 8.308 Get:4 http://deb.debian.org/debian trixie/main amd64 Packages [9678 kB]
```

该索引下载长时间没有继续，首次 `result.json` 记录 `build_exit_code: 124`、`passed: false`，应按超时失败记录。随后候选1把 Debian 源切换到清华镜像，Dockerfile SHA-256 从 `1f94ff0d4cd38463a1a192aa9dd9426ebf848e1793055318052aef156296de5e` 变为 `3a18171222c6095f5af1c4d6ebc5e9ee14674cf9a2e5f8be673453845c28eb6e`；这是有记录的修订，第二次证据目录为 `work/context-build-member2-20261028-r2/`，构建退出码为0，镜像 ID为 `sha256:2b22b8670586be75ad740fa650fc1451d947680328c3d85b74a98fc315fdd01f`。使用同一镜像 ID执行 `--network none`，程序退出码为0，stdout严格为 `hello E3`，结果见 `work/context-verify-member2-20261028-r2/result.json`。

## 与论文方法的差异与限制

论文实验使用模型迭代生成 Dockerfile，本次样例使用课堂 Tiny Greeting；本次服务器使用镜像站固定 FROM digest，低于新版模板默认资源要求，软件源下载也受服务器网络影响。本记录没有宣称论文35个项目的成功率、耗时或镜像体积结果，也没有把组长教师候选回放当作成员2模型生成。

## 证据索引

| 阶段 | 证据路径 | 状态 |
|---|---|---|
| 资源检查 | `work/doctor-member2-20261028/` | 低配适配通过，含警告 |
| 初始失败 | `work/e5-01-member2/iter-01/` | 真实缺 make；采集脚本退出0 |
| 上下文提示 | `work/e5-01-member2/iter-01/prompt-context-driven.txt` | 完整提示已保存 |
| 最终候选评审 | `work/context-review-member2-20261028-r2.json` | 只读评审；人工选1，规则偏差见上文 |
| 首次构建（失败） | `work/context-build-member2-20261028/` | 退出124；旧候选哈希，不作为成功证据 |
| 实际版本快照 | `work/context-build-member2-20261028-r2/source.json` | HEAD 为 5c98136…，E5 复制文件哈希见 changed_inputs |
| 候选来源 | `docs/241250096/context-selection.json` | 用户授权的 Codex 自生成，原始自生成文本已保存 |
| 手工构建 | `work/context-build-member2-20261028-r2/` | 退出码0；镜像 ID已记录 |
| 功能运行 | `work/context-verify-member2-20261028-r2/` | `--network none`，退出码0，输出 `hello E3` |

## 个人完成情况

已交：B-07上下文提示、B-08上下文侧选择记录和3个候选、完整输入哈希、初次网络阻塞日志、成功构建日志、镜像 ID、同镜像隔离运行日志、个人报告和AI使用记录。外部模型独立会话未完成，候选来源改为用户授权的 Codex 自生成，并已如实标注。

## 2026年10月29日证据复核与版本更正

已通过只读 SSH 核对服务器 HEAD、r2 评审、两次构建 result.json、成功构建 inputs.json/source.json 及功能 result.json。成功构建与运行的镜像 ID 一致，功能记录引用 r2 构建目录。初始缺 make 的 `e5-01-member2` 路径仍是有效输入来源，不应替换成成功目录。

实际运行使用服务器额外复制的 `scripts/manual_e5.py`，其 SHA-256 为 `4bb675520420c30e896c4019a967132207d3699f9415a9f891cbb45224ad5850`，本分支参考起点中没有该文件。当前证据可以定位输入及运行结果，但不能宣称仅 checkout `ff0f17c` 即可复跑上述命令；组长复建前需归档执行脚本及复制快照、核对哈希并固定复核 SHA。原始 work 证据保持不变。
