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

组长PR #39在公共基线上增加DRAFT同镜像执行：E11-B/E12的检测、扫描、补丁、验证及动态重检使用返回的image_id，每次保存实际容器Image、命令与退出码。调用仍使用上述入口，宿主路径由E11E12_HOST_ROOT传入，工作容器禁网且不持有Docker socket。

新样例候选明确安装git/strace；旧样例缺少检测工具时会失败，须保留旧证据并在新克隆prepare，或另存有来源记录的适配候选。独立消费正式同镜像报告时显式传入 `consumer.py --image-id`，参数与报告字段必须匹配。重启回收仅处理本任务CID及owner标签均匹配的容器。

个人命令、样例与实际版本见 `docs/students/241051006/e11-e12/个人报告.md`。真实项目配置、A组实际报告与正式组间验收仍需交接；参考样例不计为外部真实项目通过。

成员2独立交接下载：`python3 labs/e11e12/fetch_handoff.py --url http://127.0.0.1:18083 --job job-实际编号 --target 完整SHA --out work/a-handoff-新目录`，通过清单、文件及响应头哈希校验后交给consumer。报告指定镜像时自动使用该镜像，不能因漏传参数回退编排器。

真实项目沿用E3 clib C0/C1/C2，配置见projects/clib.json；prepare_clib.py从已有完整上游克隆校验原SHA/祖先关系及旧哈希。B独立消费支持`--profile clib-e3-posix`，报告需声明相同profile和执行镜像。B目标动态复检的预处理及范围见clib_recheck_prepare.py。

## clib公共E11-B入口

组长已接入公共pipeline/API。准备已有上游历史到data/clib-source，成员2已交付的B固定输入到data/recorded-b-input.json；在本人Linux克隆执行：

```sh
docker run --rm --network none --user "$(id -u):$(id -g)" -e HOME=/tmp \
  -e PYTHONPATH=/course/labs/e11e12:/course/labs/e8e10:/app \
  -v "$PWD:/course" -w /course "course-e11e12:$(git config --local user.name)" \
  python3 labs/e11e12/prepare_clib_leader.py --source /course/data/clib-source \
  --fixed-input /course/data/recorded-b-input.json --out /course/data/clib-leader
python3 run_e11e12.py run --request data/clib-leader/e11-b.json --out work/clib-e11-b-01
```

请求增加`profile=clib-e3-posix`和`broken_dockerfile`。准备脚本固定C0修复输入，保存来源及哈希；原Git提交不增加Dockerfile，环境故障文件只叠加到独立构建上下文。CLI/API使用同一调度，四阶段为draft→fixed-md→repair→recheck。原recipe、RD和上游源文件保留。

该profile的E11-A/E12明确返回A_ADAPTER_REQUIRED，不把B目标复检当作A整项目clean-build检测。A侧clib全量/增量适配、实际报告及正式五阶段验收仍待交接；data/clib-leader/e12-pending.json仅记录原C0→C1比较约定，不能作为成功验收。已有classroom五阶段路线保留。

11月27日三人整合后完整测试为40项E8—E10与45项E11/E12，当前B侧阶段结果见组长个人报告及evidence-index.json的b_group_integration_20261127。成员1的mixed输入可用prepare_member1.py生成；原三人个人记录保留，正式clib E12仍待A。
