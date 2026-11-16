# E9 mixed 风格报告

学号：241250099  
轨道：B  
实验阶段：E9 mixed  
输入项目：服务器 `work/241250099/e9-02/mixed/`  
基线报告：`work/241250099/e9-02/mixed-baseline.json`（mixed 独立项目基线）。E9 顶层 `baseline.json` 仍只对应 direct。

## 基线与修补

mixed 基线报告由 `work/241250099/e9-02/mixed/` 重新扫描生成，记录该独立项目的 commit、实际依赖、声明依赖和 findings。mixed 项目的 Makefile 保留共享变量 `HEADERS`：

```make
HEADERS = unused.h
main.o: main.c $(HEADERS)
```

mixed 计划为 `work/241250099/e9-02/mixed-plan.json`，目标为 `main.o`，缺失依赖为 `config.h`，style 为 `mixed`。补丁：`work/241250099/e9-02/mixed.patch`。

补丁 SHA256：`b839327394ae46ddd420d914bf7532159af3a6a63927b7fb6def8bfb4f726826`。

补丁只在目标依赖行增加 `config.h`：

```make
main.o: main.c $(HEADERS) config.h
```

`HEADERS = unused.h` 定义、helper.o 规则和 recipe 保留。生成补丁阶段源项目未被修改；`git apply --check` 通过。

## 应用与验证

补丁应用于独立副本 `work/241250099/e9-02/mixed-apply/`，原始 mixed 项目保持不变。容器内执行：

```bash
make clean && make app && ./app
```

实际退出码为 0，程序输出为 `1`。原始日志：`work/241250099/e9-02/mixed-apply-validation.log`。

## 结论

mixed 风格满足 E9 要求：保留共享 `$(HEADERS)`，在目标行显式补充 `config.h`，不删除原有依赖或 recipe，补丁可检查、可应用，应用后构建和运行成功。
