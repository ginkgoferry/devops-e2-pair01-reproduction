# E9 macro 风格报告

学号：241250099  
轨道：B  
实验阶段：E9 macro  
输入项目：服务器 `work/241250099/e9-02/macro/`  
基线报告：`work/241250099/e9-02/macro-baseline.json`（macro 独立项目基线）。E9 顶层 `baseline.json` 仍只对应 direct。

## 基线与修补

macro 基线报告由 `work/241250099/e9-02/macro/` 重新扫描生成，记录该独立项目的 commit、实际依赖、声明依赖和 findings。macro 项目的 Makefile 使用：

```make
DEPS = main.c unused.h
main.o: $(DEPS)
```

macro 计划为 `work/241250099/e9-02/macro-plan.json`，目标为 `main.o`，缺失依赖为 `config.h`，style 为 `macro`。补丁：`work/241250099/e9-02/macro.patch`。

补丁 SHA256：`3b97138153acc84cbce4bf91990727a467ab56d961844e17959740f5bc88524b`。

补丁只修改 `DEPS` 定义：

```make
DEPS = main.c unused.h config.h
```

目标行继续保留 `$(DEPS)` 引用，helper.o 规则和 recipe 不变。生成补丁阶段源项目未被修改；`git apply --check` 通过。

## 应用与验证

补丁应用于独立副本 `work/241250099/e9-02/macro-apply/`，原始 macro 项目保持不变。容器内执行：

```bash
make clean && make app && ./app
```

实际退出码为 0，程序输出为 `1`。原始日志：`work/241250099/e9-02/macro-apply-validation.log`。

## 结论

macro 风格满足 E9 要求：通过修改共享依赖变量补充 `config.h`，保留目标的 `$(DEPS)` 引用和原有 recipe，补丁可检查、可应用，应用后构建和运行成功。
