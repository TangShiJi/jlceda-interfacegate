# 官方 CLI 上手练习：锂电池供电、Type-C 充电的 555 呼吸灯板

使用官方 EasyEDA Pro 国际版 Windows 4.1.128.eafc08c8，通过 CLI 新建并编辑原理图、导入 PCB、布局布线及导出文件。交付可编辑的[完整 .eprj3 工程目录](project/InterfaceGate%20555%20Type-C%20Practice)、[原理图](schematic.png)、[顶层装配图](pcb-top.pdf)、[底层装配图](pcb-bottom.pdf)、[BOM](bom.pdf)与 [Gerber](gerber.zip)。最终版本 20 个器件，72 个逻辑脚；原理图与 PCB 逐脚网络一致，编辑器详细 DRC 错误列表为空、布尔 DRC 返回 true、飞线为 0。见[记录及哈希](export-record.json)和[PCB 回读结果](pcb-connectivity.json)。

## 电路与边界

- 采用 TLC555IDR CMOS 定时器，适用于单节锂电池电压；没有用最低供电要求较高的普通双极型 NE555。R4/R5 均为 330kΩ，C4 为 10µF，理想稳态周期约 `ln(2) × (R4 + 2R5) × C4 = 6.86s`，实物受电容有效容量等影响。
- R6 22kΩ、C6 47µF 使 555 输出缓变，驱动 MMBT3904LT1G 射极跟随级，再经红 LED 和 R7 1kΩ 限流。基极 1、发射极 2、集电极 3。亮度依赖电池电压、LED 压降及晶体管参数；没有把理想计算写成实测波形。
- USB-C 仅取 5V 电源：CC1、CC2 各接独立 5.1kΩ 下拉；数据/SBU 脚 NC。TP4056 的 PROG 为 12kΩ，按选用器件资料对应约 100mA 级充电；不进行 USB PD 协商。
- J2 接带保护的单节锂电池包，SW1 的中间脚接电池正极，两侧分别接充电 BAT_CHG 与负载 BAT_RUN。选择充电位置会断开灯的负载，避免负载电流干扰充电终止判断；不支持边充边亮。TEMP 接地按器件资料关闭外部温度检测；工程不包含电芯温度保护电路。
- 本次交付是数字工程及制造数据练习。尚无打样、焊接、实际充放电或光学波形记录；DRC 不证明电池系统安全、模拟性能或量产适用性。

## 复核

在仓库根目录运行：

```sh
python examples/555-practice/verify.py
python -m interfacegate check examples/555-practice/board.enet --contract examples/555-practice/contract.json
```

两条命令均应退出 0。第一条核对保存的工程/制造文件哈希、契约、72 个脚的 PCB 网络和实际 DRC 记录，属于证据复核。重新执行 DRC 时，用官方客户端打开工程目录下同名 `.eprj3`，进入 PCB1 执行 DRC，预期无错误和飞线。

参数依据：[TI TLC555](https://www.ti.com/product/TLC555)、[onsemi MMBT3904](https://www.onsemi.com/download/data-sheet/pdf/mmbt3904lt1-d.pdf)、[所选 TP4056 资料](https://atta.szlcsc.com/upload/public/pdf/source/20211011/37515E71BA298E23D23475482C49633D.pdf)。器件来源、封装、料号和资料链接保留在工程属性中；没有附带厂商数据手册副本。
