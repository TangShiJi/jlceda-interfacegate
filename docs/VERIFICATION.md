# 本轮验证记录

日期：2026-12-08。源码、案例、视频脚本和测试均在本项目赛期新建仓库内保留实际开发提交。

| 检查 | 结果 | 复现 / 证据 |
|---|---|---|
| 单元与 CLI 测试 | 40 项全部通过；随机分区对照为其中一项，含 300 轮 | `python -m unittest discover -s tests -v` |
| 应用案例 | 3 个场景、7 次独立 CLI 运行，返回码与失败项数均符合预期 | `python examples/run_all.py` |
| 官方公开网表 | lite: 3 元件/6 脚；complex: 496 元件/2323 脚；解析成功、纯更名通过、注入断线失败 | `scripts/verify_public_samples.py`，固定上游提交与 SHA-256 |
| 性能佐证 | 合成 2000 元件/32000 脚，7 轮“两次内存解析+完整差异”中位约 395 ms | Windows、Python 3.9.12；详见交付包 `reports/benchmark.json`；不包含进程启动/文件 IO，不是性能承诺 |
| 安装 | wheel 安装到新建 Python 3.9 venv 成功 | 在源码外的目录运行 `interfacegate --version` 为 `0.1.0`，模块路径位于 venv site-packages |
| CI | Linux 3.9/3.14、Windows 3.12 全部成功 | [核心提交 7256d53 的运行](https://github.com/TangShiJi/jlceda-interfacegate/actions/runs/48059951397) |
| 演示 | 94 秒、1280×720、H.264 MP4，字幕结果取自实际 CLI 子进程 | `scripts/make_demo.py` 与附件 execution-transcript.json |
| 视觉核查 | 失败报告 HTML 与视频预览已渲染查看，结果行和字幕可读 | 交付包预览 PNG |
| 许可 | 原创源码 MIT；未随包分发第三方源码、官方样例数据、EDA/ffmpeg 二进制或字体 | LICENSE、RELATED_WORK.md |

首轮 CI 在 `ubuntu-latest` 下载 Python 3.9 时失败，原因是最新镜像为 Ubuntu 26.04，缺少对应构建；现固定 Ubuntu 24.04 后已通过。没有删除失败记录或重写开发历史。

未完成：本机 EDA 客户端与官方赛前练习；真实工程改版导出联调；赛事报名与表单回填。它们不在上表“通过”范围内。

## v0.1.1 云端复测

本页上半部分保留 v0.1.0 历史记录，不代表当前云虚拟机状态。v0.1.1 的实际日志见[证据目录](evidence/README.md)，最新结论见[目标验收表](ACCEPTANCE.md)。

- 嘉立创 EDA 专业版 Linux x64 4.1.126 客户端压缩包完整性验证通过；CLI 报告 `4.1.126.e878aa07`。执行 `lceda-pro doctor` 得到 `connected:false`；打开复制的工程得到 `SPAWN_OWNER_TIMEOUT`，没有导出网表。
- [官方徽章参考工程](https://github.com/easyeda/using-easyeda-cli-to-design-pcb-with-ai/tree/84560a02a06ae3804fc7fb548f816f890463e947/board/rev3-4layer)仅用于诊断；静态校验出现缺失必填字段，且它不是 555 练习或本项目测试板。未分发客户端或第三方工程。
- 用真实 CLI 运行防卡入口并指定 `--project-copy`（一次性工程副本）、`--eda-cli` 与全新 `--out`：桥接未连接时，不打开编辑器，转跑七个离线案例，总退出仍为 2。环境可用时，必须取得真实导出件才能补齐 G3.2；测试替身及已有 .enet 不代替实导。
