# B组组长：交接与未完成项

## 已固定的输入

- 上游项目：`https://github.com/clibs/clib.git`。
- C0：`29b81162e796c6efa45d2ad42db8b191a04f771f`。
- 上游宏修复C1：`2e8f12fe76f21fb5f0fb09338f06743a17a7592e`。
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

本次修复与验证限定默认POSIX配置，功能断言关注`clib-configure`，另检查Implicit扩展后及恢复后的`make all`；不声称运行完整上游测试套件、自动MDFixer、DRAFT、Linux跟踪或性能实验。宏修复和Implicit扩展分开记录，不把参考答案当检测器输出。

## 仍需交接／确认

1. **成员2**：五项反馈已修正，PR #8已合并；组长以最终SHA独立复跑。成员2交付已验收，不代表整份B组作业已经完成。
2. **成员1**：交失败／成功Dockerfile、实际日志、镜像ID和容器功能验证结果。组长收到后复跑，当前没有这些独立验收结果。
3. **组内评审**：成员1或成员2复核组长分支；相关PR尚未代开或合并。
4. **A组**：交接材料已整理，但未发送、未获得独立确认。E3可先各自准备基线；真实数据联调按PPT在E12推进，不把该项包装成已经完成。
5. **最终B-12**：汇总本人已确认的贡献／AI记录，核对合并后的源码版本，完成全套复跑和最终ZIP。尚未打包，以免把未验收材料当最终版本。

Ubuntu原约定配置仍未执行；若后续要在统一Linux配置上验证或跟踪，先固定环境再补跑并保留新日志。E3 PPT允许在Mac观察构建行为，本次不因此强制开云主机。
