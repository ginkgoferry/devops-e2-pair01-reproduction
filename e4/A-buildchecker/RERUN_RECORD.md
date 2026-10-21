# A组 E4 独立复跑记录

| 字段 | 首轮 | 独立复跑成员 |
|---|---|---|
| 姓名/学号 | 韩瑞 / 241250087，AI辅助运行 | 241250102；本人提供学号并授权AI辅助运行，未提供姓名 |
| Git提交SHA | `9c911a17953dbfc3b772139ec6816282f9e7dce2` | `9c911a17953dbfc3b772139ec6816282f9e7dce2` |
| 工作区 | 干净 | source.json状态为空，changed_inputs为{}；运行后仍干净 |
| 命令与参数 | `make MIN_MEM_GIB=1.5 all` | `make MIN_MEM_GIB=1.5 RUN=work/member-241250102-20261021T054202Z all`；仅显式指定新证据目录 |
| 资源条件 | 华为云2核、2 GiB标称/1.7 GiB可见；韩瑞转达助教确认允许 | 同服务器，2核、1.7 GiB可见、69.4 GiB可用磁盘；有效门槛1.5 GiB |
| 证据绝对路径 | `/root/241250087/buildchecker/e4/A-buildchecker/work/20261021T033111Z-402220ea` | `/root/241250102/buildchecker/e4/A-buildchecker/work/member-241250102-20261021T054202Z` |
| 环境自检 | 适配门槛通过，默认3.5 GiB失败保留 | problems为空；COURSE_SERVER；本人本地Git身份为241250102 |
| 容器测试 | 13 passed | 13 passed in 0.18s |
| 宿主机脚本测试 | 9项通过 | Ran 9 tests，OK |
| smoke/trace | 退出0，输出1，config.h成功打开 | make/app均退出0、输出1，openat成功，passed=true |
| 密钥扫描 | 未发现问题 | 源码、暂存区、日志、历史及镜像检查退出0，未发现问题 |
| 假Key检出/清理复扫 | 退出1/0，值脱敏，临时工作区干净 | 未跟踪/暂存均退出1，清理复扫0，脱敏且临时工作区干净 |
| 总退出码 | 0 | 0 |
| 结论 | 首轮适配配置技术验证通过 | PASS_ADAPTED；8项技术对照全部通过 |

执行时间为2026-10-21 13:42（北京时间）。本次在241250102的新目录通过组内Git bundle重新克隆并显式检出同SHA，origin指向本组GitHub地址；使用同一服务器及Docker缓存，镜像名为e4-buildchecker:241250102。参与方式为本人授权AI执行个人复跑，未声称本人逐条手工输入命令。

组内技术对照：same_base_sha、same_changed_inputs、same_resource_policy、same_toolchain、same_smoke、same_runtime_policy、both_positive_controls、both_complete均为true，比较命令退出0。镜像ID不同，但工具清单逐字节一致、测试数量及冒烟结果一致。

原始summary.json和comparison.json中程序默认的成员验收待确认字段原样保留；用户身份来源及AI参与方式在本记录和provenance.json另行说明，不把技术脚本结果当作组长或教师的评审签字。详细证据、哈希及恢复方法见[个人复跑报告](MEMBER_241250102_VALIDATION.md)，首轮原始索引见[服务器首轮记录](SERVER_VALIDATION_20261021.md)。
