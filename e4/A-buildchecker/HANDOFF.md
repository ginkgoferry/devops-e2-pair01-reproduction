# A组 E4 交接

## 给另一位A组成员

1. 从待评审分支的固定SHA重新克隆或创建干净目录。
2. 在该仓库设置自己的本地 `user.name` 学号和 `user.email`。
3. 进入 `e4/A-buildchecker` 执行 `make all`；若采用低内存参数，两人必须相同并明确记录。
4. 不修改或删除别人的镜像、容器、目录和证据，不提交 `.env`、`work/`、私钥或Token。
5. 将证据目录、SHA和实际结论填写到 `RERUN_RECORD.md`，再把记录作为自己的提交和PR交回。

本骨架只验证环境可重复性和固定样例的构建/跟踪路径。完整BuildChecker检测结果属于后续实验，不能用 `smoke.json` 代替。
