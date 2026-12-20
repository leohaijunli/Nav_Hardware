# MX_IMU HAT：UART 落板与 PCB 复核

> 下文是 J1 在右侧、C33 在背面时的验证基线。J1 此后[移至左侧](PCB_LAYOUT_LEFT_20261209.md)；当前布局、C33 正面位置及最新 DRC 见 [整板布局与走线优化](PCB_LAYOUT_BALANCE_20261209.md)。

2026-12-09 · 对象：[`MX_IMU.kicad_pcb`](MX_IMU.kicad_pcb) · KiCad 10.0.8 / PCB 格式 `20260206`。

**状态：布线和静态检查已完成；未放行上电或制造。** 未调整规则或添加豁免，未改原理图、板框/槽、四层铜区边界、安装孔、J2–J11 固定接口或 `Hardware-Timon_IMU/`。

| 原生检查 | 旧 PCB 对本版原理图 | 本版 PCB 重填 / 保存后读回 |
|---|---:|---:|
| PCB 规则错误 | 7 | **0** |
| PCB 规则警告 | 181 | **33**（均为库封装差异） |
| 未连接 | 25 | **0** |
| 原理图/PCB 一致性异常 | 51 | **0** |
| 原理图 ERC | 0 | **0**（7 页） |

网表逐针复核：112 个器件、133 个原理图网络，413 个唯一引脚网络映射（含重复编号的固定脚在内核对 419 个 PCB 焊盘）。旧 PCB 基线 SHA-256 `49d720c0b7fadbafbe1001341399582e2251e58dd3fab2629b6db2627fe8254d`；新板 SHA-256 `25ece41d6422905a70f11ddc64ee12fe362380b6085397eea2241af7f35857f4`，固定对象见 [原生复核](output/pcb-uart-20261209/native-audit.json)。

## 布局和回路

| 对象 | 已做修改及静态证据 | 待验证 |
|---|---|---|
| J1 / USART1 | 右侧朝外的 JST GH 四针，1 GND、2 板端 RX、3 板端 TX、4 NC，两个 MP 接地。取消 USB-C/CH340E 电路和相关铜；R39/R40 串 100 Ω、R41 上拉 MCU RX。接口至 U3 和串阻均在 F.Cu，U3.3 到地孔约 1.01 mm，孔实接 In1.Cu、B.Cu 地铜。J6 Pi UART 独立不变。J1 焊盘到板边最小约 0.65 mm，连接器插口较板边内缩约 0.90 mm。 | UART 波形、板掉电状态、ESD 和实物插拔。不得混插 J5 I²C；J1 不供电，外部不得驱动未上电板。 |
| Pi SPI0 / U8 / U4 SPI2 | NSS、SCK、MOSI、MISO 及 R20/R21/R22 偏置已连通。四路主干在 B.Cu 错列走线并作 45° 转角，U8→U4 主路径约 14.7–17.4 mm（不计过孔垂直段）。保留 STM32 的 PWM 扇出，并在 MCU 端 `(61.90,87.50)` 补一处实接 F.Cu、In1.Cu、B.Cu 的地孔，距四个 SPI 换层孔约 1.4–2.5 mm。U8 端未找到同时接三层地铜的同等近端位置，复用现有地连接。 | 相邻内层为 In2.Cu `+3.3V` 而非地；反焊盘造成局部参考间断。地缝合不能代替换参考层的回流。待测 OE/片选至首拍、SCK/数据边沿、MISO 高阻及 Pi 掉电，见 [设计核对](DESIGN_REVIEW.md)。 |
| 地与去耦 | J3.4、U12.2、C24.2 补近端地路径；连通 C25/C31 的原隔离铜区和 U14.2。J4.39 以背面短接连回主要 GND 铜区，未额外打孔；J5 地脚调整热辐条方向，最小 2 辐条规则不变。C30.1 到 U12 VS（5）经现有过孔的平面投影走线约 3.0 mm，U12.1/5 仍同属 `VIN_FUSED`。C32 移近 U13.14，供电通过 In2.Cu，地回路复用近端孔；两端供电孔中心距约 3.51 mm，不是同层直连。 | U12/C30 和 U13/C32 的高频去耦、保护控制器与电压门限实测仍待做。 |
| 舵机功率 | F2 原位。J8→F2 的原 0.70 mm 窄颈改成主通道最窄 1.30 mm；另有 0.95 mm、合计约 0.66 mm 长的单孔分支引出，不是全电流主干。两处单孔换层改为 4 孔和 3 孔（均 Ø0.80 / 钻 Ø0.40 mm）；进入 J8 的背面段 2.85 mm。F2 后到 Q2 的入口段由 1.25 加到 1.48 mm，随后仍保留 2.30 mm 段；C33.1 原修正的分流保留。正背两面为 J8.2 补宽 1.30 mm 的短铜入口，In1 实际填充区的几何筛查仍可达 J9/10/11 地及 C33 地附近。D6 移到正面，钳位支路约 12.35 → 2.71 mm（平面投影），两孔接输出母线、两孔回地。 | 不等于开路/短路、反接、浪涌、DC 压降和温升实测通过。1 oz 走线的冷态几何估算约 31 → 21 mΩ，只计输入走线，不计端子、孔壁、电流分配、回流或温升。每路 3 A、合计 9 A 仅是峰值工况，约 4.5 A 合计仅是热验证目标。 |
| CAN / 丝印 | J3/J7 仍是 1 辅助电源输出、2 CANH、3 CANL、4 GND。R12/R13 各 60 Ω、默认 DNP，C22 4.7 nF 接分裂中点；仅在物理总线末端按拓扑成对装 R12/R13。辅助电源 F1/D4 保留。清除旧 USB/错误电源标识，重排 J1、J5、J6、J8、J9–J11 和 IMU/SWD 标识；个别密集位号只保留在装配层。 | CAN 端接实物 BOM、D3 泄放和差分共模待验证。 |

