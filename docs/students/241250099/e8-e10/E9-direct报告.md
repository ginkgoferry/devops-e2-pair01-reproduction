# E9 direct 风格报告

学号：241250099  
轨道：B  
实验阶段：E9 direct  
输入项目：服务器 `work/241250099/e9-02/direct/`  
基线报告：`work/241250099/e9-02/baseline.json`（本文件仅对应 direct 项目）

## 基线与修补

`baseline.json` 的项目 commit 为 `258e434adf827ee2dc81c03dfd7cf5d5b4d671f5`，检测到 `MISSING(main.o, config.h)` 和 `REDUNDANT(main.o, unused.h)`。direct 计划为 `work/241250099/e9-02/direct-plan.json`，只对 `main.o` 增加缺失依赖 `config.h`，style 为 `direct`。

补丁：`work/241250099/e9-02/direct.patch`  
SHA256：`2b3bbed7e337c71f31a0be7f1a7c8eba2a19e951dc4258917c3ad804632ce0e6`

补丁只修改目标依赖行：

```make
main.o: main.c unused.h config.h
```

`unused.h`、helper.o 规则和所有 recipe 保留。生成补丁阶段源项目未被修改；`git apply --check` 通过。

## 应用与验证

补丁应用于独立副本 `work/241250099/e9-02/direct-apply/`，未改动原始 direct 输入。容器内执行：

```bash
make clean && make app && ./app
```

实际退出码为 0，程序输出为 `1`。原始输入项目 `git status --porcelain` 为空。原始日志：`work/241250099/e9-02/direct-apply-validation.log`。

## 结论

direct 风格满足 E9 要求：只补目标的显式依赖，保留原有冗余依赖和 recipe，补丁可检查、可应用，应用后构建和运行成功。
