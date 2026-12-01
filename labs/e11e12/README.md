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

在A侧接入前，该profile的E11-A/E12返回A_ADAPTER_REQUIRED，不把B目标复检当作A整项目clean-build检测。旧data/clib-leader/e12-pending.json是当时的待办记录，不作为成功验收；当前接入见下节。已有classroom五阶段路线保留。

11月27日三人整合后完整测试为40项E8—E10与45项E11/E12，当前B侧阶段结果见组长个人报告及evidence-index.json的b_group_integration_20261127。成员1的mixed输入可用prepare_member1.py生成；原三人个人记录保留，正式clib E12仍待A。

## clib同镜像E12接入（11月29日）

组长分支已整合A组PR #41，调用其a_clib.collect取得完整clean-build图、保守增量缓存及独立全量对照；各阶段实际运行于DRAFT返回的image_id。完整图先比较，再按双方约定向B投影clib-configure。最终也由A完整clean-build复验，其他目标未修复的MD单独记录，不声称全项目MD归零。

复用本人已准备的clib历史和已验证候选，生成新请求；准备命令可在Linux宿主机执行，脚本统一输出/course容器路径：

```sh
python3 labs/e11e12/prepare_clib_integration.py --source data/clib-leader/repo \
  --candidate-input data/clib-leader --out data/clib-e12-01
python3 run_e11e12.py run --request data/clib-e12-01/e12-c0-repair.json --out work/clib-e12-c0-01
python3 run_e11e12.py run --request data/clib-e12-01/e12-c0-c1.json --out work/clib-e12-c0-c1-01
```

C0→C0复现原始COMMON_SRC缺失；C0→C1保留跨版本比较含义，不能将C1标成原始缺失。clib独立E11-A请求还需execution_image_id，取自已完成DRAFT的不可变ID；可验证C1→C2。缺少A模块仍明确拒绝，不回退B目标预构建方案。

本轮公共编排将当次A报告保存为根目录incremental-report.json，兼容现有consumer/fetch_handoff；其包络、字节哈希、配置和执行镜像仍严格校验。可直接用本轮报告继续联调；若仍保留A旧归档包C0/C1/C2子目录接口，再由成员2补对应兼容。组长技术预验收不代替成员个人复跑或A组签收。

## 12月1日最终整合

三人交付及A现场联调已齐，最新实测108项测试、共享API/独立消费和技术确认见E10_E12_B_FINAL.md。本文前面的“待A”仅描述对应日期。生产入口统一为pipeline.execute；clib_e12.execute兼容转发。configuration_id可省略，显式提供时必须为clib-posix-default；嵌套报告仍与绑定payload同目录。最终main/CI及原始证据见提交ZIP的TRACEABILITY。
