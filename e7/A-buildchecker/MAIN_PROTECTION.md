# A 组 E7：main 分支保护配置

仓库管理员：GitHub 账号 `ginkgoferry`。当前协作者账号不能编辑保护规则。应修改已有规则，保留 B 组和 E8–E10 的必需检查。

2026-11-13 已确认追加 A 组检查，另外两项保留。普通合并已在 PR #33 实际被 A 检查拦截，修复后同 PR 正常合并。快照与证据随包放在 `work/ci-rejection/` 和 `work/ci-recovery/`。当前账号不能读取详细规则中的 strict 等字段。

1. 打开仓库 Settings → Branches → 编辑匹配 `main` 的保护规则。
2. 在必需状态检查中**追加** `e7-a-quality-gate`，来源 GitHub Actions。首次正常运行 43375743626 已证实检查名和 App ID `15368`。
3. 保留 `e7-b-quality-gate` 与 `e8e10-quality-gate`，以及其他现有规则。核对要求分支与 main 保持最新、通过 PR 合并、管理员也受规则约束。不要使用新的整份配置覆盖现有规则。
4. 保存后，用 `gh api repos/ginkgoferry/devops-e2-pair01-reproduction/branches/main/protection` 核验详细配置。未确认 A 组检查是必需项前，不尝试合并故意失败的提交。

确认保护后，在同一个演示 PR 完成两轮：

- 添加一项错误断言，把 BuildChecker `--version` 的成功退出码期望写为 1。等待此精确 SHA 的 A 组 CI 失败，并下载 artifact。
- 记录普通合并被 GitHub 拒绝的响应，核对 PR 仍开放且 A 检查失败；不使用管理员绕过、自动合并或强制推送。
- 把同一测试的期望修正为 0，保持算法不变。等待同 PR 最新 SHA 的全部必需检查通过，备份 artifact 后合并，并保存 MERGED、合并 SHA 和时间。
