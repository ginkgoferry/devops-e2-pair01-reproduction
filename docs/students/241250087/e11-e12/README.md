# E11/E12 A 侧复跑与报告交接

2026-12-01 已完成 A 客户端到 B 共享 API 的新任务五阶段现场检查，见 [现场联调记录](E12_现场联调_20261201.md)。本轮等待 B 方核对签收，未将双方签收标为完成。

2026-11-29 接收 B 实际镜像后的最新复核及根目录导出方法，见 [A 组复核记录](E12_A组复核_20261129.md)。下述镜像和 work 路径保留为 2026-11-28 阶段交付的复跑说明；跨组回传使用新复核记录中的镜像与导出报告。

运行环境：Linux、Docker、Git、Python 3。所有命令在研究仓库根目录执行；Git 本地身份使用本人学号，源码须已提交且工作区干净。work 每次使用新目录。

## 准备镜像与真实项目

优先加载随交接提供的实际镜像，然后核对不可变 ID：

```sh
sha256sum A-clib-image_241250087_20261128.tar.gz
gzip -dc A-clib-image_241250087_20261128.tar.gz | docker load
docker image inspect course-a-e10e12:241250087 --format '{{.Id}}'
```

归档 SHA256：`10fe96d1c989aff3fe69188fa2ef40b13726d9b37173be84cdc42387b255be5f`。
镜像 ID：`sha256:f4076132adf634001f24539518cb6ce31adb854d8aa073ac82f8a0e95967b336`。

重建可使用 `docker build -f labs/e11e12/Dockerfile.a241250087 -t course-a-e10e12:241250087 .`；它依赖既有 E8/E9 基础镜像，安装 libcurl 开发依赖，包仓库变化可能产生不同镜像。重建后记录新 ID，不声称与归档镜像相同。

```sh
mkdir -p data work
git clone https://github.com/clibs/clib.git data/clib
git -C data/clib cat-file -t 29b81162e796c6efa45d2ad42db8b191a04f771f
git -C data/clib cat-file -t 2e8f12fe76f21fb5f0fb09338f06743a17a7592e
git -C data/clib cat-file -t 99a5d33a1b597267b22374edd5b0eef9ce3d1275
python3 run_a_e10_e12.py tests --out work/a-tests-new
python3 run_a_e10_e12.py e10 --out work/a-e10-new
python3 run_a_e10_e12.py e11 --out work/a-e11-new
python3 run_a_e10_e12.py clib --out work/a-clib-new
python3 run_a_e10_e12.py api --out work/a-api-new
```

离线交付还提供 clib-a-source.tar.gz；解到 data/ 后得到 data/clib。其原始 commit/tree 均经 Git SHA 校验，但仅保留固定版本和浅边界，不是完整上游历史。研究仓库的 source.bundle 与该项目历史不同。

## 给 B 组的输入

使用最终证据 `work/a-clib-02/evidence/`。每个 C0/C1/C2 目录提供 full-check.json、incremental-check.json、incremental-check.sha256、incremental-report.json、comparison.json。完整动态图、Make 数据库、进程和 trace 位于 incremental/full 与 reference/full；没有预编译依赖绕过跟踪。

修复原始 COMMON_SRC 缺失请选择 base=C0、target=C0；跨提交对照为 C0→C1、C1→C2。C1 已包含上游 COMMON_SRC 修复，不能把它标成原始 C0 缺失。报告只向 B 修复器投影 clib-configure；完整检测保留所有实际输出目标。

封装版本 e11e12-1；payload 版本 e8e10-1，profile=clib-e3-posix，configuration_id=clib-posix-default。以实际完整 commit、job_id、trace_id、镜像 ID 和 SHA256 为准。artifact:// URI 相对于本轮 evidence 根目录解析，转交时同时包含引用文件。

`a_handoff.py` 提供接收前校验：在相同 Python 路径环境内运行，传入 --report、--sha256、--commit、--image-id；哈希应从独立交付清单读取。旧 commit、错误 schema/kind、payload commit 不一致、镜像不一致及内容篡改必须拒绝。

本轮镜像是 A 侧独立检测环境。正式 E12 需要 B 组给出 DRAFT execution_image_id 及其包含检测工具的可执行镜像，再由双方确认同镜像执行或把 A 检测模块装入该镜像后重新生成报告。当前不能将两个不同 image_id 的运行记成同镜像验收。