## 封装与机械待关项

- **33 项封装差异保留原警告。** 32 个 R/C/FB1 的铜焊盘、孔、有效阻焊/钢网尺寸一致，差异在 F.Fab/F.Courtyard、3D 引用和描述；C10.2/R5.2 另有板内热连接属性，与量产基线及本次热连接调整分别记录。J4 的 40 个焊盘几何在启用的四层及阻焊层均一致；库比较还显示未启用内层掩码的表示差异。不做全板库刷新。详见 [逐封装对照](output/pcb-uart-20261209/footprint-audit.json)。
- **16 mm Pi 5 叠装未过机械验证。** 以 [Pi 5](https://pip.raspberrypi.com/documents/RP-008347-DS-raspberry-pi-5-mechanical-drawing.pdf) 和 [Active Cooler](https://pip.raspberrypi.com/documents/RP-008187-DS-raspberry-pi-5-active-cooler-mechanical-drawing.pdf) 官方图的两枚固定销作基准，风扇约 30 × 30 mm 的平面投影与背面 C33（中心 `(87.50,90.70)` mm，Ø8 × 6.5 mm 标称）边缘有潜在重叠。图上 13.70 mm 是散热器组件总高，不是可从 16 mm 直接扣减的安装高度。必须用实物确认 C33 到散热器、Pi 焊脚、FFC 和 PoE 接头的净空，以及线缆弯曲和风道。J8 与 J9/J10 courtyard 间约 0.35 mm，J9 至槽约 0.185 mm，J11 至右板边约 0.085 mm；均不是插头的操作裕量。未装 ID EEPROM，不声明 HAT+ 合规。
- **台架验证前仍需明确条件。** 核对 C33 实际料号、孔壁最小镀铜、几个功率端子的额定值与分断能力、板厂叠层和铜厚。确认 J8 只接外部 5–12 V（兼容普通 3S 满充 12.6 V，须同时满足舵机额定）；Pi 与舵机域只共地。此记录没有生成或放行制造文件。

## 复核证据

- [重填后 DRC](output/pcb-uart-20261209/final-refilled-drc.json) · [工程板保存后 DRC](output/pcb-uart-20261209/final-saved-drc.json) · [ERC](output/pcb-uart-20261209/erc-20261209.json) · [局部几何](output/pcb-uart-20261209/geometry-audit.json)。工程目录中原有的 `MX_IMU_drc_violations.json` 属于旧版，不用于本版验收。
- [正面](output/pcb-uart-20261209/final-front.png) · [背面](output/pcb-uart-20261209/final-back.png) · [装配图](output/pcb-uart-20261209/assembly-review.pdf)
- 四层原生图：[F.Cu](output/pcb-uart-20261209/layers/MX_IMU-F_Cu.svg) · [In1.Cu](output/pcb-uart-20261209/layers/MX_IMU-In1_Cu.svg) · [In2.Cu](output/pcb-uart-20261209/layers/MX_IMU-In2_Cu.svg) · [B.Cu](output/pcb-uart-20261209/layers/MX_IMU-B_Cu.svg)
- PCBRouteAgent `0.1.0` 的本地 `route_agent.exec.maze` 参与 UART、SPI 偏置、局部接地和功率寻路；焊盘、间距及写板/填铜由 KiCad 10 原生复核。未降级、未上传，无本板官方 `score`。尝试把 F2 移近 J8 的方案虽使输入缩为约 4.41 mm（3.0 mm 宽），但未找到满足宽度的 F2→Q2 通道，未采用。兼容性见 [PCBRouteAgent 历史审查](PCB_ROUTE_AGENT_REVIEW.md)。
