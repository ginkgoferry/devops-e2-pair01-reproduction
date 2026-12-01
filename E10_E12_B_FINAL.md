# E10–E12 B组最终技术验收

日期：2026-12-01。整合实测源码 `65c0b3acd740e7a81669d3d6460c04ea5215e331`；最终 main 合并 SHA、对应 CI/run/artifact 见提交 ZIP 的 `TRACEABILITY/final.json`。文档提交与受测代码的逐文件对应见同目录版本校验记录。

- 保留 #38、#39、#40、#42 的原始提交和三人个人证据，统一由整合 PR 正常进入 main，保持原四项必需检查、strict 和管理员约束。
- 新 Linux 克隆完整测试 **40+68=108 项通过**；三人 E10 实验、固定样例 E11-A/B/E12、mixed、真实 clib E11-B/E12 CLI/API 及报告独立消费均通过。
- 本轮7组生产结果 **12,105项产物**重新校验SHA和大小；1,332份运行日志/JSON等文本扫描无命中。各任务使用自身DRAFT镜像，禁网、只读根文件系统、退出码和清理证据保留。

## A/B现场联调

A组回传原包SHA256：`502041db22ecac0c5cdf65308040fcdf5edf0b871a992d1508da08e5118306d8`。包内128项清单和ZIP CRC通过，原包及原始A确认未改写。

现场服务源码d94d69f，作业 `job-ad1068d7ca6a4ac1a4d4a8314f558039`，trace `trace-6112369f919a4b66b18405a2bc5aab84`，本轮镜像 `sha256:dad9db02f43e5cdac245e9269d6452cc28362a854a090068e9040840f901363d`。B核对服务器全部4,354项产物、A下载27份原件和46目标完整图对照。A已在原包记录技术确认，B由Codex按组长授权执行复核；联合记录为技术签收，不代写教师验收或手写签名。

整合版再次消费A本轮报告，输入SHA `be7c233251b817cdd25fb096f1655866a39b903a941d7bb7a116292213ecaa31`，六项checks全True；独立A完整clean-build复检通过。目标clib-configure的MD **30→0**、RD保留8；原clib209个跟踪文件不变。其他目标仍有138项MD，完整发现保留，修复结论限于既定目标。

最终整合版另行完成C0→C1 API作业 `job-3f7cfe12c47741e08777ad83ec186a56`，trace `trace-9978526f95374f9da409c94f2e107844`；86条HTTP记录覆盖提交、幂等、冲突、非法请求、未完成、边界及下载，文件/清单/响应头哈希一致。下载报告再次独立消费通过。该任务是B技术回归，与上面A本人现场作业分别记录。

## 要求与证据

|依据|落实与证据|
|---|---|
|E10 PPT 10–17、21；B手册§3–12|三次事务gate/results、接受后五项checks、两类拒绝和字节副本；另有残留MD、编译失败、头文件变化失败。新work/final/e10-*及既往本人原始归档|
|E11 PPT 10–17；手册01|真实两轮DRAFT、固定MD、direct/mixed/clib、实际镜像及动态重检。work/final/classroom-e11-b、e11-mixed、clib-e11-b|
|E12 PPT 2–11、18、21；手册02/03|基线/目标、当轮报告/输入SHA、五阶段、同镜像、真实C0/C1/C2。work/final/clib-e12、api-clib及既往C1→C2记录|
|E12 PPT 13–19；手册02|A通过受限SSH访问共享API；原始请求/响应/下载、B独立消费及技术签收。final-20261201下receipt与work/final/a-live-*|
|E10 PPT 18–21；手册04|保留旧门禁及e11e12-integration，验证最终head并正常受保护合并；CI原始artifact和源码bundle随最终ZIP保存|
|B-01～B-15文档与归档|三人报告/ADR/AI/CSV、接口映射、候选来源、完整Git历史、源码和image_id；双端备份与全文件哈希随ZIP保存|

## 复跑与边界

复跑命令见 `labs/e11e12/README.md` 及 `final-20261201/final-acceptance.json` 的执行清单；A原件复核脚本为本人目录 `verify_live_receipt.py`。新克隆先配置数字学号、prepare生成样例，真实clib使用归档data中的原完整SHA和候选，每次使用新OUT。data/work原始归档保留内部.git及失败日志。

首次独立A重检脚本误复用已有runtime输出目录，未运行生产阶段；换a-runtime新目录后通过，失败日志保留。Mac完整测试受Clang依赖路径和沙箱绑定端口限制，本轮完整108项结论来自Linux。默认doctor仍因约1.7GiB低于4GiB而失败，未修改课程阈值；本报告只确认现有低配实测结果。临时最终API已关闭，原共享API及成员服务保留。本阶段归档不含E13–E14实现。
