# A 组 E5 提交索引

从 [E5 实验报告](e5/A-buildchecker/templates/实验报告.md) 开始核对进程、依赖与原始证据行。[复跑说明](e5/A-buildchecker/README.md) 提供云主机命令；[验收记录](e5/A-buildchecker/templates/验收记录.csv) 区分已完成的 E5 和后续阶段。

服务器实测源码：`94c83be7348d2a2008a1e7d4b45f0514d8aad653`。本次 clean build 和程序运行成功，输出 `1`；`main.o` 的缺失依赖为 `config.h`，冗余依赖为 `unused.h`。

原始证据随提交包放在 `e5/A-buildchecker/work/e5-01/`，包括输入副本、七份原始进程 trace、Make 数据库、程序输出、命令、退出码和哈希。压缩包内的 Git bundle 保留实测提交与报告提交，可在没有远端网络时恢复。
