# 目标验收表｜JLC InterfaceGate v0.1.1

工具生态赛道，立项日期 2026-12-08。以下按本项目此前拟填报的四项「项目目标简述」逐项拆解，不用后来写成的功能代替原目标，也不把“测试用例通过率”当作“加权完成度”。参见[立项目标基线](PROJECT.md)和[运行证据目录](evidence/README.md)。

- **通过**：对应行为有实际运行或交付件可复核。**部分通过**：只有子项或替代输入的证据。**未验证**：缺少该目标要求的实测或公开访问证据。
- 未取得已提交表单原件及其权重，也未验证核心目标的官方判定。**不申报已达到 80%**。如官方将真实工程导出和真实板验证认定为核心目标，目前不能记录为核心目标全部达成。
- 以下证据分为三类：**合成复现**、**官方公开格式样例**、**真实客户端实测**。公开样例的对照副本由脚本修改，不是从两套 EDA 工程重新导出的网表。未做物理板级实测。

| 目标 ID | 原目标与验收条件 | 证据与观测结果 | 状态 |
|---|---|---|---|
| G1 场景与痛点 | 改版评审时检查固件、线束和烧录治具所依赖的接口约定；正常版通过，问题版指出具体脚位并阻止合入 | [传感器合成正常版](evidence/sensor-good.json)退出 0；[脚位互换版](evidence/sensor-swapped.json)退出 1，J1.3/J1.4 的 4 项约束失败。回用正常样本可恢复通过；不视为真实工程修复复验 | 通过（合成复现） |
| G2.1 核心：接口契约 | 支持网络名、必须相连、相互隔离、保留脚 NC；检查错误不能假通过 | [案例运行摘要](evidence/scenarios.json)；[电源正常](evidence/power-good.json)退出 0、[电源与地合并](evidence/power-shorted.json)失败 2 项、[占用保留脚](evidence/power-reserved.json)失败 1 项；后两者均退出 1。异常格式、未知规则、缺失脚位和输出覆盖输入见[测试日志](evidence/unit-tests.txt) | 通过 |
| G2.2 核心：拓扑回归 | 不因内部 UUID 或纯网络更名误报；实际电气分组变化必须拦截 | [仅更名](evidence/debug-label-only.json)退出 0，提示 2 项；[受保护调试脚改接](evidence/debug-rerouted.json)退出 1，两脚失败。另用[官方公开 lite / complex 网表](evidence/public-samples.json)验证同名义规则，见 G3.1 | 通过 |
| G2.3 核心：报告与门禁 | 给出稳定的逐项诊断和 CI 退出码：0 通过、1 违反约束、2 无法完成；报告含 HTML / JSON / SARIF | [传感器互换 HTML](evidence/sensor-swapped.html)、[JSON](evidence/sensor-swapped.json)、[SARIF](evidence/sensor-swapped.sarif)；[案例摘要](evidence/scenarios.json)记录命令、输入 SHA-256、实际退出码；[工作流](../.github/workflows/ci.yml)与[错误输入测试](evidence/unit-tests.txt) | 通过 |
| G3.1 EDA 接入：网表离线分析 | 只读消费嘉立创专业版格式，可分析手动导出的同范围 .enet | [固定上游提交和输入哈希](evidence/public-samples.json)：原件分别为 3 元件 / 6 脚、496 元件 / 2323 脚；纯重命名副本通过，注入断线副本被拦截。已验证格式兼容性；没有本项目真实改版导出件 | 通过（公开样例网表分析） |
| G3.2 EDA 接入：官方 CLI 导出 | 从 .eprj3 工程调用官方 CLI，等待编辑器数据一致，导出指定原理图范围，保存工程版本、范围与哈希，实际导出件可由工具读取 | [真实客户端检测](evidence/editor-client.json)：4.1.126 CLI 可运行，但桥接未连接、打开超时；[真实降级摘要](evidence/editor-fallback.json)保留 `live.status=unverified`、`check_exit=0`、总退出 2。实验性导出脚本只有模拟成功路径；无真实导出、数据一致性或多页验证 | **未验证** |
| G4.1 交付：软件与材料 | Python CLI / SDK、中文 README、验收表、至少 3 个可运行场景、跨平台 CI、演示视频 | [干净环境安装日志](evidence/wheel-install.txt)、[SDK 用法](../README.md#sdk-与-ci)、[3 个场景 / 7 次运行](evidence/scenarios.txt)、[48 项自动测试](evidence/unit-tests.txt)、[CI 配置](../.github/workflows/ci.yml)、[视频说明](VIDEO.md)。v0.1.1 的 [远端 CI](https://github.com/TangShiJi/jlceda-interfacegate/actions/runs/48266726065)已在 Linux Python 3.9/3.14、Windows Python 3.12 全部通过，本地亦复测通过 48 项。成片的评审访问链接由参赛者上传后核验 | 软件与复现材料通过；公开视频访问待核验 |
| G4.2 验证：真实测试板改版 | 新建带 MCU、I²C、SWD、电源接口的真实 .eprj3 测试板；验证正常、互换、改线、短接、保留脚和重命名；修复后从客户端重新导出并复验 | 已有对应的合成案例和公开样例。没有真实设计前后两份同范围导出件、版本和范围记录；没有物理板证据 | **未验证** |

## 单独记录的赛事事项

- **赛前 555 呼吸灯练习**：未完成。该练习不计入表中已通过项，参考徽章工程不等于练习工程。
- **模型兼容性加分**：此前仅列计划厂商，未形成同任务、同版本的实测记录；不申报模型厂商兼容结果。
- **报名、正式提交与视频发布**：本仓库不证明已报名、已提交或视频已对评审公开。

## 补齐核心缺口时需要什么证据

在可启动编辑器的环境中保留工程版本和同一原理图范围，分别导出正常版、故障版及修复版 `.enet`。保留导出方式、客户端版本、时间、输入 SHA-256、命令和报告，一并核验 `check` 与 `diff`，再对照已提交的实际权重计算完成度。手动导出能补真实样本验证，但不能代替 G3.2 官方 CLI 自动导出证据。
