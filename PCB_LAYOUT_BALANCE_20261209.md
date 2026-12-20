# MX_IMU HAT：整板布局与走线优化

2026-12-09 · [PCB 工程板](MX_IMU.kicad_pcb) · KiCad 10.0.8。

| 区域 | 本版调整 | 几何复核与取舍 |
|---|---|---|
| 正上方 · Pi SPI | 将使能反相器 U10 与 C28、R16、R17 成组放在 U8 左侧。 | U10→U8 的 OE 走线 **9.55 → 4.47 mm**；GPIO 片选到 U10 小幅增加约 2.77 mm，但从两次换层改为全正面。主 SPI 数据线、现有换层孔及其相邻参考铜的中心线覆盖未退化。 |
| 右上正面 · 舵机储能 | 将 C33 从背面移到正面 `(86.70,82.20) mm`，R38 靠近；分别用三只 Ø0.80 / 钻 Ø0.40 mm 通孔接输出母线与地。 | 避开原 C33 与散热器的潜在背面干涉。Q3 到 C33 最短铜线投影 **12.46 → 7.20 mm**，新增一次并联过孔换层；舵机主电流仍走背面宽铜，不经电容过孔。以 3.0 mm 铜线替代原电容焊盘处的公共连接，重接 F3–F5 分流，三个分支最窄处均未减小，D6 钳位支路保持。 |
| 背面 · 三路 PWM | R31/R30/R29 同向移至 J9/J10/J11 各自的信号脚附近，从原通孔焊盘在背面出线。 | 输出脚到下拉电阻的铜线分别由约 **9.70 / 11.42 / 16.39 mm** 缩至 **3.80 / 2.41 / 1.89 mm**，不增加信号过孔；保留正面 PWM 主线与串阻。 |
| 整板 | 整理板名和 SPI、舵机电源、PWM、两路 I²C 的丝印，合并或去除 **48 段**共线重叠、连续的走线对象。 | 共线整理不改变这些对象的铜形；全板走线对象 877 → 858、通孔 232 → 240。J1 从左侧插拔的安排、J2/SWD、其他固定接口、IMU 和晶振、板框及安装孔均保持。未为排满空位迁移传感器或重布关键主干。 |

长度均为板面铜线投影，不含封装和过孔垂直段。比较过上方 SPI 偏置排成一行的候选，因可能拉长 SCK/MOSI 枝线而不采用；CAN 5 V 绕行未找到不降线宽的同层短通道，保留原路径。

## 静态检查与剩余验证

- 7 页原生 ERC **0**；全板重填并保存、重新读回各为 **0 DRC 错误 / 0 未连接 / 0 原理图一致性差异**；仅保留原有 **33 条库封装差异警告**，未改规则、豁免、原理图或库。PCBRouteAgent 只作本地候选规划，KiCad 10 原生写板验证；没有上传或使用整板官方评分。
- 使用 Pi 5 和 Active Cooler 官方机械图的安装孔/固定销对位。背面三个 0603 的放大本体包络距图示最近结构约 **1.0–1.5 mm**（仅平面初筛）；仍须确认实装 FFC 弯曲、PoE、焊脚和风道。C33 现在也要复核正面外壳净高及与 D6 的装配/返修空间。原 J1 与相邻 I²C 线束的插拔检查仍适用。
- **未放行上电或制造。** 需测舵机母线压降、带载温升和回馈尖峰，以及 SPI 首拍、掉电和接口 ESD。9 A 仍为启动/堵转峰值验证工况，约 4.5 A 仍只作连续温升验证目标。

[正面](output/layout-balance-20261209/front.png) · [背面](output/layout-balance-20261209/back.png) · [重填 DRC](output/layout-balance-20261209/drc-refilled.json) · [保存后 DRC](output/layout-balance-20261209/drc-saved.json) · [设计与哈希审计](output/layout-balance-20261209/native-audit.json) · [走线几何](output/layout-balance-20261209/balance-geometry-audit.json) · [机械初筛](output/layout-balance-20261209/mechanical-screen.json) · [改版前 PCB 备份](output/layout-balance-20261209/before-layout.kicad_pcb)

四层审查图：[F.Cu](output/layout-balance-20261209/layers/MX_IMU-F_Cu.svg) · [In1.Cu](output/layout-balance-20261209/layers/MX_IMU-In1_Cu.svg) · [In2.Cu](output/layout-balance-20261209/layers/MX_IMU-In2_Cu.svg) · [B.Cu](output/layout-balance-20261209/layers/MX_IMU-B_Cu.svg)
