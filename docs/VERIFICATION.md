# 当前版本验证记录｜v0.1.1

核验日期：2026-12-09。代码、运行记录和判定范围均以 v0.1.1 为准。

| 检查 | 结果 | 复现 / 证据 |
|---|---|---|
| 自动测试 | 本机 Windows 环境通过 48 项；含 300 轮随机分区对照和编辑器测试替身 | `python -m unittest discover -s tests -v`；[日志](evidence/unit-tests.txt) |
| 应用案例 | 3 个场景、7 次 CLI 运行，退出码与失败项数符合预期 | `python examples/run_all.py`；[结构化记录](evidence/scenarios.json) |
| 官方公开格式样例 | lite / complex 均解析成功；纯更名通过，注入断线被拦截 | [固定输入与哈希](evidence/public-samples.json)；这不是本项目真实工程导出 |
| 安装 | 独立环境安装 wheel 后，在源码目录外运行，版本为 0.1.1 | [安装日志](evidence/wheel-install.txt) |
| 远端 CI | v0.1.1 提交 f211803 的 Linux Python 3.9/3.14、Windows Python 3.12 均成功；包含安装、测试、案例、源码检查和 wheel 构建 | [GitHub Actions](https://github.com/TangShiJi/jlceda-interfacegate/actions/runs/48266726065) |
| EDA 客户端诊断 | CLI 4.1.126 可运行，桥接未连接，打开工程出现 SPAWN_OWNER_TIMEOUT；无真实导出件 | [客户端记录](evidence/editor-client.json)、[降级摘要](evidence/editor-fallback.json) |
| 视频 | 2 分 38 秒普通话合成旁白成片保留本地；无公开视频链接 | [视频说明](VIDEO.md)、[画面执行记录](evidence/demo-transcript.json) |

## 图片中的开源交付要求

中文 README 与目标验收表、真实连续开发记录、至少三个可运行案例及安装/命令/预期结果均已提供。逐项入口见[开源交付核验表](OPEN_SOURCE_CHECKLIST.md)。这三项材料核验不等同于本项目所有功能目标或赛事全部要求已验收通过。

## 功能边界

官方客户端的 Linux x64 版本为 `4.1.126.e878aa07`，但 `doctor` 返回 `connected:false`。桥接失败时，防卡入口继续离线检查，保留 `live.status=unverified`、总退出 2，不把备用检查成功算成真实导出成功。

[官方徽章参考工程](https://github.com/easyeda/using-easyeda-cli-to-design-pcb-with-ai/tree/84560a02a06ae3804fc7fb548f816f890463e947/board/rev3-4layer)只用于诊断，静态校验出现缺失字段，未标为通过。真实测试板改版/修复复验、官方 555 练习和模型厂商兼容性实测仍无完成证据；按[原立项目标](PROJECT.md)与[目标验收表](ACCEPTANCE.md)记录，不改写目标或计算无依据的加权完成度。
