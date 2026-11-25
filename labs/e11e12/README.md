# E11–E12 公共起点

从课程 DevOps_E11_E12 增量导入，保留仓库已有 labs/e8e10、run_lab.py 和 E7 工作流。模板在 templates/，导入原始哈希见 IMPORT_SOURCE.json。

在 Linux 服务器、本人克隆及数字学号 Git 身份下执行：

```sh
python3 run_e11e12.py build  # 已有本次验证镜像且环境未改时可省略
python3 run_e11e12.py test
python3 run_e11e12.py prepare  # 每个新克隆一次，已有 data/integration-sample 时保留
python3 run_e11e12.py run --request data/integration-sample/e11-b.json --out work/e11-b-01
python3 run_e11e12.py run --request data/integration-sample/e12.json --out work/e12-01
python3 run_e11e12.py serve --port 8081
```

每次运行换新 work 子目录。API仅绑定宿主本地端口，A/B访问使用SSH转发；不新增公网端口。data/work 不进Git，归档时保留真实输入、内部Git历史、候选来源、请求响应和原始日志。

当前是参考样例公共基线。后续须按 B_GROUP_ASSIGNMENT.md 完成：真实项目目标/验证配置、DRAFT镜像向检测与复验交接、B侧独立消费A报告、E12真实HTTP及组间联调。参考样例及CI不计个人E10–E12任务全部完成。
