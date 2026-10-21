# A组 E4：241250102服务器复跑与结果对照

## 执行与输入

| 项目 | 实际记录 |
|---|---|
| 成员学号 | 241250102，由当前用户提供；本人授权AI辅助SSH登录、执行及整理 |
| 时间 | 2026-10-21 13:42，北京时间；证据时间戳20261021T054202Z为UTC |
| 平台 | 与首轮相同的华为云Ubuntu 22.04.5 LTS，x86_64 |
| 资源 | 2 vCPU，标称2 GiB/实际1.7 GiB内存，可用磁盘69.4 GiB |
| 个人克隆 | `/root/241250102/buildchecker` |
| 来源 | 从`/root/241250087/e4-setup/research-repo.bundle`新克隆，随后显式检出固定SHA |
| origin | `https://github.com/ginkgoferry/devops-e2-pair01-reproduction.git` |
| 完整SHA | `9c911a17953dbfc3b772139ec6816282f9e7dce2` |
| 工作区 | 运行前后干净，source.json的changed_inputs为空 |
| Git身份 | 仅本克隆配置user.name=241250102、user.email=241250102@localhost |
| 实际命令 | `make MIN_MEM_GIB=1.5 RUN=work/member-241250102-20261021T054202Z all` |
| 总退出码 | 0 |
| 运行结论 | PASS_ADAPTED、COURSE_SERVER |

Git bundle恢复后没有默认HEAD，克隆提示无法自动checkout；已显式checkout上述完整SHA并核对干净状态，再开始实验。没有修改运行代码，没有重新安装Docker或修改共享服务器配置。构建使用服务器现有Docker缓存和独立的学号镜像标签。

本轮沿用韩瑞转达助教允许的2 GiB配置，保留默认3.5 GiB与有效1.5 GiB差异。程序原始summary.json中的PENDING_APPROVAL和成员待确认字段保留；不改写首轮证据或把技术运行作为新审批。

## 实际结果

| 检查 | 结果 |
|---|---|
| doctor | problems=[]；Docker29.1.3、Compose2.40.3、buildx0.30.1；Linux宿主机Python3.10.12 |
| build | 退出0，镜像`e4-buildchecker:241250102`，默认用户app、amd64 |
| 镜像ID | `sha256:6a35a1c8e49911fcdcb01b581d582aa364526c3ab53c9f4e16b208c1c750f22ff` |
| 基础镜像 | `docker.m.daocloud.io/library/python@sha256:f82c96458eedc847b233e582eb31336f4954b39cae020b6dcf5b3ed0e5cbcd74` |
| 服务测试 | 13 passed in 0.18s |
| 宿主机脚本测试 | Ran 9 tests，OK |
| smoke | make/app退出0，输出1，成功打开config.h，passed=true；原始trace和构建/程序日志已保存 |
| 扫描 | 1185个源码文件，并检查暂存区、当轮日志、Git历史及镜像历史/环境，未检出问题 |
| 假Key | 未跟踪和暂存均检出退出1；清理复扫退出0，完整值脱敏，临时工作区干净 |
| 运行约束 | UID10001，仅lo，CPU配额2核，内存1073741824，pids256，no-new-privileges，允许ptrace，不挂载docker.sock |

## 与首轮对照

首轮目录：`/root/241250087/buildchecker/e4/A-buildchecker/work/20261021T033111Z-402220ea`。

本轮目录：`/root/241250102/buildchecker/e4/A-buildchecker/work/member-241250102-20261021T054202Z`。

执行仓库提供的`compare_runs.py`，退出0，status=PASS，8项检查全为true：源码SHA、未提交输入、资源策略、工具链、冒烟、运行限制、假Key负例及完整运行结论。两轮各自sha256.json中的17个文件均校验通过。

两轮使用同服务器和Docker缓存。镜像ID存在差异，工具清单逐字节相同，测试均为13项服务/9项脚本。此处记录本人授权AI辅助完成的新克隆技术复跑；没有把AI执行写成本人手动敲命令，也没有代替首轮执行者或教师作验收确认。

## 原始证据与本地备份

服务器会话日志和对照：`/root/241250102/buildchecker/e4/A-buildchecker/work/session-241250102-20261021T054202Z/`，包含full-run.log、exit-code.txt、comparison.json、comparison-exit-code.txt。

服务器导出包：`/root/241250102/e4-rerun-evidence-20261021T054202Z.tar.gz`。

本仓库本地备份：`work/cloud-241250102/e4-rerun-evidence-20261021T054202Z.tar.gz`，解压目录同名且去除.tar.gz后缀。包内包括member-run、leader-run、session、provenance.json、manifest-verification.json及export-sha256.json，不包含.env或登录凭据。

压缩包SHA256：`4dd14c2494c0ebf22759404dbaf48d434726f4c2c8b83f06f9a2c5d428ff99f7`。下载后已再次核对包哈希、45个导出文件哈希和两轮原始清单；local-verification.json记录PASS。

在本目录用下载后的备份再次对照：

```sh
python3 scripts/compare_runs.py \
  work/cloud-241250102/e4-rerun-evidence-20261021T054202Z/leader-run \
  work/cloud-241250102/e4-rerun-evidence-20261021T054202Z/member-run
```

源码与本文档可提交；work、.env和凭据保持忽略，原始证据包单独交付。本轮没有创建个人PR、提交或推送。
