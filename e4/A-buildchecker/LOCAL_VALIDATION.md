# A组提交前本地验证

日期：2026-10-20。基于B组最新main `63aa90e890dbc014e90d875c1f607064f34a7ee7`，验证输入为本分支工作区中的A组代码。环境为Windows x64、Python 3.12，尚未commit/push。

| 检查 | 实际结果 |
|---|---|
| 服务测试：服务目录中 `python -m pytest` | 13 passed |
| 脚本测试：A组目录中 `python -m unittest discover -s scripts/tests -v` | 6项通过 |
| 假Key：`python scripts/secret_selftest.py` | 未跟踪/已暂存均退出1，脱敏成功，清理复扫退出0，临时仓库干净 |
| 锁定依赖下载与安装 | 五个wheel按requirements-dev.lock哈希校验后离线安装成功 |
| 文件与历史扫描：`python scripts/secret_scan.py . --history` | 未发现问题，退出0；包括未忽略的新文件 |
| Python语法、Git空白检查 | 通过 |

13项服务测试覆盖正常构建/trace判据、错误输出、失败openat、构建失败、缺少fixture、缺失strace、超时、非法超时值、陈旧产物隔离、旧trace拒绝、原始日志保存及CLI退出码。6项脚本测试覆盖无效内存参数、工具不可用、假Key检出清理、历史无效、历史文本检出及镜像扫描失败。

锁文件沿用B组已验证的Linux依赖集。本地仅在隔离依赖目录安装，不变更系统Python；Windows下pytest所需的平台组件来自本地运行时。服务镜像使用Python 3.13，容器内完整依赖与工具安装仍以服务器构建结果为准。

本机没有可用Docker/WSL，因此未生成容器build.log、image.json或正式smoke.json。正式证据由Linux服务器执行README中的make all生成，再由另一名A组成员同SHA重跑。B组README互查结果单独填写CROSS_CHECK.md。

## 后续更新（2026-10-21）

本机已补齐Ubuntu WSL、Docker Engine、Compose和buildx，并开始完成真实容器验证。上文“无Docker/WSL”描述仅对应10月20日历史环境；最新结果及边界见 [VALIDATION_20261021.md](VALIDATION_20261021.md)。脚本回归现为8项，新增暂存区与工作文件不一致、证据日志泄露两类检查。
