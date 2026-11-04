# E6 A 组：BuildChecker 自动依赖检测

在小组 Linux Docker 主机的干净克隆中设置本地 Git 学号身份。先准备 E4 的 BuildChecker 镜像；没有该镜像时，在 `e4/A-buildchecker` 按 E4 README 构建。以下示例使用 241250087 的标签，其他成员须换成本人镜像标签；每次换一个新输出目录。

```sh
cd e6/A-buildchecker
python3 scripts/lab_cloud.py build --out work/build-01 \
  --base-image e4-buildchecker:241250087 --image e6-buildchecker:241250087

# 缺陷样例：构建成功，检测到问题，命令应退出 1。
python3 scripts/lab_cloud.py e6 --out work/e6-before --image e6-buildchecker:241250087
echo "BEFORE_EXIT_CODE=$?"

# 修复样例：仅改变独立输入副本中的声明，命令应退出 0。
python3 scripts/lab_cloud.py e6 --fixed --out work/e6-after --image e6-buildchecker:241250087
echo "AFTER_EXIT_CODE=$?"

python3 scripts/verify_e6_evidence.py \
  --before work/e6-before/evidence/findings.json \
  --after work/e6-after/evidence/findings.json
```

也可在服务容器中直接执行 `python3 -m buildchecker full-check --fixture /fixture --out /evidence --fail-on-findings`。需要只读输入挂载、可写证据目录与 SYS_PTRACE。云端入口为两轮检测设置禁网、普通用户和资源限制，并记录实际镜像 ID。

结果检查以 `findings.json` 的 `status`、`build_exit_code` 和精确 findings 为准，不能只凭命令退出 1 判为成功。保存的 `actual-graph.json`、`declared-graph.json`、`processes.json`、`trace/` 和 `make-db.txt` 支持逐条复核。详见[实验报告](templates/实验报告.md)。

教学范围：单 Make 进程、每个 recipe 作业一个最终输出、项目内成功只读打开。它不是论文原型，未覆盖递归 Make、描述符跟踪、符号链接或通用构建系统。
