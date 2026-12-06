# A 组 E13 交换项目

提供者：241250087。项目源自课程双 C/Make fixture，新增独立提交的 include/a_feature.h、include/a_leaf.h 和对应程序表达式，C1 在已有 feature 头中增加间接 include，预期引入新的叶头 MD。不是原样教师样例互换。

```sh
git clone e13/A-project/history.bundle data/a-e13-project-v2/repo
git -C data/a-e13-project-v2/repo checkout f6f19e9e76aceeb8419cc9e7e036c6bb1cf1fd75
```

C0：`9aad06b99284b6a9199bb8badd13bd5b47dc2772`；C1：`f6f19e9e76aceeb8419cc9e7e036c6bb1cf1fd75`。完整来源、配置、候选 SHA 和限制见 project.json。候选与请求复制到 data/a-e13-project-v2，C1-fast.json 使用 candidate.fast.Dockerfile。

编译参数固定 -O0，输出为1；修改 config.h 的 VALUE 为2后，正确增量构建应输出2。C1 main.o 实际依赖应包含 main.c、config.h、include/a_feature.h、include/a_leaf.h；修复前3项头文件 MD，unused.h 为 RD。只修复声明，保留 RD 和源文件。

候选使用与历史实验相同的固定 Python 镜像摘要，显式使用镜像源及 Debian 下载镜像；未改变编译参数或程序语义。原始下载源超时日志与新运行分别保留。默认资源门槛未降低；本轮云主机低配和控制进程 UID=0 单列，不能据此声称普通用户部署已验收。

当次 A/B 报告、原始 trace、独立 SHA 和执行身份随阶段交接包提供。请 B 在约定的本轮目标和配置上消费新报告，并补充其执行记录与签收；E12 老报告不替代本轮交付。
