# B组组长：完成状态与后续交接

## 已固定的输入

- 上游项目：`https://github.com/clibs/clib.git`。
- C0：`29b81162e796c6efa45d2ad42db8b191a04f771f`。
- 上游宏修复C1：`2e8f12fe76f21fb5f0fb09338f06743a17a7592e`。
- 成员1最终交付：`737d09a366d0fc2e6a3010b0fe59f08ef89a1c8a`，已验收并合入main；DRAFT独立复跑日志与输入哈希见提交索引。
- 本次成员2交付：`2790d1a7718726d3e6f1a040c3e821f80e0acd75`。PR #8已验收并合入main，合并提交为`f12d0bf4fcf6c7faad729d14bb340ec29634ab7f`；组长分支已同步该版本。旧交付的日志保留为历史证据，不修改为新版本结果。
- 组长参考答案：`fixtures/clib/oracle.json`，来源`B_GROUP_ORACLE`；实测日志另存于每次独立证据目录。

## 给组内／后续A组复核的材料

| 内容 | 文件或证据入口 | 核对点 |
|---|---|---|
| 固定源码、配置与预期 | `fixtures/clib/oracle.json`、本次`environment.json` | C0和关键文件哈希一致；实际环境为Mac，不冒充Ubuntu |
| 成员2宏修复 | 本次`member-inputs/fix.patch`、`member-delivery.json` | 改`.c`时能更新行为；修复后Makefile等于上游C1 |
| 组长Implicit参考修复 | `patches/clib-implicit.patch`、本次`commands.json`和`snapshots/` | 在宏修复后应用；`.d`包含`src/version.h`；两次改头文件不clean均更新版本 |
| 无效候选拒绝与恢复 | `patches/clib-invalid.patch`、本次`clib-candidate-decision.json` | 补丁可应用；构建退出2且有失败标记；恢复哈希一致，构建和测试通过 |
| 一键复跑 | `README.md`、`verify.py --clib-source <本地上游克隆>` | 在新临时副本执行，不覆盖旧证据 |

本次修复与验证限定默认POSIX配置，功能断言关注`clib-configure`，另检查Implicit扩展后及恢复后的`make all`；DRAFT参考环境样本单独验证`clib -V`。不声称运行完整上游测试套件、自动MDFixer／DRAFT、Linux跟踪或性能实验。宏修复和Implicit扩展分开记录，不把参考答案当检测器输出。

## B组完成状态

成员1B-01～B-05、成员2B-06～B-09、组长B-10～B-12及Implicit扩展均有对应材料和验证记录。贡献由本人记录与Git提交交叉定位，不替其他成员编写人工确认。最终提交入口、证据与PPT对照见仓库根目录`E3_SUBMISSION.md`。ZIP由最终main导出，精确SHA记录在压缩包`SUBMISSION_VERSION.txt`，不把预先写在文档里的SHA冒充最终合并SHA。

## 后续范围（不计为本次B组未完成）

- **A组**：E3测试基线已通过PR #10合入main，提交入口为`A_GROUP_E3_SUBMISSION.md`。这是A组基线交付，不等于A组已完成对B组补丁的独立复检；真实数据联调按E12推进。
- **统一修复环境**：修复基线是Mac实测，尚未在Ubuntu补跑；DRAFT参考环境已在Ubuntu容器通过。这两个结论不混用。Linux跟踪／性能比较前再固定统一配置。
- **后续工具实现**：E5自动DRAFT及E8自动MDFixer不由本次参考Dockerfile或Patch代替。
