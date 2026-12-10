# 选题对照与来源

核查日期：2026-12-08。公开检索能识别已有相关工具，但不能证明全网没有其他类似实现；本项目不宣称首创“网表比较”或完整替代现有工具。

| 已有能力 / 项目 | 已覆盖的工作 | 本项目的取舍 |
|---|---|---|
| [嘉立创 EDA 原理图规则检查](https://prodocs.lceda.cn/cn/schematic/design-design-rule/) | 电气类型连接等通用设计规则 | 检查用户明确声明的产品接口约束，如特定脚必须连特定 MCU 物理脚；不重写通用 DRC |
| 嘉立创 EDA 原理图对比 | 人工审阅原理图改版 | 提供可放进 CI 的明确通过/失败结果；不能替代人工审图 |
| [官方网表格式](https://github.com/easyeda/easyeda-netlist-format) | `.enet` 数据模型 | 仅按公开字段读取；测试数据自行构造，没有把官方示例源码或网表复制进仓库 |
| [官方 CLI](https://github.com/easyeda/easyeda-client-cli) | 驱动编辑器、导出数据、查询 API | 作为实际工程联调的输入来源，不再实现一个泛用编辑器控制器 |
| [网表工具](https://jlc-ext.com/item/sanby/lceda-nettools) | 专业版网表导入与导出 | 直接消费其兼容的网表，重点在审阅过的接口契约与变更门禁 |
| [LCEDA-sch-conn-export](https://github.com/liuem/LCEDA-sch-conn-export) | 将连接关系输出成 Markdown 供模型查阅 | 交付确定性约束判定，而不是再做连接摘要 |
| [PCB Doctor](https://github.com/lsaac1208/pcb-doctor) | 硬件规则审查、受控修复、制造资料检查 | 重点限定为跨改版接口承诺和拓扑回归；只读，不自动修板，不承诺制造就绪 |

价值需要用真实改版证明，不能靠“生态缺口”口号：本版本交付三个可复现的合成场景，并新增 MCU / I²C / SWD / 电源实际工程的故障改版、分别修复与重新导出记录。

## 许可与供应链

项目原创实现，MIT 许可。未移植上述项目，未分发其源码、官方 CLI Skill 或独立完整元件库。工程快照含编辑器正常保存和导出所需的器件图元及目录元数据，保留厂商、料号、来源链接；第三方名称、商标和厂商资料不因本项目的 MIT 声明而改变权利归属。公开链接用于说明格式和相关工作，不用链接替代版权通知。

运行时只使用 Python 标准库。构建使用 setuptools；CI 引用 GitHub Actions，版本固定到提交 SHA，不复制其实现代码或官方示例中的注释。开发视频脚本若使用 Pillow、imageio-ffmpeg，仅作为可选开发工具，不将其库或 ffmpeg 二进制放入本项目源码。Python 等外部运行环境的许可由对应发行版负责保留。
