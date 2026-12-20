# Pi 5 IMU 扩展板：设计核对记录

本记录区分**原理图/网表已核对**、**待修改**和**待实测**。量产过的 `Hardware-Timon_IMU` 是参考基线，不在原工程上改料、改线或改固件。

## 当前原理图：STM32 串口替代 USB（2026-12-08）

- J1 使用与 J5/I2C1 同料号的四针侧插 [JST GH SM04B-GHS-TB(LF)(SN)](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf)，节距 1.25 mm，标准封装与 J5 相同。**1=GND、2=板端 RX、3=板端 TX、4=NC（不供电）、MP 接地。** 插头相同不代表与 I²C 电气兼容，线束须区分。
- 外部 3.3 V UART 的 TX 接 J1.2、RX 接 J1.3，并共地；不接 5 V 逻辑、RS-232 或转接器电源。板掉电时不要从外部驱动串口。J6 仍是独立的 Pi UART，脚序和供电不变。
- R39/R40 各串联 100 Ω，R41（47 kΩ）在 MCU 侧上拉 RX；U3 改接两条 J1 侧串口信号作 ESD 保护。已删除 USB-C、CH340E、USB 开关、VBUS 检测及桥接活动指示灯；保留 MCU 状态 LED1。
- J1 现位于正面左侧缺口，向左插拔；左上方原位的 **J2** 才是 5 针 JST GH SWD。位置、针序与布线复核见 [左侧 UART 布局优化](PCB_LAYOUT_LEFT_20261209.md)。
- KiCad 10.0.8 原生 ERC：7 页 **0 项**。原生网表逐针核对，400 个非 USB→UART 改版的引脚网络保持不变。见 [原理图 PDF](output/schematic-uart-20261208/uart-schematics.pdf)、[ERC](output/schematic-uart-20261208/erc.json)和[网表校验](output/schematic-uart-20261208/netlist-check.json)。2026-12-09 已同步 PCB，见 [本版 PCB 复核](PCB_UART_LAYOUT_20261209.md)；未放行上电或投板。

## 原版外部振荡器 U5

