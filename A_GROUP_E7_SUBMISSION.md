# A 组 E7 验证与提交索引

当前状态：**云端八项验收、GitHub 正常 CI、真实合并拦截、同 PR 恢复及合并均已完成。**

- [实验报告](e7/A-buildchecker/templates/实验报告.md)及[验收表](e7/A-buildchecker/templates/验收记录.csv)
- [复跑说明](e7/A-buildchecker/README.md)
- [管理员配置说明](e7/A-buildchecker/MAIN_PROTECTION.md)
- [正常 Actions 运行](https://github.com/ginkgoferry/devops-e2-pair01-reproduction/actions/runs/43375743626)
- [失败 Actions](https://github.com/ginkgoferry/devops-e2-pair01-reproduction/actions/runs/43377546237)、[恢复 Actions](https://github.com/ginkgoferry/devops-e2-pair01-reproduction/actions/runs/43377884121)、[已合并 PR #33](https://github.com/ginkgoferry/devops-e2-pair01-reproduction/pull/33)

实测提交：`665dde08b21a97b3837ec7e8a49b83708b03c2a6`。随包保存云端 `gate-result.json`、`results.csv`、各场景输入和日志，以及正常 CI 的 artifact。两项 MD/RD 在三轮中一致，修复后报告为空；真实构建失败、多输出及超时分别得到预期结果。

失败头提交 `819dad5` 的普通合并被 GitHub 以 HTTP 405 拒绝，明确指向 A 组必需检查。修正断言后的 `3bb9866` 通过三项必需检查，合并提交为 `0d404b7982b34e6e704d509e5e04faf1ad81ea5d`。三轮 CI artifact 及保护快照、拒绝和合并响应都随包提供。
