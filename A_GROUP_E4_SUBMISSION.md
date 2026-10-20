# A组 E4 交付索引

## 已实现

- `e4/A-buildchecker/services/buildchecker/`：BuildChecker CLI、固定样例smoke及单元测试；
- `Dockerfile`、`compose.yaml`、锁文件：digest固定基础镜像、工具清单、哈希依赖、非root、禁网和资源限制；
- `Makefile` 与 `scripts/`：doctor/build/test/smoke/scan一键流程、源码状态记录和密钥扫描；
- `fixtures/md-rd/`：沿用A组E3中经验证的MD/RD最小项目；
- `README.md`、`HANDOFF.md`、`RERUN_RECORD.md`、`CROSS_CHECK.md`：验收、组内独立复跑及B组README互查流程。

## 当前验证边界

本次完成本地pytest 13项服务测试、6项脚本测试、五个锁定依赖的下载及哈希安装、假Key检出/脱敏/清理复扫、Python语法和全仓库文件/Git历史扫描。细节见 `e4/A-buildchecker/LOCAL_VALIDATION.md`。

当前机器没有可用Docker/WSL，Linux Docker `make all`及另一位A组成员独立复跑保持待办。B组组长已表示后续按README运行，跨组结果填写 `CROSS_CHECK.md`，不替代课件要求的A组内部两人复跑对照。本分支已达到源码与交接材料可提交的状态；正式实验验收仍需补齐上述实测记录。

## 提交建议

在本分支检查 `git status`，只提交上述源码和文档；不要加入 `.env`、`work/` 或凭据。推送后创建PR，请B组只按 `e4/A-buildchecker/README.md` 从干净克隆复跑并反馈，不要求其修改A组代码。

在桌面仓库的Git Bash执行：

```sh
git branch --show-current
git add e4/A-buildchecker A_GROUP_E4_SUBMISSION.md README.md BACKLOG.md CONTRIBUTIONS.md AI_USAGE.md
git diff --cached --check
git diff --cached --stat
git commit -m "feat(e4): complete A-group BuildChecker environment and handoff"
git push -u origin codex/e4-a-buildchecker
```

分支应为 `codex/e4-a-buildchecker`。提交前核对本仓库Git身份，课件要求作者用本人学号。

## 可粘贴的PR说明

标题：`E4 A组：BuildChecker工程环境与README复跑交付`

内容：新增A组BuildChecker服务骨架、digest/哈希固定依赖、非root及禁网Compose、构建/strace冒烟、原始日志与密钥自测，提供B组只按README即可复跑的命令与反馈模板。本地pytest 13项服务测试、6项脚本测试、依赖哈希安装与假Key检出清理通过。Linux Docker完整流程和组内独立复跑待实测，请B组组长在运行后反馈SHA、命令、退出码与证据路径。
