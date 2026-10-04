# Dockerfile 修改说明

## 失败版本

`Dockerfile.broken` 使用 `ubuntu:22.04`，只安装：

- `git`
- `ca-certificates`

它随后 checkout 固定的 `clibs/clib` C0 并执行：

```bash
make clean && make -j2
```

因为镜像中没有 `make`，构建应失败，日志中必须出现 `make: not found`。

## 成功版本

`Dockerfile.reference` 在失败版本基础上补充：

- `gcc`：编译 C 源码；
- `make`：执行上游 `Makefile`；
- `curl`：提供运行和诊断所需的 curl 工具；
- `libcurl4-openssl-dev`：提供 `curl-config`、头文件和链接库；
- `libc6-dev`：提供 C 标准库开发文件；
- `git`、`ca-certificates`：克隆 GitHub 仓库并校验证书。

成功版本构建后执行：

```bash
./clib -V
```

人工 ORACLE 规定标准输出为 `2.8.5`，退出码为 `0`。
