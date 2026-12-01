# E13–E14 公共起点

执行计划见根目录 B_GROUP_ASSIGNMENT.md。新增文件来自教师实验包，原始哈希见 PROVENANCE.json；后续适配单独提交，不覆盖 E11/E12 或成员已有实现。

依赖当前 B 组整合提交 d94d69f；E10–E12 现场联调及签收尚待完成，本分支不代替其合并或验收。E13 配对实际项目 C1–C8、教师隐藏测试与双方签收完成前，E13 门禁保持待完成，v0.9-rc 不发布。

成员1维护项目/修复适配与 MDFixer；成员2维护报告交接、消费/API 和日志扫描；组长维护 DRAFT、Compose、调度、超时隔离与 CI。各人从本起点建立计划中的个人分支，使用独立 work 和端口。

教师参考入口为 compose.yaml、service.py、orchestrate.py。云端仅在本地绑定端口，经 SSH 转发；只有 DRAFT 可访问 Docker socket。样例预跑、现有 clib 技术预跑和双方正式交叉验收分别记录。
