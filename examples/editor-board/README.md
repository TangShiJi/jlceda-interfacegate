# 实际编辑器工程改版与修复

本目录的网表由官方 EasyEDA Pro 国际版 Windows 4.1.128.eafc08c8 的 CLI 调用编辑器导出；国际版使用相同的专业版工程和网表格式。工程是为本项目新建的 MCU / I²C / SWD / 电源接口测试设计，不是将公开网表改写后冒充工程导出。

每次通过 Source API 改动原理图后，等待工程落盘与画布一致，再重新导出 `Schematic1/P1`。[导出记录](export-records.json)保存客户端版本、范围、时间、改动、网表与工程文件 SHA-256。`project-normal`、`project-sensor-swapped`、`project-final-repaired` 保存三个时点的实际工程快照。

## 不启动编辑器即可复核

在仓库根目录运行：

```sh
python examples/editor-board/run.py
```

运行器先核对 11 份导出网表的哈希，再启动 CLI 执行 13 次检查；全部符合下表才退出 0，报告写入 `reports/editor-board/`。

| 工程改动 | 实际结果 |
|---|---|
| 正常设计 | 21 项契约通过，退出 0 |
| J1.3 / J1.4 交换；随后修复并重新导出 | 故障 4 项失败，退出 1；修复后 21 项通过 |
| U1.34 / U1.37 调试信号交换；随后修复并重新导出 | 故障 2 项失败；修复后通过 |
| 合并 3V3 与 GND；随后修复并重新导出 | 故障 5 项失败；修复后通过 |
| J1.5 保留脚接到 3V3；随后修复并重新导出 | 故障 1 项失败；修复后通过 |
| 所有网络仅改名 | 拓扑比较退出 0，8 个更名提示；命名契约仍须另行审查 |
| 正常版与最终修复版比较 | 退出 0，无拓扑变化 |

## 重新从工程导出

先由下面的辅助命令生成名称一致的独立副本。`--projects-root` 使用本机官方客户端的本地工程根目录；目标必须不存在，不覆盖已打开的工程，不改动仓库中的捕获件：

```sh
python scripts/prepare_editor_project.py --source examples/editor-board/project-normal --projects-root /projects --name InterfaceGate-Normal
python scripts/prepare_editor_project.py --source examples/editor-board/project-final-repaired --projects-root /projects --name InterfaceGate-Repaired
```

在客户端分别打开这两个 `.eprj3` 一次以建立索引，或通过官方 CLI `open --path /projects/InterfaceGate-Normal/InterfaceGate-Normal.eprj3` 打开；保存并关闭该副本后再执行下面的只读导出。新客户端应先核对 `--help`、`doctor` 与安装版本的 API 文档。

```sh
python scripts/run_resilient.py --eda-cli /path/to/easyeda-pro --project-copy /projects/InterfaceGate-Normal/InterfaceGate-Normal.eprj3 --revised-project-copy /projects/InterfaceGate-Repaired/InterfaceGate-Repaired.eprj3 --contract examples/editor-board/contract.json --protect J1 J2 J3 --live-timeout 60 --out reports/my-editor-run
```

需要的是已被客户端索引、名称与目录相符的单页工程副本。若索引名称重复，可传 `--project-id` 与 `--revised-project-id`，UUID 由 `dmt_Workspace.getWorkspaceTree()` 查询，不可套用本机记录中的 UUID。导出器同时核对载入工程的 UUID 与目录，拒绝选错工程。只关闭本次创建的会话。

实际端到端记录见 [正常/修复](../../docs/evidence/editor-live-repaired/summary.json)和[故障改版](../../docs/evidence/editor-live-fault/summary.json)。后者总退出 1 是预期的拦截结果。此处工程复验指数字设计与导出链路，不是物理板上电。
