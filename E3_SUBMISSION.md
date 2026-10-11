# B组 E3 提交索引

本索引说明B组环境与修复测试基线。A组E3材料已通过PR #10合入main，内容见`A_GROUP_E3_SUBMISSION.md`。提交包汇总双方材料，两个索引分别说明各自成果与验证范围；自动工具实现和E12真实跨组联调属于后续任务。

## 三人工作与版本

| 负责人 | 工作 | 材料 | 固定交付提交 |
|---|---|---|---|
| 成员1 | B-01～B-05：clib C0、失败／成功Dockerfile、功能验证、环境与日志 | `e3/draft/`，个人记录为其中`CONTRIBUTIONS.md`和`AI_USAGE.md` | `737d09a366d0fc2e6a3010b0fe59f08ef89a1c8a` |
| 成员2 | B-06～B-09：固定MD、源码／Makefile、漏重建与clean对照、Macro参考Patch及修复后增量行为 | `e3/repair/`，个人记录为其中`CONTRIBUTIONS.md`和`AI_USAGE.md` | `2790d1a7718726d3e6f1a040c3e821f80e0acd75` |
| B组组长 | B-10～B-12、Implicit扩展：两次头文件更新、.d、候选拒绝恢复、交叉复跑与最终整合 | `e3/verification/`，根目录贡献与AI记录 | `feature/e3-verification`提交历史；ZIP记录最终main SHA |

三人的代码、日志和文档通过分步提交保留；不把AI辅助实现写成本人手工编码。压缩包额外包含`TRACEABILITY/git-history.txt`、`git-stat.txt`和研究仓库Git bundle，供离线查看作者、提交及文件变化；不包含账号凭据或本机`.git`配置。

## 对照PPT的材料

按PPT主题标题定位，避免其页脚编号跳号造成混淆。

| PPT要求 | 本次证据／材料 | 结论 |
|---|---|---|
| 测试基线：固定项目、环境、故障、预期、可重跑命令 | 两成员PINNED、DRAFT ORACLE、固定MD、源码／Makefile哈希、环境及README | 完成 |
| B组清单：DRAFT构建与功能条件、可定位失败 | 缺make日志；参考Dockerfile与修改说明；版本2.8.5、退出0 | 完成 |
| 编译通过：退出0且产物存在 | DRAFT独立构建日志、`container-source-and-executable`检查 | 完成 |
| 功能验证：检查README约定输出与退出码 | `container-functional`：标准输出2.8.5、退出0；stderr更新提示不冒充stdout | 完成 |
| 固定MD和参考修复：依据、补丁风格、行为验证 | 成员2Macro补丁与上游C1一致；修改缺失.c依赖后增量行为更新，不靠clean判修复成功 | 完成 |
| 隐式规则与.d：生成依赖并再次修改头文件 | 组长Implicit扩展两次改version.h均更新；.d含该头文件；make all生成9个二进制 | 完成 |
| 无效候选与恢复 | 候选可应用，但make退出2且有指定标记；REJECT；恢复哈希一致，全构建与功能回归通过 | 完成 |
| 共同信息：SHA、环境、命令、日志、个人贡献 | 本索引、各目录记录和Git历史 | 完成 |
| 人工答案与观察分开，ORACLE来源 | B_GROUP_ORACLE与原始实测日志分别保存 | 完成 |
| 每次新目录，保留失败历史 | 成员runs与组长独立evidence目录；历史失败不重标为通过 | 完成 |

PPT“四种声明风格”是风格对照。本次实际范围是clib Macro及组长Implicit扩展，不宣称对Target／Hybrid做过独立真实clib实验。系统调用跟踪、性能比较和完整上游测试套件没有执行，不用这些未做项目支撑结论。

## 最终整合复跑

| 基线 | 证据目录（相对`e3/verification/evidence/`） | 结果 |
|---|---|---|
| DRAFT独立Docker复跑 | `draft-20261004T090541152360Z/` | 8项检查、7条命令通过 |
| 真实clib修复／Implicit／拒绝恢复 | `20261004T090542361592Z/` | 91项检查、54条命令通过 |
| 原GNU Make小样本回归 | `20261004T090554309101Z/` | 30项检查、23条命令通过 |
| 脚本自身测试 | `python3 -m unittest discover -s e3/verification -p 'test_*.py'` | 9项测试通过 |

每轮记录运行时Git基准与输入哈希；未提交文件通过SHA256标识，不将基准SHA假称为最终提交SHA。最终源码与基线输入哈希一致。历史成员1复跑含网络超时和主动中断，保存在`draft-review-20261004/`并解释原因。

环境分别记录：成员1Windows／WSL2 Docker amd64 Ubuntu22.04；成员2Mac；组长Mac arm64，DRAFT通过linux/amd64容器执行。不同重建镜像ID不同不作为功能不一致；Mac修复结果不等于Ubuntu修复已验证。

## 重跑

从仓库根目录运行：

```bash
# 无Docker小样本
python3 e3/verification/verify.py
# Docker可用，首次需Docker Hub、Ubuntu源及GitHub网络
python3 e3/verification/verify_draft.py --platform linux/amd64
# 成员2独立入口，或指定CLIB_REPO_DIR复用本地克隆
bash e3/repair/rerun.sh
# 组长真实clib入口，需本地上游克隆及libcurl开发文件
python3 e3/verification/verify.py --clib-source /path/to/clib
```

真实clib组长入口通过研究Git历史读取成员2固定交付。ZIP解压目录没有`.git`时，先恢复包内bundle，再在恢复的研究仓库运行：

```bash
git clone TRACEABILITY/research-repo.bundle ../e3-replay-repo
cd ../e3-replay-repo
```

Windows成员`run.ps1`由其自行实测；组长使用跨平台Python入口独立验收，未声称在Windows执行该脚本。E2契约与样例保持历史性质，不用于冒充E3实测。

## 交接与限制

A组后续需要固定C0和配置、环境／镜像、MD报告与Makefile、Patch及行为日志；材料位置已在`e3/verification/HANDOFF.md`整理。尚未发送消息或获得A组确认。B组ZIP只表示上述基线完成，不把`PENDING_A_GROUP`改成虚假的复检通过。

最终ZIP包含最新main的双方成果及本轮状态整理，含全部跟踪的代码、文档和历史证据；不附编译二进制、镜像层或临时克隆。打包版本、远端main基准SHA、文件清单和贡献历史由打包时生成并核验。
