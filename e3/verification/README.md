# B组组长 E3 验证基线

本目录完成组长现在可以独立执行的B-10、B-11及B-08/B-09的Implicit扩展。使用B组自行构造的GNU Make小样本，人工答案来源为`B_GROUP_ORACLE`。这是参考补丁与构建行为实验；后续接入成员2的固定样本、成员1的DRAFT环境及A组复核。

## 一键运行

在仓库根目录执行：

```bash
python3 e3/verification/verify.py
```

需要Python 3、Git、GNU Make和支持`-MMD -MP`的C编译器（GCC或Clang）。无需额外Python包。脚本在新的临时副本中实验，每次生成独立的`e3/verification/evidence/<UTC时间>/`，最后打印`EVIDENCE_DIR`。通过退出0，任何断言失败退出1。

原始源码保存在`fixtures/implicit/`，参考答案为`oracle.json`，修复和无效候选分别为`patches/implicit.patch`、`patches/invalid.patch`。每次运行记录输入文件SHA-256、运行时Git基准SHA与工作区状态；未提交输入由文件哈希精确标识。

## 预期与实际观察

| 场景 | 验收条件 | 已记录的实际结果 |
|---|---|---|
| 原始版本 | 编译并输出1 | 输出1，退出0 |
| 缺失依赖 | config.h改为2后，普通make仍输出旧值 | 输出1；对照clean build输出2 |
| Implicit参考修复 | 加`-MMD -MP`和`-include main.d` | main.d包含main.o对main.c、config.h的依赖 |
| 增量重建 | 修复后两次改头文件都应重新编译 | 普通make分别输出2、3，日志均出现编译命令 |
| 无效候选 | Patch能应用，但构建命令失败 | git apply --check通过；make退出2，候选判定REJECT |
| 恢复 | 恢复已验证的Makefile，再构建测试 | 恢复前后Makefile哈希一致；构建通过并输出3 |

完整通过的运行：`evidence/20260930T133131628923Z/`。环境为macOS arm64、Apple Clang 21、GNU Make 3.81、Python 3.14.6。Docker客户端可用，服务未运行，详见`environment.json`；本次没有Docker实验结果。Linux环境复跑及性能比较尚未执行。

首次开发预演`evidence/20260930T133109134574Z/`在无效Patch格式检查处失败，原因是补丁换行格式错误；修正后以上新运行全部通过。该目录保留为开发失败记录，不作为通过证据。

证据中包含：环境、输入哈希、逐条命令及退出码/标准输出/错误输出、原始日志、每阶段源码和Makefile快照、生成的main.d、候选拒绝和恢复决策、最终检查摘要。二进制构建产物在临时目录中生成，日志取回后自动清理；可以重新运行生成。

## 接入其他成员的复跑

成员提供JSON命令清单；`cwd`相对于清单所在目录，每条命令使用参数数组。执行前准备独立样本副本，命令会在指定目录实际运行。

```json
{
  "sample_id": "member-case",
  "source_version": "填写源码完整SHA或样本版本",
  "provenance": "填写人工样本来源",
  "steps": [
    {"cwd": "sample-copy", "argv": ["make"], "expected_exit": 0, "expected_files": ["app"]},
    {"cwd": "sample-copy", "argv": ["./app"], "expected_exit": 0, "expected_stdout": "1\n"}
  ]
}
```

```bash
python3 e3/verification/verify.py --manifest path/to/manifest.json
```

失败构建的`expected_exit`可写`"nonzero"`，应同时检查日志定位真实故障。可指定`timeout_seconds`（默认120秒）。功能输出使用`expected_stdout`精确检查；`expected_files`检查产物存在。命令不存在或超时会判为失败，不会伪装成预期构建失败。实际版本和Makefile依据仍需人工复核。

组长实验每次隔开至少1.1秒修改头文件，并检查其时间晚于main.o，兼容Make 3.81的时间戳精度。

## 验证脚本自身

```bash
python3 e3/verification/test_verify.py
```

检查正常输出通过、错误输出失败、缺失命令与超时不能冒充预期失败、缺失产物失败。

## 尚待其他成员交付

- 成员1：Dockerfile、镜像信息及DRAFT日志，用于独立复跑。
- 成员2：已固定的MD报告、源码版本及Target修复，用于接入本脚本并复核。
- A组：后续独立复核。目前未向A组沟通或生成其确认记录。
- B-12：本人的记录已写；其他成员贡献、最终合并、最终SHA和提交ZIP待完整材料到齐后完成。
