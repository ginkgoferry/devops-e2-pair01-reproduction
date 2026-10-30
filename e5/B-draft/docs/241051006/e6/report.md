# E6组长实验记录

学号：241051006；轨道：B；日期：2026-10-30。
仓库：https://github.com/ginkgoferry/devops-e2-pair01-reproduction
实测源码：`41072987366e146b657d47636f1893250f8a2ede`，运行时工作区干净。后续文档提交不改变实测代码。

## 输入与实现

复用E5最终候选，恢复原始FROM标签，固定digest不变，保留华为apt源修改。候选及来源见本目录；原始回复见 `../final-inputs/error-candidates/02.response.txt`。本次为组长准备回放，成员1正式E6候选及成员2交付尚待完成。

- `services/draft/draft/autobuild.py:68`：新增verify_built_image，拒绝非完整镜像ID；按同一ID禁网及限制资源运行，同时检查退出码和输出；超时保存命令、124退出码及部分输出。auto_build保留容器清理。
- `scripts/verify_e6_b_evidence.py:9`：校验原始缺make日志、完整文件清单与哈希、镜像ID、运行约束和输出；拒绝缺日志、篡改及超时假成功。
- `scripts/lab_cloud.py`：E6使用独立原始标签样例和教师原候选，E5输入保持不变。

## 新增测试

| 文件 | 输入与预期 | 实际 |
|---|---|---|
| services/draft/tests/test_e6_verification.py | 不完整ID或可变tag在运行前拒绝；超时保留部分输出及124；尾随空格或非零退出失败；命令固定ID并限制网络和资源 | 5项通过 |
| scripts/tests/test_e6_evidence.py | 篡改镜像/网络/资源/候选/输出、遗漏输入哈希或日志、伪造shell字符串、超时假成功均拒绝；完整证据和E6原始输入通过 | 10项通过 |

这些单测使用桩验证边界；以下服务器运行提供真实Docker证据。

## 服务器实际运行

执行目录：`/home/s241051006/241051006/e6-leader-20261030/e5/B-draft`。
以下命令均以 `python3` 执行；`P=work/leader-check-20261030`，完整命令及日志见该目录summary.json与各阶段.log。

| 命令 | 退出码 | 结果/证据 |
|---|---|---|
| scripts/course.py doctor --out work/e6-leader-doctor-default | 1 | 约1.7 GiB内存低于默认4 GiB |
| scripts/course.py doctor --min-mem-gib 1.5 --out work/e6-leader-doctor-lowmem | 0 | 显式低配通过 |
| -m unittest discover -s scripts/tests -v | 0 | 40项，P/scripts.log |
| scripts/course.py build --out work/e6-leader-build --build-timeout 1200 | 0 | 重建服务镜像，容器内41项测试通过 |
| scripts/course.py e6 --candidate work/leader-check-20261030/candidate/Dockerfile --out work/e6-leader-own --build-timeout 600 | 0 | status=SUCCEEDED |
| scripts/verify_e6_b_evidence.py --run-dir work/e6-leader-own/evidence | 0 | passed=true |
| scripts/secret_scan.py . --history | 0 | 源码及历史通过 |
| scripts/secret_scan.py . --image course1027-draft:241051006 | 0 | 服务镜像通过 |
| scripts/secret_scan.py . --image sha256:0d3aef03cd47ea56788072e7df3cfda3383407ea91be87dc0232f8649fb1a13c | 0 | 候选镜像通过 |

第一轮真实RUN make失败：退出1、MISSING_MAKE；第二轮构建退出0。
镜像：`sha256:0d3aef03cd47ea56788072e7df3cfda3383407ea91be87dc0232f8649fb1a13c`。
候选SHA256：`76b94594ca6952bcc2ffc8eb4e053b426d878b12537f5ff40b8f6ac97830c7f7`。
程序按同一镜像ID运行：exit=0、stdout为hello E3、output_matches=true。

## 文件索引与待整合

- 原始输入、两轮Dockerfile、构建日志、image-inspect.json、result.json及verify日志：服务器 `work/e6-leader-own/`。
- 默认及低配自检、服务构建与测试：服务器 `work/e6-leader-doctor-*`、`work/e6-leader-build/`。
- 汇总与扫描：服务器 `work/leader-check-20261030/`。
- 本地备份：`Reproduction/server-access/preparation-evidence/e6-leader-20261030/work/`。
- 本人运行已完成；待两名成员交付后同步最终SHA、候选并重新整合验收，届时生成全组提交包。未开展E7。
