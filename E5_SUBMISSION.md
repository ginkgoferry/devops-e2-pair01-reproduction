# B组E5交付与验收

完成日期：2026年10月29日。范围：DRAFT课堂基础复现，按现有2 GB服务器显式适配；不包含E6自动化、E7门禁或大型论文项目统计。

| 负责人 | 交付与实际结果 |
|---|---|
| 成员1 241250099 | 错误驱动3候选、R2选择候选2、华为源适配、成功构建及运行；PR #17已合并 |
| 成员2 241250096 | 上下文驱动3个Codex候选、人工选择差异、成功构建及运行、准确版本与证据记录；PR #18已合并 |
| 组长 241051006 | 整合输入、两类比较、固定最终方案、独立构建与运行、扫描及归档；最终结果见下方 |

正式实测SHA：`54880419bcd6c760085a4c3c7d3de01dfb28ef09`。后续报告与合并提交另记，执行代码、固定输入不变。
最终Dockerfile：`e5/B-draft/docs/241051006/final-inputs/selected.Dockerfile`，SHA256为`10d91d7f4e7da233711c19da1492a71380ca86384f3df8cec0c09a0333e9463d`。
最终镜像ID：`sha256:a6985f873b737981875748bec91dbc5932faabe826acce0c26443cd8ebf1664d`。

## 验收结果与入口

- 30项脚本回归、36项容器测试通过；真实初始缺make失败已留存。
- 组长独立复建退出0，按该镜像ID运行退出0、输出hello E3，源码/历史/服务及最终镜像扫描通过。
- 成员2账号对同一最终镜像技术复核通过；由Codex按组长授权代执行，未冒写成员2本人确认。
- 默认4 GiB自检失败保留，显式1.5 GiB适配通过；成员2人工选择且未执行R4、成员1digest来源不确定的说明均保留，不声称两类均严格完成论文选择流程。

详细报告：[组长最终记录](e5/B-draft/docs/241051006/e5-b.md)、[最终选择](e5/B-draft/docs/241051006/selection.json)、[成员1](e5/B-draft/docs/241250099/e5-b.md)、[成员2](e5/B-draft/docs/241250096/e5-b.md)。

组长服务器证据：`/home/s241051006/241051006/e5-final-20261029/e5/B-draft/work/final-acceptance-20261029/`。
成员2账号技术复核：`/home/s241250096/241250096/e5-final-review-20261029/e5/B-draft/work/final-review-20261029/`。
本地证据：`Reproduction/server-access/preparation-evidence/e5-final-20261029/`，两成员原始证据另在同级review-member1-e5-ac7865d、review-member2-e5-52f1746。
完整归档：`B01-E5-20261029.tar.gz`；本地在`Reproduction/server-access/preparation-evidence/e5-final-delivery-20261029/`，服务器在组长`~/241051006/devops-submissions/`，同目录提供SHA256。归档含E5源码、报告与原始证据，排除密钥、实际.env和Git认证文件。

## 按最终方案复跑

在自己的服务器克隆中设置本人数字学号及本地Git邮箱，进入仓库根目录后执行。该命令沿用显式低配口径，各次使用新目录并错峰构建：

```bash
(
set -e
cd e5/B-draft
RUN="work/final-replay-$(date -u +%Y%m%dT%H%M%SZ)"
python3 scripts/course.py doctor --min-mem-gib 1.5 --out "$RUN/doctor"
python3 scripts/course.py build --out "$RUN/service" --build-timeout 1200
python3 scripts/course.py e5 --out "$RUN/initial" --build-timeout 1200
python3 scripts/manual_e5.py build --candidate docs/241051006/final-inputs/selected.Dockerfile \
  --project "$RUN/initial/project" --out "$RUN/build" --timeout 1200
python3 scripts/manual_e5.py verify --build "$RUN/build" --out "$RUN/verify"
IMAGE_ID=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["image_id"])' "$RUN/build/result.json")
python3 scripts/secret_scan.py . --history --image "$IMAGE_ID"
)
```

Docker构建预期失败是e5采集步骤的目标，脚本成功采集仍返回0；最后的候选构建与程序运行则必须成功。实际命令和退出码以各次证据中的command.json、result.json为准。
