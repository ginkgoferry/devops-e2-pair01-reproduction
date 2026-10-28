# E5 B组成员2复现记录

学号：241250096。轨道：B组 DRAFT。分工：上下文驱动与运行验证。记录日期：2026年10月28日。

## 结论

已完成共同起点核对、低配资源检查、真实初始失败采集、上下文驱动提示、3个候选、R1-R3评审、候选构建和功能验证。外部模型独立对话通道不可用后，按用户授权由 Codex 自生成3个候选，并在本记录中明确标注为一次自生成，不冒充3个独立模型会话。

第一次构建因 `deb.debian.org` 软件源索引下载停滞而中止。随后候选1增加可达的清华 Debian 镜像源，使用同一 FROM digest 和项目输入重新构建成功，并使用同一 immutable image ID、`--network none` 完成运行验证。B-07～B-10上下文驱动侧已完成。

## 输入与环境

| 项目 | 值 |
|---|---|
| 代码起点 | `ff0f17c7ffca0e909edad4c29afda6a802133139`，本地共同起点工作树 |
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

三份候选及哈希见 `context-selection.json` 和 `context-candidates/`。只读评审结果为 `work/context-review-member2-20261028-r2.json`：三者 FROM 与项目指令均保持一致，归一化哈希互不相同，R2 没有多数一致。因草案1直接安装 `build-essential` 并使用可达镜像源，按 R3 选择草案1构建。该选择是人工工程判断，未触发 R4。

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

该索引下载在约8分钟内没有继续，SSH 会话被中止。随后候选1把 Debian 源切换到清华镜像，第二次证据目录为 `work/context-build-member2-20261028-r2/`，构建退出码为0，镜像 ID为 `sha256:2b22b8670586be75ad740fa650fc1451d947680328c3d85b74a98fc315fdd01f`。使用同一镜像 ID执行 `--network none`，程序退出码为0，stdout严格为 `hello E3`，结果见 `work/context-verify-member2-20261028-r2/result.json`。

## 与论文方法的差异与限制

论文实验使用模型迭代生成 Dockerfile，本次样例使用课堂 Tiny Greeting；本次服务器使用镜像站固定 FROM digest，低于新版模板默认资源要求，软件源下载也受服务器网络影响。本记录没有宣称论文35个项目的成功率、耗时或镜像体积结果，也没有把组长教师候选回放当作成员2模型生成。

## 证据索引

| 阶段 | 证据路径 | 状态 |
|---|---|---|
| 资源检查 | `work/doctor-member2-20261028/` | 低配适配通过，含警告 |
| 初始失败 | `work/e5-01-member2/iter-01/` | 真实缺 make；采集脚本退出0 |
| 上下文提示 | `work/e5-01-member2/iter-01/prompt-context-driven.txt` | 完整提示已保存 |
| 候选评审 | `work/context-review-member2-20261028.json` | R1-R3 只读信息，人工选择草案1 |
| 候选来源 | `docs/241250096/context-selection.json` | 用户授权的 Codex 自生成，原始自生成文本已保存 |
| 手工构建 | `work/context-build-member2-20261028-r2/` | 退出码0；镜像 ID已记录 |
| 功能运行 | `work/context-verify-member2-20261028-r2/` | `--network none`，退出码0，输出 `hello E3` |

## 个人完成情况

已交：B-07上下文提示、B-08上下文侧选择记录和3个候选、完整输入哈希、初次网络阻塞日志、成功构建日志、镜像 ID、同镜像隔离运行日志、个人报告和AI使用记录。外部模型独立会话未完成，候选来源改为用户授权的 Codex 自生成，并已如实标注。
