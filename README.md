# JLC InterfaceGate

**硬件接口契约与改版回归检查工具** · 嘉立创 EDA 工具生态赛道

**参赛话题：** #嘉立创EDA AI生态热身赛

仓库：https://github.com/TangShiJi/jlceda-interfacegate

当前唯一交付版本：**v0.1.2**。图片所列的中文开源材料、真实连续开发记录和至少三个可运行案例已齐备，见[开源交付核验表](docs/OPEN_SOURCE_CHECKLIST.md)。[下载当前版本](https://github.com/TangShiJi/jlceda-interfacegate/releases/tag/v0.1.2)。

## 项目解决什么问题

传感器插座的 SCL/SDA 对调、调试口改接到了错误的 MCU 脚，或者改版占用了原来的保留脚，未必违反通用电气规则，却会让已有线束、固件和测试治具失效。InterfaceGate 让接口所有者把这些约定写成可审阅的 JSON，使用嘉立创 EDA 专业版导出的 `.enet` 网表，在提交改版时自动判断是否破坏约定。

项目提供只读 CLI 和 Python SDK；不需要模型、账号或联网服务。可以检查 AI 改版结果，但工具本身不依赖 AI 作出电气判断。

## 开发状态

v0.1.2 已在本机 Windows 完成官方 EasyEDA Pro 国际版 **4.1.128** 联调：实际 MCU / I²C / SWD / 电源工程经历故障改版、修复与分别重新导出；**11 份导出网表、13 次工程回归、原有 3 场景 / 7 次运行、50 项自动测试**均符合预期。官方 CLI 自动导出链路可复现正常通过和故障拦截。

另完成[555 Type-C 充电呼吸灯数字工程](examples/555-practice/README.md)：原理图、布线 PCB、BOM、Gerber、0 飞线与 DRC 通过记录齐备。工程验证范围和剩余赛事事项见[目标验收表](docs/ACCEPTANCE.md)，不将数字设计检查表述为实物上电测试。

## 安装与运行

需要 Python 3.9 或更高版本。克隆后可以直接运行，无运行时第三方依赖：

```sh
git clone https://github.com/TangShiJi/jlceda-interfacegate.git
cd jlceda-interfacegate
python -m interfacegate --help
python examples/run_all.py
```

也可以 `python -m pip install .` 安装后使用 `interfacegate --version`。安装需要 setuptools 构建后端；直接运行模块无需安装。Windows 若 `python` 不可用，可用 `py -3`。所有文件按 UTF-8 读取，支持 UTF-8 BOM。

## 三个完整场景

`python examples/run_all.py` 实际启动 CLI 子进程、核验退出码和失败项数，生成 `reports/examples/` 中的 HTML、JSON、SARIF 和运行记录。发现任何结果不符会失败退出。

| 使用场景 | 正常输入 | 条件变化 / 异常 | 预期 |
|---|---|---|---|
| 传感器小板改版，保留现有线束 | `01_sensor_header/good.enet` | `swapped.enet` 对调 J1.3/J1.4 | 正常 8 条通过；互换 4 条失败 |
| MCU 调试接口重构，保留烧录治具 | `02_debug_revision/before.enet` | `renamed.enet` 仅编号变更；`rerouted.enet` 真正改线 | 仅更名通过且 2 个提示；真改线 J2 两脚失败 |
| 电源接口增量修改 | `03_power_safety/good.enet` | `shorted.enet` 合并电源/地；`reserved-connected.enet` 占用保留脚 | 正常通过；分别 2 条/1 条失败 |

三个场景也可分别执行（下列命令均应退出 0，分别通过 8、0、4 项规则；第二项是拓扑比较，产生 2 项更名提示）：

```sh
python -m interfacegate check examples/01_sensor_header/good.enet --contract examples/01_sensor_header/contract.json
python -m interfacegate diff examples/02_debug_revision/before.enet examples/02_debug_revision/renamed.enet --protect J2
python -m interfacegate check examples/03_power_safety/good.enet --contract examples/03_power_safety/contract.json
```

例如检查错误的传感器接线：

```sh
python -m interfacegate check examples/01_sensor_header/swapped.enet --contract examples/01_sensor_header/contract.json --html reports/sensor.html --json reports/sensor.json --sarif reports/sensor.sarif
```

这条命令**应当退出 1**。打开 `reports/sensor.html` 查看预期、实际网络与失败引脚。

检查调试接口的拓扑，而非自动网络编号：

```sh
python -m interfacegate diff examples/02_debug_revision/before.enet examples/02_debug_revision/renamed.enet --protect J2 --html reports/debug.html
```

应退出 0。将第二个输入换成 `rerouted.enet` 应退出 1。

## 如何用于自己的嘉立创工程

1. 在嘉立创 EDA 专业版中打开原理图，使用“导出 → 网表文件”，选择嘉立创 EDA 专业版 `.enet`，记录工程版本及导出范围。
2. 对照接口规范编写契约，或用下面命令捕获脚位，再人工审阅。捕获不能证明原设计正确。
3. 改版后重新导出同一范围的网表，同时运行 `check` 检查命名语义、`diff` 检查电气拓扑。CI 遇到退出 1 或 2 时阻止合入，人工确认后才能更新基线。

```sh
python -m interfacegate inspect board.enet
python -m interfacegate freeze board.enet --refs J1 J2 --out interface-contract.json
python -m interfacegate check revised.enet --contract interface-contract.json --html reports/revision.html
python -m interfacegate diff board.enet revised.enet --protect J1 J2
```

工具只读分析官方网表，不修改原理图。自动导出入口通过官方编辑器 API 读取单页本地索引工程副本；已用国际版 4.1.128 实测。新版本客户端仍应先核对 `--help` 与 `doc`。完整工程、导出步骤与预期结果见[实际测试板](examples/editor-board/README.md)。

## 契约示例

```json
{
  "version": 1,
  "title": "Sensor interface",
  "checks": [
    {"id": "supply", "kind": "net", "pins": [{"ref": "J1", "pin": "1"}], "nets": ["3V3"]},
    {"id": "clock", "kind": "connected", "pins": [{"ref": "J1", "pin": "3"}, {"ref": "U1", "pin": "7"}]},
    {"id": "rails", "kind": "isolated", "pins": [{"ref": "J1", "pin": "1"}, {"ref": "J1", "pin": "2"}]},
    {"id": "reserved", "kind": "nc", "pins": [{"ref": "J1", "pin": "5"}]}
  ]
}
```

未知规则、拼写错误、空规则集、缺失脚位均不能悄悄通过。详细语义见[兼容边界](docs/FORMAT_AND_BOUNDARIES.md)。

## SDK 与 CI

```python
from interfacegate.netlist import load_netlist
from interfacegate.contract import load_contract, evaluate

results = evaluate(load_netlist("board.enet"), load_contract("interface-contract.json"))
assert all(result["status"] == "pass" for result in results)
```

CI 执行安装、自动测试、三个场景、实际工程导出件回归、555 证据核对、源码编译检查和 wheel 构建，覆盖 Linux 与 Windows，保存复现报告。[工作流](.github/workflows/ci.yml)为本项目编写，没有复制官方示例说明性注释。

```sh
python -m unittest discover -s tests -v
python examples/run_all.py
python examples/editor-board/run.py
python examples/555-practice/verify.py
python scripts/benchmark.py
python -m pip wheel --no-deps . --wheel-dir dist
```

退出码：`0` 通过；`1` 违反约束；`2` 输入/IO 错误。JSON 中的 `complete` 可区分检查未完成。哈希用于确认输入字节一致，不认证网表来源或新鲜度。

## 边界、来源和维护

只支持公开 `.enet` 2.0.0，严格拒绝共享位号的多部件歧义。只比较直接网络连接，不跨元件推断导通；不检查模拟性能、电压电流、SI/PI、实际 PCB 或装配结果。不能替代 DRC、仿真和硬件测试。

- [目标验收表](docs/ACCEPTANCE.md)
- [格式、复杂度和行为边界](docs/FORMAT_AND_BOUNDARIES.md)
- [相关项目及许可核查](docs/RELATED_WORK.md)
- [赛事立项说明](docs/PROJECT.md)

本项目新立项、自主实现，使用 MIT 许可证，未移植第三方工具源码。与通用网表导出和审查工具有交集，差异在于可版本化的产品接口承诺与确定性回归门禁。出现新导出格式时先收集脱敏样本、增加回归测试、记录兼容范围，再发布版本。

## 技术依据

- [官方活动规则](https://oshwhub.com/activities/ai-hardware-tool-ecosystem)
- [官方网表格式](https://github.com/easyeda/easyeda-netlist-format)
- [官方 CLI 指南](https://prodocs.lceda.cn/cn/api/guide/cli.html)

本工具读取公开格式，不内嵌第三方工具源码或官方示例代码。

另用固定版本的[官方 lite / complex 网表](https://github.com/easyeda/easyeda-netlist-format/tree/4e3997215e3241ba75d7287fbd4743231e32f7a6/example)做过兼容验证：分别为 3/496 个元件、6/2323 个引脚。两份均成功解析；对副本仅改网络名通过，断开一个端点被拦截。复现命令：`python scripts/verify_public_samples.py --samples-dir private/public-samples --download`，需联网。文件哈希固定，示例数据不随本项目分发。这是公开格式样例验证，不是本机客户端联调。

## 编辑器连不上时，先跑不会被卡住的检查

新入口 `scripts/run_resilient.py` 不要求启动 EDA 才能测试。每次给一个新建的报告目录；`summary.json` 分开记录客户端联调和网表检查结果。

```bash
# 不启动 EDA：运行 3 个场景、7 个案例
python scripts/run_resilient.py --out reports/offline-run

# 已有实际导出的两份 .enet：可直接回归对比
python scripts/run_resilient.py --before before.enet --after after.enet --protect J1 J2 --out reports/revision-run

# 已有客户端且已打开：尝试对工程副本执行限时导出，可同时提供备用网表
python scripts/run_resilient.py --eda-cli /path/to/lceda-pro --project-copy scratch/MyBoard.eprj3 --netlist board.enet --out reports/editor-run
```

`doctor` 最多等待 3 秒。连接不通就不再反复启动编辑器，改走已提供的网表；没有设计专用检查时可以跑离线示例。完全未跑设计专用检查会明确标记。若主动请求了真实联调但未完成，退出码仍是 **2**，即使备用检查通过。检查发现改线或契约失败时返回 **1**；在联调未完成的情况下，可从 `check_exit` 单独读取备用检查结果。离线成功只证明离线范围。

`--project-copy` 必须指向独立工程副本；当前导出脚本只接受单页原理图。副本须位于客户端已经索引的本地工程目录，名称与目录相符；重复显示名可用 `--project-id` 和 `--revised-project-id` 指定，载入后仍校验目录与 UUID。4.1.128 的启动缓冲、工程加载与画布一致性等待均在总超时预算内。若手动导出，请保留前后版本采用的相同网表范围。格式与 CLI 参考见 [官方文档](https://prodocs.lceda.cn/cn/api/guide/cli.html)。

## 实际工程与修复复验

```sh
python examples/editor-board/run.py
python examples/555-practice/verify.py
```

第一条核对真实导出件哈希并运行 13 次回归：四类故障退出 1，修复后重新导出的网表退出 0；纯更名通过。第二条复核 555 数字工程的 28 条契约、原理图与 PCB 的 72 脚对应及保存的 DRC / 哈希证据。两条运行器本身均应退出 0。重新运行编辑器操作见各目录中文说明，CI 可在无编辑器环境重查已提交的导出件。
