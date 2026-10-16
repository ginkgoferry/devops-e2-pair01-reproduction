# E4组长执行链路与扫描记录

负责人：B组组长，学号241051006。日期：2026年10月16日。范围：B-09、B-10及个人检查；成员1、成员2的分支未合并。

## 实现与验证版本

- 分支：`feature/e4-b-runner`。
- 实际验证的代码提交：`9fcec527af09ef842c88cca82aca118c879f2900`；后续记录提交只补充文档，不把新文档SHA冒充实测SHA。
- Makefile固定五步顺序，管道失败不被tee掩盖，工具版本导出关闭交互输入；新证据目录避免覆盖，并补充source.json，记录源码SHA、工作区状态和变更输入摘要。预先建好的目录也会生成源码记录。
- 自检保留课程内存阈值，检查B组需要的buildx、Docker socket与本地学号身份。
- 扫描覆盖整个仓库已跟踪文件、Git历史和镜像；检查本目录.env权限，Git或镜像检查未完成时返回失败，不回显外部命令的原始错误内容。
- make clean只删除本人学号服务镜像；README补充分项运行、证据和检查方法。

## 实际验证结果

| 检查 | 结果与证据 |
|---|---|
| 本地及服务器执行链路回归 | 各13项通过；服务器runner-tests.log，含各阶段失败停止、并行参数、tee失败、源码记录、跨目录/历史扫描等 |
| 真实make -j8 all | 因1.7 GiB内存低于3.5 GiB退出2，停在doctor，未创建build.log；all.log、all/env.json、all/source.json |
| 服务镜像分项构建 | 成功，使用下述临时Debian源覆盖配置；build.log、parts/build.log、parts/image.json、parts/toolchain.lock |
| 基线容器单测 | 4 passed；parts/test.log。未引入成员2分支的11项测试 |
| 标准冒烟 | passed=true，build_exit_code=1，关键行为make: not found；parts/smoke.json |
| 仓库、历史与镜像扫描 | 正常通过；parts/secret-scan.txt |
| .env权限过宽 | make scan退出2，报告权限问题；env-permissions-rejected.log |
| 暂存假Key | make scan退出2，检出且日志未输出完整假Key；fake-key-rejected.log |
| 假Key清理后 | 已取消暂存并删除假文件，复扫通过；after-cleanup-scan.log |
| .env与镜像隔离 | .env未被Git跟踪、被忽略，镜像中无/app/.env；image-env-isolation.log |
| Compose运行时注入 | 使用非敏感LLM_MODEL标记验证env_file，完成后恢复原.env及600权限；runtime-env-injection.log |
| E5日志挂载 | 用与make shell相同的用户和work挂载参数，无交互执行后宿主机文件仍保留；shell-mount.log、shell-marker.txt |

## 原始证据与复跑

服务器工作克隆：`/home/s241051006/241051006/e4-runner-validation-9b49403/`。目录名沿用首次验证名称，实际版本以上述SHA及source.json为准。

证据目录（相对工作克隆）：`e4/B-draft/work/leader-verification-9fcec52/`。其中commands.json记录实际命令、退出码及耗时；parts/source.json记录验证开始时工作区干净和完整SHA。

组长电脑备份：`Reproduction/server-access/preparation-evidence/leader-runner-9fcec52/leader-verification-9fcec52/`。work日志不提交Git。

脚本回归可从仓库根目录执行：

```sh
python3 -m unittest discover -s e4/B-draft/scripts/tests -v
```

真实分项运行的命令在commands.json中。build-override.json及Dockerfile.diagnostic明确记录临时构建差异：仅把Debian apt源改为华为云镜像，保持原基础镜像digest及签名校验；原始Dockerfile、锁文件和成员负责文件未改。Compose覆盖配置只用于本次验证，不视为已完成成员1的正式环境交付。

服务器未配置个人GitHub认证，验证版本通过Git bundle导入独立克隆，origin仍指向本组真实仓库；未恢复已撤销的部署密钥，也未修改成员现有克隆。

## AI使用与尚未完成项

按组长授权，AI完成上述代码、回归测试和服务器验证，如实记录实际命令与限制；不代填其他成员贡献。

当前只完成组长能够独立推进的工作。内存阈值不降低，未宣称make all通过；三人分支整合、正式统一SHA重跑、组员对照及外组README检查仍待后续完成。正式构建应固定最终环境配置，重新记录工具版本和证据。
