# 241250087：A 组 E8 / E9 复跑

在 Linux 云主机的新克隆中，用本地 Git 身份配置本人学号和邮箱，检出报告列出的完整源码提交，确认工作区干净。先准备本组 E7 BuildChecker 镜像；其他同学应把镜像标签换成本人实际标签。每次使用新的输出目录。

```sh
python3 run_a_241250087.py build --out work/a-build-new \
  --base-image e7-buildchecker:241250087 --image course-e8e10:241250087
python3 run_a_241250087.py tests --out work/a-tests-new
python3 run_a_241250087.py e8 --out work/a-e8-new
python3 run_a_241250087.py e9 --out work/a-e9-new
```

个人入口实现新版详细手册的逐步路线；保留原有 `run_lab.py` 和其他同学的脚本。环境以 E7 本地镜像为起点，覆盖教学包中的 BuildChecker 服务文件；构建时不联网，并核对父镜像实际 ID 和层前缀。运行时固定镜像 ID、禁网、UID 10001（root 宿主机回退）、2 CPU、1 GiB 和 256 PID。仓库源码只读挂载，仅 work 挂载可写。

检查 E8 的 baseline、incremental、buildchecker 和 indirect-extension；检查 E9 的 baseline、C1/C2/C3、各版本构建日志、输入快照和 history.bundle。每个目录都有 invocation.json、command.json、stdout/stderr、exit-code.json 和 sha256.json。内部项目 .git 不进入提交包；可用同目录 history.bundle 恢复原始提交，不需要伪造新的项目版本。

个人入口只运行 E8/E9。共享 CI 会按原工作流执行其他轨道和 E10 教学回归，这不代表个人 E10 报告或计时实验已经完成。
