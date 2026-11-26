# ADR：B独立消费先验证完整交接，再在克隆修复

2026-11-25，成员2。保留教学编排接口，新增consumer.py独立入口，避免为B消费再执行A的scan/full_check。以独立交接的封装SHA绑定原始字节，再校验全部artifacts和内层报告；通过后才创建工作副本。接受后的修复也只写副本，便于证明原项目不变。

server增加可构造HTTPServer以测试真实socket；正式入口仍使用原持久Store和真实execute。文件下载绑定清单而非任意work文件，同时校验清单哈希，避免上传后被修改的字节返回正常200。共享lab.py与pipeline.py未改动；同镜像验证/真实项目支持由现有分工整合，不在B消费中另造检测实现。

限制：此契约没有数字签名，可信SHA需由A另行交接；不能用自行生成的样例宣称A组实际验收。默认资源4GiB门槛不降级；低配样例记录单独列出。未完成的云端真实项目、A/B双机交接、最终合并及CI验收按真实状态登记。

## 2026-11-26：复用clib并保持B目标复检边界

用户明确复用原clib C0/C1/C2，新增projects/clib.json和prepare_clib.py校验旧PINNED、完整SHA/祖先关系/文件哈希，不再等待重新选项目。B适配独立放clib_consumer.py，通过image_worker附加clib操作接入同镜像执行；没有改lab.py、A scan/full_check或共享pipeline项目映射。

真实验证发现原BuildChecker不支持.o/.d双输出recipe，因此首次候选被拒绝并保持源文件。B复检配置目标为clib-configure：准备原依赖对象后只对目标recipe跟踪，原始规则和flags不变。将此限制写入配置、结果和个人报告，整项目图留给A按分工支持。原Make数据库解析额外RD不删日志，保留可核对证据；关键原RD另外显式核验。

新增API交接下载器要求生产job也SUCCEEDED，并核对阶段清单、全部引用文件和响应头SHA。上游声明镜像成为自动执行约束，避免遗漏CLI参数后回退宿主。正式A报告未交接时只做明确标识的B固定契约预跑；没有将它冒充实际A输出。
