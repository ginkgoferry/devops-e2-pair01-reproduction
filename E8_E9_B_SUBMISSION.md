# B组 E8—E9 最终交付

完成日期：2026年11月16日。范围：MDfixer受限教学配置下的固定报告、三种风格候选及验证；E10正式验收后续执行。原计划11月12—15日，实际收尾日期如实记录。

## 三人交付与版本

|人员|个人贡献|已合并PR|
|---|---|---|
|组长241051006|公共导入、版本/路径前置检查、依赖去重、12项独立测试、CI、审查及最终服务器验收|#30、[#31](https://github.com/ginkgoferry/devops-e2-pair01-reproduction/pull/31)|
|成员1 241250099|E8基线/RD-only、direct/mixed结构保持，3项独立测试；三种风格输入和验证材料|[#32](https://github.com/ginkgoferry/devops-e2-pair01-reproduction/pull/32)|
|成员2 241250096|真实旧报告、未知目标与原子拒绝、macro、副本应用及共享变量影响，8项独立测试|[#34](https://github.com/ginkgoferry/devops-e2-pair01-reproduction/pull/34)|

原始作者和提交保留；组长按授权同步main、合并并复跑，不计作成员本人执行。个人历史实测版本和10/19/27项测试数保留，不追改为最终30项。成员2按11月16日实际交付记录，未回填截止日期。

最终服务器实测源码：`fd89a1ccc4d92dd0d5de3775600167636c8c664d`；干净独立目录：`/home/s241051006/241051006/e8-e9-final-20261116`。后续只补文档；最终打包main及CI SHA在包内 `SUBMISSION_VERSION.txt`、`SOURCE_REVISIONS.json`、`EVIDENCE/ci/final-main/`分别记录。执行文件哈希见 `E8_E9_B_FINAL_STATE.json`。

## 服务器验收

复用镜像 `course-e8e10:241051006`，ID `sha256:ffc70e60086df667c0bcfadea1bb8a3dafc08091826a50a939ff00963ec58e6b`。环境目录与最初构建提交8c43fc7逐文件无差异，保留image inspect和工具锁；运行均禁网、本人UID/GID，挂载仓库到`/course`。实际约1.7 GiB、2 CPU；默认4 GiB doctor仍退出1，未降低默认阈值，不将低配小样例通过写成满足默认资源要求。

|检查|实际结果|原始证据（包内EVIDENCE/final/下）|
|---|---|---|
|三人新增定向测试|组长12、成员1 3、成员2 8，均退出0|work/final/*-tests.log及command/exit-code|
|完整测试|30项，退出0|work/final/all-tests.log|
|E8固定报告|精确MD(main.o,config.h)、RD(main.o,unused.h)，commit绑定C0|work/final-e8/fixed-md-report.json、project/.git|
|E8补丁与拒绝|只补MD，保留RD和recipe；旧报告STALE_REPORT及路径/缺失/目标拒绝符合预期|candidate.patch、patch-plan、expected-failure、leader-rejections|
|E9三种风格|direct增补目标行；macro增补DEPS定义且保留引用；mixed保留HEADERS并增补目标行|work/final-e9/*-input.json、*.patch、*-plan.json|
|副本与源文件保持|所有Patch可应用；macro落在apply-demo；原三个项目干净，recipe/RD保留|work/final-e9/leader-checks.json、apply-demo/|
|共享变量影响|main.o消除MD，同时helper.o新增RD(config.h)，符合独立预期|shared-input/after/impact.json、shared-apply-demo/|
|应用与程序演示|E8及E9三风格共4个副本编译退出0、程序均输出1，原目录未改|work/final/apply-builds.json及apply-build/*/|
|源码/历史及镜像扫描|均退出0|work/final/source-history-scan.log、image-scan.log|

本次复跑使用已合并的 `run_member2_241250096.py`，复用组长三风格断言并补充真实旧报告/共享影响；作为组级复核，不改记为成员2本人新增操作。完整执行脚本在 `EVIDENCE/final/run-final-server.sh`，各命令、退出码、源码SHA、镜像ID及主机信息均保留。

复跑时在新的OUT中执行容器内命令：`python3 -m unittest discover -s labs/e8e10 -p 'test_*.py' -v`、`python3 labs/e8e10/run_member2_241250096.py e8 --out /course/work/新E8目录`及对应e9；容器完整参数见command.json和执行脚本。环境未变化无需重建。

## 输入、补充证据与归档

- E9三种输入报告分别绑定各自原项目HEAD，完整内层.git保留；具体commit见最终状态JSON和原报告。应用副本允许包含候选造成的修改，原输入项目保持干净。
- 成员1最初ZIP保持历史原样；11月16日补充的`macro-baseline.json`、`mixed-baseline.json`及新版文档一起收入最终包，报告commit与原macro/mixed HEAD逐项核对。direct原baseline已有效，不要求改名。
- 三人个人文档入口分别为 `docs/students/学号/e8-e10/`。原始失败、Windows扫描解码失败和权限失败记录保留，不冒充通过。
- 最终包 `B01-E8-E9-20261116.zip`包含当前main、三人原始交付与补充、最终服务器work、各PR及最终main三项CI/artifact、保护快照、版本索引、Git bundle和逐文件哈希。电脑和组长服务器各备份一份。

## 机制与范围

GCC -MM提供固定课堂MD/RD，报告先绑定提交，再筛选MISSING、检查路径/文件/目标、展开受限变量去重、按direct/macro/mixed生成独立diff与计划。对应论文的显式错误定位、风格识别和候选生成；当前正则与简单变量不等于完整声明图/DIS，未实现隐式规则、LLM及论文全量项目实验。

共享DEPS会改变其他消费者的依赖，已实测记录额外RD；本阶段只要求揭示影响，不宣称目标隔离或自动删除RD。git apply --check及副本构建不代替E10的正式接受/拒绝、头文件增量与回滚验收。

## CI与阶段状态

合并均按严格保护正常进行，保留 `e7-a-quality-gate`、`e7-b-quality-gate`、`e8e10-quality-gate`（GitHub Actions App15368）、strict及管理员保护，不使用绕过。每个PR在其最新head三项成功后合并，精确运行/合并快照收录 `EVIDENCE/ci/pr31`、`pr32`、`pr34`；最终main快照另存，避免用旧SHA成功代替最新版本。

**B组E8/E9已完成。** E10仅保存候选、成功/头文件预期和故意失败输入，状态NOT_STARTED。公共CI中A/B E10参考自检不计为个人E10完成；A组E8/E9个人交付也不在本次结论范围。
