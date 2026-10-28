# E5 B组成员2复现记录

学号：241250096。轨道：B组 DRAFT。分工：上下文驱动与运行验证。记录日期：2026年10月28日。

## 结论

已完成共同起点核对、低配资源检查、真实初始失败采集、上下文驱动提示生成、三份候选草案哈希与 R1-R3 评审。模型独立对话未完成，三份 Dockerfile 是代理工程草案，不能作为模型原始回复或正式候选计数。选中的草案已在服务器发起手工构建，但 Debian 软件源索引下载停滞，构建被中止；没有镜像 ID，也没有执行 `--network none` 运行。

因此本记录对 B-07 和 B-08 的提示/评审材料为可交付，对 B-09 和 B-10 的成功结论保持未完成。下一步需要在服务器网络恢复后重新使用同一输入完成构建，并由真实模型独立生成并保存3个上下文驱动候选及原始回复。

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

三份候选草案及哈希见 `context-selection.json` 和 `context-candidates/`。只读评审结果为 `work/context-review-member2-20261028.json`：三者 FROM 与项目指令均保持一致，归一化哈希互不相同，R2 没有多数一致。因草案1直接安装 `build-essential`，按 R3 选择草案1尝试构建。该选择是人工工程判断，未触发 R4。

候选来源必须特别说明：模型客户端无法提交新消息，本机和服务器也没有配置模型 API 或本地模型。故不存在 `model-response.txt`，也没有填写模型、版本或原始回复；草案1至3均标记为 `agent-generated engineering draft, not model response`。

## 构建与运行

尝试命令：

```text
python3 scripts/manual_e5.py build \
  --candidate docs/241250096/context-candidates/Dockerfile.context-draft-01 \
  --project work/e5-01-member2/project \
  --out work/context-build-member2-20261028 --timeout 1200
```

候选 Dockerfile 保留实际 FROM digest、`WORKDIR /work`、`COPY main.c Makefile ./`、`RUN make` 和 `CMD ["./hello"]`，只增加 apt 安装步骤。构建日志停在：

```text
#8 [4/5] RUN apt-get update && apt-get install -y --no-install-recommends build-essential ...
#8 8.308 Get:4 http://deb.debian.org/debian trixie/main amd64 Packages [9678 kB]
```

该索引下载在约8分钟内没有继续，SSH 会话被中止。证据目录 `work/context-build-member2-20261028/` 保留 `Dockerfile`、`inputs.json`、项目副本、`source.json`、`build/command.json`、`build/stderr.log` 和空的 `build/stdout.log`。没有 `result.json`、镜像 ID 或成功退出码。由于没有成功镜像，按规则未执行 verify，也没有伪造 `hello E3`。

## 与论文方法的差异与限制

论文实验使用模型迭代生成 Dockerfile，本次样例使用课堂 Tiny Greeting；本次服务器使用镜像站固定 FROM digest，低于新版模板默认资源要求，软件源下载也受服务器网络影响。本记录没有宣称论文35个项目的成功率、耗时或镜像体积结果，也没有把组长教师候选回放当作成员2模型生成。

## 证据索引

| 阶段 | 证据路径 | 状态 |
|---|---|---|
| 资源检查 | `work/doctor-member2-20261028/` | 低配适配通过，含警告 |
| 初始失败 | `work/e5-01-member2/iter-01/` | 真实缺 make；采集脚本退出0 |
| 上下文提示 | `work/e5-01-member2/iter-01/prompt-context-driven.txt` | 完整提示已保存 |
| 候选评审 | `work/context-review-member2-20261028.json` | R1-R3 只读信息，人工选择草案1 |
| 候选来源 | `docs/241250096/context-selection.json` | 模型来源未完成，代理草案已标记 |
| 手工构建 | `work/context-build-member2-20261028/` | 网络阻塞，中止；无镜像 |
| 功能运行 | 无 | 未运行，因无成功镜像 |

## 个人完成情况

已交：B-07上下文提示、B-08上下文侧选择记录和三份草案、完整输入哈希、真实构建阻塞日志、个人报告和AI使用边界。未交：真实模型3候选、正式候选构建成功、同镜像隔离运行和成员2最终功能通过证据。
