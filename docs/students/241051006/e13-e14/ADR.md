# ADR：四角色HTTP与同镜像执行

- 决策：复用维护中的E12流水线，增加可选runtime_factory/draft_builder；原默认入口保持。
- 原因：教师四服务参考仅覆盖固定样例；现有clib检测/修复、同DRAFT镜像和严格消费必须保留。
- 边界：BuildChecker/EChecker/MDFixer经HTTP分工，原生操作委托只有DRAFT可访问的Docker执行器。四个控制服务与临时禁网工作容器分别记录，不宣称原生编译在控制镜像执行。
- 身份：每轮来源SHA、job/trace、报告SHA及实际执行image_id贯穿；同任务不能换镜像，错误角色/跨目录/跨任务响应拒绝。
- 资源：控制进程默认0.5CPU/256MiB，原生工作容器沿用已有参数；云机低配结果与默认4GiB门槛分列。
- 发布：E12尚待签收，PR43叠在成员2整合分支，PR44叠在公共起点；不提前合并main或发布RC。
