# E7 A 组：BuildChecker 验证

从干净的仓库克隆运行。先按 E4 说明准备基础镜像；在已有 E4 镜像的 Linux 云服务器上执行：

```sh
python3 -m unittest discover -s e7/A-buildchecker/tests -v
cd e6/A-buildchecker
python3 scripts/lab_cloud.py build --out work/e7-build-01 \
  --base-image e4-buildchecker:241250087 --image e7-buildchecker:241250087
cd ../../e7/A-buildchecker
python3 scripts/run_e7_a_gate.py --image e7-buildchecker:241250087 --out work/gate-01
```

把镜像标签换成本人标签；每次选用新的输出目录。验收脚本固定使用已检查的镜像 ID，以普通用户运行并禁网。场景输入是独立副本，保留原样例。结果见 `work/gate-01/gate-result.json`、`results.csv` 和各场景目录。故障案例返回非零是预期行为，门禁只有在报告状态、退出码和精确发现均符合预期时才通过。

CI 入口为根目录 `.github/workflows/e7-a-quality-gate.yml`，归档成功或失败时的输出，保留 14 天。分支保护配置和合并示范边界见 [MAIN_PROTECTION.md](MAIN_PROTECTION.md)。
