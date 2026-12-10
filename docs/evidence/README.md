# 当前评审运行证据｜v0.1.2

本机 Windows 源码测试、实际 CLI 调用、官方编辑器导出分别留档，当次耗时仅作观测。范围见[目标验收表](../ACCEPTANCE.md)。

| 证据 | 仓库根目录复核 | 预期 |
|---|---|---|
| [七次场景运行](scenarios.json) | `python examples/run_all.py` | 运行器退出 0，反例被拦截 |
| [自动测试](unit-tests.txt) | `python -m unittest discover -s tests -v` | 50 项通过，测试替身不算编辑器实测 |
| [实际导出记录](../../examples/editor-board/export-records.json)、[13 次回归](editor-board-runs.json) | `python examples/editor-board/run.py` | 契约及拓扑比较均符合预期 |
| [正常/修复 CLI](editor-live-repaired/summary.json) | [工程导出步骤](../../examples/editor-board/README.md) | `source=live_editor_export`，`live.status=exported`，总退出 0 |
| [故障 CLI](editor-live-fault/summary.json) | 同上，改用故障工程 | 导出成功，契约与 diff 均退出 1 |
| [555 工程与 DRC](../../examples/555-practice/export-record.json) | `python examples/555-practice/verify.py` | 28 条契约、72 脚、数字检查记录与哈希通过 |
| [安装](wheel-install.txt) | 构建 wheel，仓库外独立环境安装运行 | 0.1.2 |
| [官方格式样例](public-samples.json) | `python scripts/verify_public_samples.py --samples-dir private/public-samples --download` | 固定哈希；纯更名通过，断线拦截；第三方原始网表不随仓库分发 |
| [客户端](editor-client.json) | 本机对应安装的 `doctor`、`--help` | 4.1.128，桥接连接且版本一致 |

`editor-live-*` 保存实际产生的网表和报告。UUID 属于当次本地索引，复现者须查询自己的索引。当前目录只保留本版本证据，历史排错过程保留在 Git 历史和本地开发记录中。
