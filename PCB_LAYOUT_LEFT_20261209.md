# MX_IMU HAT：左侧 UART 布局优化

> 下文保留左移 UART 的原始验证记录。J1/J2 的位置和走线在后续优化中保留；当前正反面及 DRC 见 [整板布局与走线优化](PCB_LAYOUT_BALANCE_20261209.md)。

2026-12-09 · 工程板：[MX_IMU.kicad_pcb](MX_IMU.kicad_pcb) · KiCad 10.0.8。

## 布局与走线

- 将 **J1（STM32 USART1）** 从右侧移到正面左侧缺口 `(37.55, 85.02) mm`、`−90°`，向左插拔，位于 J2 SWD 和原 `I2C1` 之间。U3 和 R39/R40/R41 随 J1 成组移动；FB2/C4 就近整理，FB2→C4 现在有约 1.81 mm 的正面直连，不再只靠电源平面连接。同时更新接口、针序和板名丝印。
- **J2（SWD）** 是左上方原位的侧插 5 针 JST GH `SM05B-GHS-TB(LF)(SN)`。按板端编号：1 SWCLK、2 SWDIO、3 NRST、4 GND、5 板上 3.3 V（调试器参考）。J2 没有移动；仅绕开 J1 的固定脚调整了局部 NRST 铜线。J4、J5、J6 和 `I2C1` 等其余接口、板框、安装孔、IMU 及舵机功率布局也不变。
- J1 仍为 3.3 V UART：1 GND、2 板端 RX、3 板端 TX、4 NC（不供电），两个固定焊脚接地。J6 仍为独立的 Pi UART。J1 与 I²C 使用同款插头，须区分线束，不可混插；外部不要驱动未上电的板。

| 铜线路径 | 右侧原版 | 左侧本版 |
|---|---:|---:|
| J1 ↔ STM32 TX | 36.84 mm / 0 次换层 | **19.02 mm / 2 次换层** |
| J1 ↔ STM32 RX | 50.23 mm / 2 次换层 | **24.40 mm / 2 次换层** |
| U3.3 → 地孔 | 1.01 mm | **0.74 mm** |

走线长度为板面投影之和，不含器件内部与过孔垂直段。J1→U3 两根线留在正面，分别约 4.65/4.66 mm；U3 地孔实接 In1.Cu 和背面地铜。换层都在逻辑侧。为避开新接口，Pi UART TX、Pi I²C SCL/SDA 各增加一次背面跨线（两次换层），走线分别增加约 1.90、0.57、1.18 mm。Pi SPI 走线及相邻层实际填铜的中心线覆盖筛查与原版一致；这不是 SI 仿真或实测。

## 验证与剩余事项

- 原生 ERC **0**（7 页）；重填与保存后读回 DRC 一致，**0 错误 / 0 未连接 / 0 原理图一致性异常**，仅原有 **33 项库封装差异警告**。未改原理图、规则、豁免、叠层或四层铜区边界；保留旧版可回退。PCBRouteAgent 的本地 A* 参与候选搜索，KiCad 10 原生写板、填铜与验收；未上传，未使用官方整板评分。
- J1 焊盘到板边最近约 0.85 mm，插口相对缺口直边内缩约 1.10 mm。J1 与相邻 `I2C1` 的封装装配外框沿板边方向只差约 0.05 mm（料图本体名义间隙约 1.25 mm）；需用实际线束检查两只插头同时插接、按扣和拔出空间。
- **未放行上电或制造。** 串口与 Pi I²C 的边沿、上升时间、掉电和 ESD 尚须实测；上一版的 [C33 叠装净空、舵机载流及其他待测项](PCB_UART_LAYOUT_20261209.md#封装与机械待关项) 仍适用。

[新版正面](output/layout-left-20261209/left-front.png) · [新版背面](output/layout-left-20261209/left-back.png) · [重填 DRC](output/layout-left-20261209/drc-refilled.json) · [保存后 DRC](output/layout-left-20261209/drc-saved.json) · [原生审计](output/layout-left-20261209/left-native-audit.json) · [长度对比](output/layout-left-20261209/left-metrics.json) · [接地](output/layout-left-20261209/left-filled-returns.json) · [机械与参考铜](output/layout-left-20261209/left-reference-check.json)
