# A组 E4 交接

## 另一名A组成员

1. 与首位执行者约定已推送的分支和完整源码SHA，在本人学号目录从本组远程仓库重新克隆。
2. 在该克隆内设置本地user.name为本人学号、user.email为“学号@localhost”，不要设置共享的全局身份。
3. 进入e4/A-buildchecker执行 `make MIN_MEM_GIB=1.5 doctor` 及 `make MIN_MEM_GIB=1.5 all`；本组2 GiB配置已由韩瑞转达助教确认允许，同时保留默认3.5 GiB自检失败记录。
4. 保存成功work目录、源码SHA和工具清单，完成假Key检出、清理与复扫。
5. 与另一名成员对照结果，填写RERUN_RECORD.md。E4不要求个人分支、提交、推送或PR；work默认不进入Git。

不得修改或删除其他成员的镜像、容器和证据。与B组的README互查另见CROSS_CHECK.md，不代替A组内部独立复跑。

完整步骤及官方模板差异见TA_ALIGNMENT.md。E4只验证服务工程环境，E5按自己的要求重新生成完整跟踪与分析证据。

## 本轮固定输入

已实测代码为 `9c911a17953dbfc3b772139ec6816282f9e7dce2`。另一名成员先取得本组仓库，再执行 `git checkout 9c911a17953dbfc3b772139ec6816282f9e7dce2`，保证与首轮完全一致。Hanrui转达助教已允许2 GiB配置，复跑命令为 `make MIN_MEM_GIB=1.5 all`。

从同一私有GitHub仓库直接克隆受网络或认证限制时，可使用服务器中组内转运的 `/root/241250087/e4-setup/research-repo.bundle` 恢复同一版本，随后把origin设置为本组真实地址，并明确记录Git bundle转运方式；它包含本组完整历史，不是原始课程模板目录。

截至2026-10-21，首轮和241250102本人授权AI辅助的个人新克隆复跑均已填写RERUN_RECORD.md；两轮完整流程退出0，8项技术对照通过。原始证据和本地备份见MEMBER_241250102_VALIDATION.md。后续其他成员可沿用本指南，不覆盖既有证据；个人运行无需创建PR。
