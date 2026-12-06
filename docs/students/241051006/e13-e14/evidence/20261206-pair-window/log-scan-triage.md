# work/e13-pair 运行日志扫描判定（2026-12-06 晚正式窗口）

- 命令：`python3 labs/e13e14/scan_runtime_logs.py work/e13-pair`；退出码 1；text_files=7149 hits=20 errors=0。
- 20 处命中全部为同一行：`deps/gumbo-parser/parser.c:1993` `GumboToken* token = parser->_parser_state->_current_token;`，因变量名 token 触发 secret assignment 模式。
- 该行为上游 clib 仓库 vendored 依赖源码，git 跟踪且未修改（provenance 提交 `39faae93de986f9d8ed143403463ff7ea77145f6`，git status 干净）；命中文件均为各用例隔离副本中的同一源码复制。
- 判定：上游源码误报，非真实密钥；不修改扫描器、不删除源码。原始扫描输出见 pair-log-scan.txt。
- C6 假 Key 探针独立通过：HIT_CODE=1（脱敏命中）→ 清理后 CLEAN_CODE=0（work/e13-pair/C6-01/）。