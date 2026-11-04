# A 组 E6 提交索引

- [实验报告](e6/A-buildchecker/templates/实验报告.md)：环境、实现来源、图和原始证据对应关系。
- [复跑说明](e6/A-buildchecker/README.md)及[验收记录](e6/A-buildchecker/templates/验收记录.csv)。
- 云端实测源码：`495b129f5414cf872f482e4a5c91809a81f3f593`；重建镜像后 26 项测试全部通过。
- 修复前精确检测到 `MISSING(main.o, config.h)` 和 `REDUNDANT(main.o, unused.h)`；修复后结果为空，只有输入副本的 Makefile 哈希改变。

原始日志、输入、图和两轮报告随提交包放在 `e6/A-buildchecker/work/`。Git bundle 保留实测源码和报告提交。E7 与 CI 尚未执行。
