# 项目演示视频｜v0.1.1

交付形式：独立 MP4，普通话合成旁白和中文字幕。视频将**实际执行**的 CLI 命令、退出码和结果重新排版，便于阅读；不是嘉立创 EDA 编辑器界面录屏，未展示实际硬件上电。本页不假定已有公开视频链接。提供[画面对应的真实执行记录](evidence/demo-transcript.json)。

| 视频内容 | 可以核验什么 |
|---|---|
| 面向硬件改版工程师、固件开发者和评审者 | 接口仍符合通用电气规则，却可能破坏线束、固件或测试治具；将约束写入版本化契约 |
| 官方公开 lite 网表，通过 SHA-256 定位原始输入 | 公开固定示例中有 3 个元件、6 个引脚；运行 `inspect` 和 `check`，正常结果退出 0 |
| 只重命名网络，然后另在副本中注入断线 | `diff` 接受纯更名；故障副本退出 1，并在报告中指出受影响的脚位 |
| 缺失输入与复现步骤 | 缺失文件退出 2、`complete=false`；`python examples/run_all.py` 验证仓库的七个预期判定 |
| 对照立项目标和限制 | 已验证网表读取、接口约束、拓扑比较和异常不放行；真实工程 CLI 自动导出、真实板复验及 555 练习未完成，不能宣称已达到 80% |

输入来源：[固定版本的官方公开网表示例](https://github.com/easyeda/easyeda-netlist-format/tree/4e3997215e3241ba75d7287fbd4743231e32f7a6/example)。运行证据和复现方式见[证据目录](evidence/README.md)及[目标验收表](ACCEPTANCE.md)。正式提交前由参赛者将视频上传到评审可正常打开的平台，再用未登录窗口验证链接。

**发布标题**：JLC InterfaceGate：硬件接口改版回归检查工具

**发布简介**：使用嘉立创 EDA 专业版公开 .enet 样例，演示接口契约、网络更名、故障断线与输入错误。原样例与实验副本分开，真实工程自动导出尚未完成。源码：https://github.com/TangShiJi/jlceda-interfacegate

**#嘉立创EDA AI生态热身赛**

历史 v0.1.0 字幕版由 `scripts/make_demo.py` 生成，见 [v0.1.0 Release](https://github.com/TangShiJi/jlceda-interfacegate/releases/tag/v0.1.0)。旧生成器不是本轮普通话成片。
