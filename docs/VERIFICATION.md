# 当前版本验证记录｜v0.1.2

核验日期：2026-12-10。Windows 本机实测采用官方 EasyEDA Pro 国际版 4.1.128.eafc08c8，客户端与桥接版本一致、连接成功。

| 验证 | 结果 | 复核 |
|---|---|---|
| 自动测试 | 50 项通过，含 300 轮随机分区对照、错误输入、会话归属 | `python -m unittest discover -s tests -v`；[日志](evidence/unit-tests.txt) |
| 原有三场景 | 七次 CLI 判断符合预期，反例退出 1，运行器退出 0 | `python examples/run_all.py` |
| 实际工程回归 | 11 个实际导出件，13 次 CLI 判断符合预期，故障分别修复并重新导出 | `python examples/editor-board/run.py`；[摘要](evidence/editor-board-runs.json) |
| 官方 CLI 端到端 | 正常/修复导出与检查退出 0；故障导出成功后检查退出 1 | [修复](evidence/editor-live-repaired/summary.json)、[故障](evidence/editor-live-fault/summary.json) |
| 555 数字工程 | 原理图/PCB 72 脚网络一致、0 飞线、详细 DRC 无错误、布尔结果 true；28 条契约通过 | `python examples/555-practice/verify.py` |
| 安装包 | 独立环境安装 wheel，在源码目录外运行 0.1.2 | [安装记录](evidence/wheel-install.txt) |
| CI | 安装、测试、7 次场景、13 次工程回归、555 证据复核、编译、wheel 构建 | [工作流](../.github/workflows/ci.yml)、[Actions](https://github.com/TangShiJi/jlceda-interfacegate/actions) |

## 导出入口修正

4.1.128 桥接可能在隐藏会话的工程服务就绪前返回会话 ID。入口在 60 秒总预算内留出 3 秒启动缓冲，用索引 UUID 打开工程，核对载入工程 UUID、目录、单页范围和画布一致性。返回文件名不一定带扩展名，因此以返回文本和网表结构判断，不以文件名后缀拒收；保留具体诊断原因。

索引显示名重复时可指定 UUID，目录仍须相符。只销毁本次创建的会话，不使用或关闭已有会话。副本路径/索引不匹配、多页、文档不一致、空网表、超时均不能假通过。离线降级通过时，请求的在线导出仍失败退出 2。

合成场景用于快速复现，实际工程导出用于证明改版链路，公开样例用于格式对照。哈希绑定文件字节，不认证作者身份或测试地点。本次没有物理板上电、充电曲线或光学亮度测试，DRC 不替代这些测试。
