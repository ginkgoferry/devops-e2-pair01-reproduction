# E10—E12 B组公共准备（2026年11月25日）

公共起点由[准备PR #37](https://github.com/ginkgoferry/devops-e2-pair01-reproduction/pull/37)发布。三人分工见B_GROUP_ASSIGNMENT.md；实际状态、版本及执行文件哈希见E10_E12_B_PREPARATION.json。

本页保留准备阶段的版本和测试数量。组长后续实现与当前受控验收记录见 `docs/students/241051006/e11-e12/个人报告.md`，不改写本页历史测量。

## 已完成

- 增量导入run_e11e12.py、labs/e11e12、接口及报告模板；原A/B实现、34项E8—E10测试和E7工作流保持。
- 组长服务器干净源码 `5dd9aae4fa24f0987624d3566b2ebdedd7dc543d`：34项回归、10项契约测试、E10-B参考三案例、E11-A/B、E12五阶段CLI及真实HTTP预跑全部通过。
- HTTP实测已提交mode=e12任务、轮询至SUCCEEDED、下载Patch；文件/清单/响应头三处SHA一致。job_id、trace_id及完整请求响应保存在原始证据，预跑服务已关闭。
- 三个环境标签 `course-e11e12:241051006`、`:241250099`、`:241250096` 均指向已验证镜像 `sha256:c1ce84e4a74d14b596e457e198bc5964a7f25e241ea3d42e91233503e1d0fcd4`。
- 新工作流保留原检查，额外运行34项旧回归、10项契约及三条集成样例；成功失败均上传work，保留14天。首次准备PR四项检查通过；最终检查和合并SHA以该PR最新记录为准。

原始输入、内部Git、候选、全部work及失败记录已在组长服务器和本机备份，归档为 `e10-e12-preparation-work-20261125.tar.gz`，SHA256为 `5492622c15afecaa677b6a9d69bcfa47f33ea754b9775246877d99bbd270486b`。

## 成员开始顺序

1. 工作区干净后同步准备PR合并后的main，建立本人 `student/学号/e10-e12` 分支，确认本地Git身份为本人数字学号。
2. 本服务器已有上述验证镜像，环境未变可直接运行test；首次在本人新克隆执行prepare，已有data/integration-sample则保留。基本命令见labs/e11e12/README.md。
3. 按分工新增实现和独立测试，在本人新work目录记录真实结果。API使用不同本地端口，例如组长8081、成员1 8082、成员2 8083。

服务器Docker Hub直连超时的首次失败已保留；构建环境使用同一digest的镜像源成功。如需在本服务器重建：

```sh
docker build --build-arg DOCKER_CLI_IMAGE=m.daocloud.io/docker.io/library/docker:28.5.1-cli@sha256:9190b0613792e658a7783cf14b2d5ace5941bb68ede7276922ea36ee457d76ad \
  -f labs/e11e12/environment/services/buildchecker/Dockerfile \
  -t "course-e11e12:$(git config --local user.name)" labs/e11e12/environment
```

## 已发布的对接约定与后续事项

- 使用templates中的 `e11e12-1` 封装和异步任务接口，产物校验schema/kind/status/commit及SHA；base与target分别记录。接口模板在 `labs/e11e12/templates/接口契约.md`，E2映射随实现继续完善。
- 固定样例为course-generated；本次组长样例的两个SHA在准备JSON中。每个新克隆prepare可能产生不同SHA，固定报告必须与本次目标一致。
- A/B正式项目、提交范围、编译配置及报告交接仍需双方确认；当前没有代记A组确认。真实项目由成员1按分工提交后共同验收。
- 当前参考编排仍在编排器环境检测/复验；DRAFT同image_id交接、B侧独立消费A报告、个人新增测试及正式组间验收均按计划后续完成。本次HTTP结果仅是固定样例的环境预跑。
- 候选来自课程保存的依赖安装模式适配，未新调用模型API。现有约1.7 GiB环境完成上述小样例；默认4 GiB资源自检仍失败，未修改最低要求。
