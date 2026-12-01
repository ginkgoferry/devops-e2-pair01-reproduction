# E13–E14 公共起点

执行计划见根目录 B_GROUP_ASSIGNMENT.md。新增文件来自教师实验包，原始哈希见 PROVENANCE.json；后续适配单独提交，不覆盖 E11/E12 或成员已有实现。

已同步E10–E12最终main `e4fb741c312eb1f4bfef1b3295f8f3cd03c980aa`；该阶段现场联调和技术签收已完成，公共起点可继续整合。E13 配对实际项目 C1–C8、教师隐藏测试与双方签收完成前，E13 门禁保持待完成，v0.9-rc 不发布。

成员1维护项目/修复适配与 MDFixer；成员2维护报告交接、消费/API 和日志扫描；组长维护 DRAFT、Compose、调度、超时隔离与 CI。各人从本起点建立计划中的个人分支，使用独立 work 和端口。

教师参考入口为 compose.yaml、service.py、orchestrate.py。云端仅在本地绑定端口，经 SSH 转发；只有 DRAFT 可访问 Docker socket。样例预跑、现有 clib 技术预跑和双方正式交叉验收分别记录。

## 服务器复跑

Linux仓库根目录执行，镜像使用本人已验证标签。组长端口基数28080，成员1建议38080，成员2建议48080；基数加1至4依次为BuildChecker、EChecker、DRAFT、MDFixer。

```sh
export E14_ROOT="$PWD" E14_IMAGE=course-e11e12:241051006
export E14_UID="$(id -u)" E14_GID="$(id -g)" E14_DOCKER_GID="$(stat -c %g /var/run/docker.sock)"
export E14_PORT_BASE=28080
export E14_BUILDCHECKER_PORT=$((E14_PORT_BASE+1)) E14_ECHECKER_PORT=$((E14_PORT_BASE+2))
export E14_DRAFT_PORT=$((E14_PORT_BASE+3)) E14_MDFIXER_PORT=$((E14_PORT_BASE+4))
docker compose -f labs/e13e14/compose.yaml -p e14-241051006 up -d --wait
python3 labs/e13e14/orchestrate.py --request data/integration-sample/e12.json --out work/e14-sample-new
```

先按E11/E12准备个人data。成员替换本人学号及独立端口，不改他人的Compose项目。实际项目沿用profile=clib-e3-posix及原C0/C1/C2；准备请求见labs/e11e12/prepare_clib_integration.py。组长故障预检入口为leader_checks.py，--scope区分sample和clib-self-preflight；不能把自检填为对方已签收的C1–C8。

RPC角色调用复用原A检测和B修复；只有DRAFT可创建原生工作容器，工作容器使用本任务实际image_id且network=none。控制服务用独立Compose网络通信，端口只发布到127.0.0.1。各控制进程默认0.5CPU/256MiB；旧4GiB资源门槛不变，低配结果单列。

结束前先保存config、ps、inspect与logs，再执行仅本项目的compose down；日志使用scan_runtime_logs.py单独扫描。E12共享API由另一项目管理，不随本项目停止。

## 12月2日后续

E12最终版本及成员1准备交付已整合；组长新增health回归和leader_service_fault.py。后者必须传入本人--project，只对当前ROOT的EChecker做停机恢复，保存长任务健康、原SHA和新job证据。完整122项测试和实测见组长后续整合记录，正式配对C1–C8及教师门禁保持待完成。
