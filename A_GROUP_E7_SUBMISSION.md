# A 组 E7 验证与提交索引

当前状态：**云端八项验收和 GitHub 正常 CI 已通过；真实合并拦截、同 PR 恢复与合并待管理员配置。**

- [实验报告](e7/A-buildchecker/templates/实验报告.md)及[验收表](e7/A-buildchecker/templates/验收记录.csv)
- [复跑说明](e7/A-buildchecker/README.md)
- [管理员配置说明](e7/A-buildchecker/MAIN_PROTECTION.md)
- [正常 Actions 运行](https://github.com/ginkgoferry/devops-e2-pair01-reproduction/actions/runs/43375743626)

实测提交：`665dde08b21a97b3837ec7e8a49b83708b03c2a6`。随包保存云端 `gate-result.json`、`results.csv`、各场景输入和日志，以及正常 CI 的 artifact。两项 MD/RD 在三轮中一致，修复后报告为空；真实构建失败、多输出及超时分别得到预期结果。