- 原工程的 [`production/bom.csv`](../../Hardware-Timon_IMU/production/bom.csv)（U5）及 `production/backups/MX_IMU_2025-11-27_23-09-10.zip` 中的 BOM 都写 `X1G0059610004`，原 PCB 在 U5 处印 `8M XO`。`MCU.kicad_sch` 嵌入的库符号名和默认 MPN 写了 `12 MHz`，但 U5 实例料号覆盖为 BOM 中的料号。这里是资料冲突，不是量产故障的证据。
- [Epson SG3225CAN](https://download.epsondevice.com/td/pdf/app/SG3225CAN_en.pdf) §1-3 订货表：`X1G005961000415` 为 **8 MHz**，同档 12 MHz 为 `X1G005961000615`，末两位 `15` 是包装代码。§9-3：1 `/ST` 接高使能，2 GND，3 CMOS OUT，4 VCC。原图网络与此一致：`+3.3V/GND/HSE_IN/+3.3V`（按 1/2/3/4）；U4.5 PH0 收时钟，U4.6 PH1 不接。
- **结论：8 MHz 是现有生产资料支持的规格，不是实物实测值。** 当前不更换料号、不改 U5 网表或固件；如果有替代料记录，以贴片订单、器件顶标或上电测量 U5.3 为准。固件联调时再核对 `HSE_VALUE` 和 HSE bypass（有源时钟输入，不是无源晶体）。PCB 保留原 HSE 短走线及 C15 去耦。

## 关键引脚（按 KiCad 原生网表）

| 路径 | 实际引脚与功能 | 官方依据 |
| --- | --- | --- |
| Pi SPI0 → STM32 SPI2 | J4.24 GPIO8 CE0 → U8.4/11 → U4.33 PB12 NSS；J4.23 GPIO11 SCLK → U8.2/13 → U4.34 PB13 SCK；J4.19 GPIO10 MOSI → U8.3/12 → U4.36 PB15；U4.35 PB14 MISO → U8.10/5 → J4.21 GPIO9。U4 这四个脚是 AF5。 | [Pi GPIO](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#gpio-and-the-40-pin-header)、[RP1 §3.1](https://datasheets.raspberrypi.com/rp1/rp1-peripherals.pdf)、[ST DS8626 Rev 12](https://www.st.com/resource/en/datasheet/dm00037051.pdf) LQFP64 引脚定义及 AF 表、[TI TXU0304](https://www.ti.com/lit/ds/symlink/txu0304.pdf) 表 6-1 |
| STM32 SPI1 → IMU | U4.21/22/23 PA5/6/7（AF5）→ U6.13 SCLK / U6.1 SDO / U6.14 SDI；PB0/U4.26 作 U6.12 `/CS`，PA4/U4.20 收 U6.4 INT1。U6.5 VDDIO、U6.8 VDD 均接板上 3.3 V；U6.3/6/7 接地，2/10/11 不接，9 接 ASEK 输出。 | ST DS8626；[TDK DS-000347 v1.9](https://d17t6iyxenbwp1.cloudfront.net/s3fs-public/2026-06/DS-000347%20ICM-42688-P%20v1.9.pdf) 表 10、图 7、表 11 |
| Pi 供控制板 | J4.2/4 `RPI_5V` → FB4 → `+5V`，供 CAN 及辅助输出支路；J4.1/17 `RPI_3V3` → FB2 → `+3.3V`，供 STM32 和逻辑。无 USB 入口，舵机正电源由 J8 独立输入。 | 当前原生网表 |
| STM32 USART1 | J1.2 → R39 → U4.43 PA10（RX）；U4.42 PA9（TX）→ R40 → J1.3，均为 AF7。U3.2/U3.1 分别接 J1 侧 RX/TX，U3.3 接地。 | [ST DS8626](https://www.st.com/resource/en/datasheet/dm00037051.pdf) 引脚定义及 AF 表；[TI TPD2E2U06](https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf) §5、§10 |

## 布线后的验证事项

1. **SPI 首位和掉电。** 当前 U10 反相 CE0 后驱动 U8 公共 OE，片选、时钟和数据可能先后恢复驱动。TXU0304 §7.11 在 3.3 V/3.3 V 下，数据路径最长 11 ns，但 OE 到 B 端的开启时间为 1.8–27 ns（−40～85°C）。优先验证方案：U8 的 Pi→STM32 通道在两边供电有效时常开；Pi 侧用单独的 `/OE` 三态缓冲器（例如 [SN74LVC1G125 DBV](https://www.ti.com/lit/ds/symlink/sn74lvc1g125.pdf)）控制 MISO，保留 CE0 上拉、STM 侧 NSS 空闲上拉和电源域隔离。U8 的 Ioff/VCC isolation 不是任意欠压都有保证；测试 Pi STANDBY（5 V 在、3.3 V 不在）、两侧掉电顺序及共享 SPI 总线。DS8626 表 55 的 NSS 建立条件是 4 个 PCLK 周期（PCLK1=42 MHz 时约 95 ns，不含板级延时）；测 PB12 到 PB13 的实际间隔，再提高 SPI 速率。固件按硬件 NSS、帧长度/超时判定帧尾，不只等 `BSY`（[ST ES0182](https://www.st.com/resource/en/errata_sheet/es0182-stm32f405407xx-and-stm32f415417xx-device-errata-stmicroelectronics.pdf) §2.12.5）。
2. **Pi 供电余量。** 确认 FB2/FB4 的料号、DCR、额定电流及 Pi 负载预算；测磁珠后压降、浪涌和 Pi 待机/掉电时序。C2/C4 是 FB2 两侧滤波电容，不再按旧 U2 的 LDO 稳定性要求检查。保留 VCAP1/2 各自的 2.2 µF 去耦和回流。
3. **UART 台架验证。** 已更换 J1 封装和移除旧 USB 铜线，逐针核对 GND、RX、TX、NC 和 MP；U3 短接至实填 GND。J1 标有 `UART 3V3` 和针序，J5 标有 `I2C`，J6 标有 `PI UART`。仍需按目标线长和波特率确认波形、ESD 和掉电行为，并用线束标识防混插。ESD 器件不等同于过压或掉电隔离。
4. **IMU 外时钟。** [Abracon ASEK](https://abracon.com/oscillators/asek.pdf) 的 1 `/INH` 由 PB11 控制（高或悬空时运行）、2 GND、3 OUT、4 VDD；32.768 kHz 落在 TDK 31–50 kHz 范围内，启动上限 28 ms。TDK 的 pin 9 默认选择 INT2，不默认接收时钟。先用内部时钟通讯，禁止 INT2 驱动，设 `INTF_CONFIG5[2:1]=10`（Bank 1/0x7B），等 ASEK 输出稳定后才使能 `RTC_MODE`（Bank 0/0x4D bit 2），并核对 FIFO 时间戳换算（§12.7）。检查复位期间 PB11 高阻时的引脚状态，避免两个输出对驱；验证启动失败后的内部时钟回退。TDK 明确要求 U6.7 接 GND，PCB 复查引脚到地平面的实际通路。

交叉参考： [SUSTAINA-OP IMU 模块](https://github.com/SUSTAINA-OP/ICM-42688-P-Module) 仅用来对照 SPI 和去耦；其原理图自述未实测，保留脚以 TDK 文档为准。[OpenEnergyMonitor emonPi3](https://github.com/openenergymonitor/emon32/tree/main/pcb/emonpi3) 也采用 TPS2116DRLR；与 [TI EVM](https://www.ti.com/lit/pdf/slvubz0) 和 [Pololu 开放原理图](https://www.pololu.com/product/3728) 对照切换结构，不照搬电容或门限值。

## PCB 机械基线

以下保留历史布局检查点；USB-C 和旧电源布局不代表当前版本。当前机械约束与未确认净空见 [本版 PCB 复核](PCB_UART_LAYOUT_20261209.md)。

- 板框取用户给定 B+ 模板：65 × 56.5 mm，四角 R3，左侧缺口 5 mm 深，另保留 2 × 17 mm 圆头槽；`MECH1` 基准 `(61.5, 65.0)` mm。删除原板的独立 `Edge.Cuts`，不再叠加旧外框和旧孔。PCB 四层、1.6 mm 不变。
- 安装孔 H1/H2/H3/H4 正面查看依次为左上 / 右上 / 左下 / 右下，中心距 58 × 49 mm，钻孔 Ø3 mm；Pi 孔 Ø2.7 mm，配 M2.5 螺柱。底面 J4 的 pin 1 `(37.4, 66.378)` mm、pin 2 在其上方 2.54 mm；40 个焊盘中心已逐一对照模板，最大数值差 0.000001 mm。J4 pin 1 仍为 `RPI_3V3`，pin 2/4 仍为 `RPI_5V`。
- 对照 [Pi 5 机械图](https://pip.raspberrypi.com/documents/RP-008347-DS-raspberry-pi-5-mechanical-drawing.pdf)、[Active Cooler 机械图](https://pip.raspberrypi.com/documents/RP-008187-DS-raspberry-pi-5-active-cooler-mechanical-drawing.pdf)、[HAT+ §7](https://datasheets.raspberrypi.com/hat/hat-plus-specification.pdf) 和 [MisterHW 的 Pi 5 开源模板](https://github.com/MisterHW/RPi5-HATplus)。目标 16 mm 板间距；底面不新增元件，J4 用合适的 40 针延长排针。13.70 mm 为风扇组件图面总高，不是装配公差证明。模板原有缺口和槽不能当作 Pi 5 两路 CSI/DSI 的穿线保证；在实际叠装中检查 FFC 弯曲、风扇线、PoE 接头、焊脚突出量、插合深度和风道。未装 ID EEPROM，不宣称 HAT+ 合规。
- 本批拆除 72 段旧走线和 17 个旧过孔，未改其余铜线和 83 个封装的焊盘网名。J1 附近的旧 `+5V` 走线短接了新 `USB_VBUS` 和 `+3.3V`；跨过圆头槽的旧铜也已拆除。重填后 KiCad 短接、阻焊桥接、铜到板边违规均为 0；剩余 3 个热焊盘连接错误、54 个警告（其中 44 个封装库差异）、92 项未连接。原理图 ERC 0 项，351/351 引脚网络一致，原理图/PCB 对照 0 项。USB 和 5 V 待重布，不可上电或投板。

## MCP 摆位检查点

- `imu_hat_layout`（KiCAD-MCP-Server 2.9.0）移动并保存了 [25 个器件](placement-hat.json)。电源 U9 靠近 J4 的 Pi 5 V 引脚，SPI U8/U10 靠近 J4 的 SPI0 引脚，USB 电路位于右侧。未移动 U4/U5/U6、J4 或安装孔。仅删除复核过的 16 段旧线和 11 个旧过孔，没有改 DRC 设置或添加豁免。
- [HRO TYPE-C-31-M-12](https://www.krhro.com/Product-Details/726.html) 的 J1 改到 `(90.80, 80.57026)` mm、90°。由量产封装定位柱中心 `x=88.20 mm` 到新右板边 `x=94.00 mm` 为 5.80 mm，料图标称 5.79 mm。沿用原量产封装和焊盘。仍须实际检查外壳、插头和线缆间隙；I2C1、Serial1 的 [JST GH](https://www.jst.com/wp-content/uploads/2025/06/eGH.pdf) 侧插基准待校正到新板边。
- 摆位阶段重填并保存了原四个铜区，未修改其边界。扩铜另见下一节。
- KiCad 10.0.8 保存铜区 DRC 与临时重填 DRC 计数相同：热连接错误 3（U11.1/U11.5、R5.2），警告 93（44 项库封装差异、49 项丝印），未连接 85，原理图/PCB 对照 0 项。网表转移 351/351。原生正反面渲染及报告见 `output/placement/mcp-batch1-*`。这些结果不代表装配验证或制造放行。

## HAT 四层铺铜

- 通过 `imu_hat` 的原生 IPC 工具 `pcb_add_zone` / `pcb_delete_items` 替换 4 个旧区，再 `pcb_refill_zones` / `pcb_save`。保存后确认仅有 4 个区：F.Cu、B.Cu、In1.Cu 为 GND（分别优先级 0、3、1），In2.Cu 为板上 `+3.3V`（优先级 2）。不以重复铺铜叠加旧边界。`RPI_3V3` 仍与 `+3.3V` 独立；`RPI_5V`、`USB_VBUS` 与 `+5V` 之间没有跨网铺铜。
- 铜区边界随 HAT 圆角和缺口，范围 `x=29–94 mm`、`y=61–117.5 mm`；KiCad 填铜按现有 0.5 mm 铜到板边规则避开板边和圆头槽。保存后重新读取确认四区均已填充，间距 0.508 mm、最小铜宽 0.25 mm、热焊盘隔离和辐条均 0.5 mm、连接模式 1、孤岛移除模式 0、孤岛面积阈值字段 10 mm²，均与旧区相同。未改板框、器件位置、走线或 DRC 规则。
- ERC 0 项，焊盘网名 351/351 一致。KiCad 10.0.8 保存铜区 DRC 与独立临时重填 DRC 的发现完全一致：热连接错误 7（R5.2、U11.1/U11.5、J1.A1/B12 和 J1.A12/B1 两组共位焊盘），93 条警告，66 项未连接，0 原理图/PCB 对照异常；无短接、铜到板边违规或豁免。板子仍不可上电或投板，后续补接地路径和未完布线。原生正反面渲染及检查见 `output/placement/mcp-pour-*`。

## 知识库审计与修复（2026-12-13）

依据 `pcb-knowledge-agent` 的 30 条规则逐条判定（12 条适用：5 符合、3 部分符合、3 不符合、1 条 PCB 层无法验证；18 条不适用）。报告在 [知识库审计](output/knowledge-audit-20261213/README.md)，取证数据与脚本同目录。**报告基于修复前的 PCB 快照**；本节记录之后的改动。

- **补 NRST 上拉 R42 = 10 k**（`Device:R_Small`，0402，B.Cu）：pin1 `+3.3V`、pin2 `NRST`。原设计只有 SWD 座，NRST 无上拉。
- **补 VDDA 去耦 C39 = 100 nF**（`Device:C_Small`，0402，B.Cu）：pin1 `+3.3VA`、pin2 `GND`，接在现成的 `+3.3V→+3.3VA` 磁珠之后。
- **补 J8 入口 TVS D7 = SMAJ15CA**（SMA，B.Cu）：pin2 接 `SERVO_IN`、pin1 接 `GND`，焊盘中心距 J8.1 3.29 mm，满足“入口 TVS ≤5 mm”。原板最近的是 F2 之后的 D5，距 41 mm。放置约束与取舍见 [舵机电源改版方案](SERVO_POWER_PLAN.md) 的“J8 入口 TVS（D7）”一节。
- 三处改动后按工程规则重跑：**DRC 33 条，全部为既有 `lib_footprint_mismatch`**，净空/孔距/短路/未连接/原理图一致性 0，与修复前的基线完全一致；ERC 0。规则、豁免、板框、叠层与既有器件未改。
- **未做（已记录待办）：** 6 处次级 IC 去耦距离 2.0–4.5 mm（要求 ≤2 mm）；电源铜宽/孔数已到几何上限，按实测把连续能力收紧到约 2.9 A 合计，9 A 只作瞬态验证。

## 接口丝印补全（2026-12-14）

目标：每个对外连接器在板上都能直接读到位号、接口名称与引脚定义。约束是**不移动元件、不改规则、不改板框、不加豁免**，只增删或移动本板自有的丝印文字与可见位号字段。

### 规范

- 新标签字高 0.60 mm、字宽 0.42–0.45 mm、线宽 0.09 mm（≥ 规则下限 0.6 / 0.08）。
- 位号沿用原 0.85–1.0 mm；J1、I2C1 的位号由 F.Fab 改到 F.Silkscreen，装配时可直接识别。
- 文字避开焊盘、阻焊开窗、槽与板边，并避免丝印互压；DRC 的 `silk_overlap`、`silk_over_can` 全程为 0。

### 各接口落位（F.Silkscreen，另注明者除外）

| 连接器 | 引脚网络（pin1 →） | 丝印内容 | 落位 |
|---|---|---|---|
| J1（UART） | GND / UART1_RX_EXT / UART1_TX_EXT / NC | `1GND 2RX`＋`3TX 4NC`，竖排 `J1 UART` | 焊盘右侧 x42.6–46.0、y88.0–90.3 |
| J2（SWD） | SWCLK / SWDIO / NRST / GND / +3.3V（经 22 Ω R10/R11/R9 到 MCU） | `1SWCLK 2SWDIO`＋`3NRST 4GND 5 3V3`，另加 `SWD` | 焊盘上方净空带 y69.2–71.1 |
| J3（CAN） | CAN_AUX_OUT / CAN+ / CAN− / GND | `AUX + - G` | 焊盘上方 y110.4–111.1 |
| J5（Pi I2C 备用） | GND / RPI_SCL / RPI_SDA / RPI_3V3 | `1 GND`、`2 SCL`、`3 SDA`、`4 3V3` 四行 | 焊盘右侧，逐针对齐 |
| I2C1 | GND / RPI_SCL / RPI_SDA / RPI_3V3 | 同上四行 | 焊盘右侧，逐针对齐 |
| J6（Pi UART） | GND / RPI_RXD / RPI_TXD / RPI_3V3 | `1 GND 2 RXD`＋`3 TXD 4 3V3` | 焊盘上方 y108.8–111.1 |
| J7（CAN） | 与 J3 相同 | `AUX + - G` | 焊盘上方 y110.5–111.5 |
| J8（舵机电源） | SERVO_IN / GND | `5-12V`、`GND` | 端子内侧 |
| J4（40P） | — | `J4 RPI 40P` | **B.Silkscreen**，pin1 一侧 |

### 删除与搬移

- 删除 J1 旧逐针文字 `3V3`、`1G 2RX 3TX 4NC`，以及 4 条竖直网络名 `GND`/`SCL`/`SDA`/`3.3V`（新图例已覆盖）。
- `SWD`、`PI I2C`、`PI UART`、`CAN` 移到各自连接器旁的净空处；`CAN` 原位置被 U7/C40 焊盘压住，改到 U7 上方 `(47.90,103.50)`。
- J2 的逐针标签行不通：焊盘右缘 35.15 与最近过孔 35.52 之间只有 0.37 mm，容不下 0.6 mm 字高，因此改为焊盘上方的两行图例。
- J3/J7 是同一组网络（CAN_AUX_OUT / CAN+ / CAN− / GND），两处使用同一套四位置图例，配合 U7 上方的 `CAN` 块名阅读。

### 已知取舍：丝印与盖油过孔相切

板文件对所有 242 个过孔使用板级 `(tenting front yes, back yes)`，没有单独覆盖，即过孔盖油、无阻焊开窗。J3 的 `U/X`、J5 的 `1 GND`、J6 的 `3 TXD 4 3V3` 与原板既有的 `NRST`、`Boot0`、`8M XO`、`MCU I2C`、`PI I2C` 一样，个别字母与过孔环相邻或相切。KiCad 不对盖油过孔报丝印违规，成品是印在阻焊上的油墨，不影响可读性。若要完全 0 相切，只能挪过孔或把图例移到更远处，本轮未做——这需要在“不动器件/不走线”的约束下另行决定。（用户随后已授权在密集模拟/舵机区移动位号与相应过孔/走线，见下节。）

### 复核结果

- DRC：**33 条，全部为既有 `lib_footprint_mismatch`**；短路、净空、孔距、未连接、原理图一致性均为 0；`silk_overlap` 与 `silk_over_can` 为 0，与改动前基线完全一致。
- 规则未改：`min_clearance 0.12`、`min_copper_edge_clearance 0.5`、`min_silk_clearance 0.0`、`min_text_height 0.6`、`min_text_thickness 0.08`。
- 原生 F.Cu+F.Silkscreen、B.Cu+B.Silkscreen SVG 逐区目检：J2、J1、I2C1、J5、J6、J3、J7、J8、J4 背面均清晰可读，未压焊盘与槽。
- 未放行上电或制造；未提交、未推送。

### 密集模拟/舵机区第二轮重排（2026-12-15）

初始丝印补全之后，用户授权在密集模拟/舵机区移动位号与对应过孔/走线。本轮不改规则、板框、叠层或器件本体，只改丝印位置/字号、位号字段、1 个过孔及 2 条桩线。

- 净移动 13 个位号：C23、C24、C30、C37、FB2、F5、J1、J10、Q3、R35、R40、R41、U13；净移动 3 条板级文字：`GND`、`NRST`、`SERVO POWER`。R35 位号缩小到 0.85 mm（线宽 0.1275 mm），其余移动位号保持原字号。
- J3 扇出过孔 `/Connectors/CAN_AUX_OUT` 由 `(49.58,111.30)` 移到 `(48.05,111.85)`，F.Cu 桩线 `(49.58,111.90)-(48.05,111.85)` 与 B.Cu 桩线 `(48.05,111.85)-(51.17,112.90)` 同步重指；`AUX + - G` 图例回到原槽 `(50.05,110.72)`，不再压该过孔。
- **C38、R33 保留原位与 1.0 mm 字高。** C38 位号被 4 个 GND 过孔 `(80.22,85.74)`、`(80.22,86.76)`、`(80.70,86.22)`、`(80.82,87.18)` 与 C33 轮廓/C36 位号夹住；R33 位号被 D5 轮廓与 R32/C34 焊盘夹住。两处缩到 0.85 mm 并挪位时，可用净空仍不足，且曾新增 C38↔C33 轮廓、C38↔C36 文字、R33↔D5 轮廓共 3 条 `silk_overlap`，故回退原始位号位置与字号。
- 复核结果：DRC **33 条，全部为既有 `lib_footprint_mismatch`**；短路、净空、孔距、未连接、原理图一致性均为 0；`silk_overlap` 与 `silk_over_can` 为 0。`silk_qa2` 的文字距板边、文字压 NPTH、同层文字互压三项均 0。`silk_via_conflicts` 只剩原始设计已有的 5 处：C38 位号覆盖 4 个盖油 GND 过孔，R33 位号覆盖 1 个盖油 `VIN_FUSED` 过孔；板级盖油使这些不是阻焊开窗，丝印印在阻焊上，未降低规则或增加豁免。
- 目检：F/B 分区、J3/J7、J2、J1 与整板正反面原生 SVG（`--drill-shape-opt 0 --subtract-soldermask`）已复查；证据与差异清单见 [重排证据](output/knowledge-audit-20261213/evidence/silk-rearrange-20261215/)。未放行上电或制造；未提交、未推送。
