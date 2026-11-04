# E5 A 组：BuildChecker 单次复现

入口：[实验报告](templates/实验报告.md)、[验收记录](templates/验收记录.csv)。
提交包中原始证据位于 `work/e5-01/`；该目录按课程约定不进入 Git。

在小组 Linux 云主机上，从自己的 Git 克隆进入仓库根目录。设置本仓库的 Git 用户名为本人学号，确认工作区干净，并准备 E4 的 BuildChecker 镜像。可使用已验证的 E4 镜像，或在 `e4/A-buildchecker` 按 E4 README 执行 `make build`，把生成的镜像名传给下列命令：

```sh
cd e5/A-buildchecker
python3 scripts/lab_cloud.py e5 --out work/e5-rerun-01 --image e4-buildchecker:<学号>
```

把 `<学号>` 替换为镜像标签中的实际学号。每次指定一个新的输出目录。运行器把镜像标签解析成镜像 ID，复制仓库中 E4 的 MD/RD 样例，保存输入、命令、完整 trace、Make 数据库、退出码及 SHA256 清单。

复核顺序：读取 `runner/exit-code.json` 和 `evidence/program-output.txt`；再用 `evidence/trace/t.*` 与 `evidence/make-db.txt` 对照，具体证据行见实验报告。这里只执行 E5 的一次原始复现和人工判读。
