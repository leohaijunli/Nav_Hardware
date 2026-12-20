# IMU RPi HAT：PCBRouteAgent 离线评估

> 本文保留 2026-12-08 的基线和 C33 记录。2026-12-09 已用 PCBRouteAgent 的离线寻路模块生成并比较候选，再用 KiCad 10 原生写板和验证；本板仍没有 PCBWorld 官方整板 `score`。见 [本版 PCB 复核](PCB_UART_LAYOUT_20261209.md)。

2026-12-08 · 对象：[`MX_IMU.kicad_pcb`](MX_IMU.kicad_pcb)。审查基线 SHA-256 `02acdd09ea8b6c390f8e600b724cfc4a8ac2fa2ee12ee57f349a614866da0589`；按审查结果局部修改 C33.1 的 `SERVO_V` 分支，修改后 SHA-256 `49d720c0b7fadbafbe1001341399582e2251e58dd3fab2629b6db2627fe8254d`。未改原理图、器件摆位或规则，未调用模型 API，未上传板图。

**当时的结论：不可上电或投板。** 旧版 USB 和 Pi SPI 未布通，仍有接地开路和热辐条不足；舵机功率输入的窄段及两处单过孔换层是独立的载流风险，不会由普通 DRC 或布通率判定。

## 本机工具

PCBRouteAgent `0.1.0`（`main`，`bbc3741`）位于 WSL `Ubuntu-24.04` 的 `/home/dev/.local/opt/PCBRouteAgent`，PCBWorld 固定在上游指定的 `b3d62f5`。Windows PowerShell 下的本地入口：

```powershell
wsl -d Ubuntu-24.04 -- /home/dev/.local/bin/pcbrouteagent status
```

离线评估不需要 API 密钥、训练数据或基准模型。PCBWorld 引擎 1.4 已编译，上游示例板通过了官方评分的运行验证；对本板副本执行 `score` 时，内置 KiCad 9.0.8 明确拒绝了 KiCad 10 格式（`20260206`），故本报告没有本板的官方 `score` 结果。不要靠修改格式版本号绕过此限制。

## 检查指标

| 检查 | 结果 | 边界 |
|---|---:|---|
| KiCad 10.0.8 原理图 ERC | 0 | 不代替 PCB 连通性 |
| KiCad 10.0.8 PCB 规则 | 188 | 7 项 GND 热辐条错误、181 项警告（139 项丝印、42 项库封装差异）；未报短路、铜间距、孔间距或 courtyard 相交 |
| KiCad 10.0.8 未连接 | 25 | USB 12、Pi SPI 7、GND 6；均为错误，单列于 188 项之外 |
| KiCad 10.0.8 原理图一致性 | 2 | FB2、FB4 的板内封装缺库名前缀；原理图要求 `Inductor_SMD:L_0805_2012Metric`，未报网络不一致 |
| PCBWorld 45° 走线角度筛查 | 67 / 463 → **65 / 462** | 对 KiCad 10 原生读取的走线几何运行 PCBWorld `eval/metrics.py` 的角度算法；是几何提示，不属于原生 DRC，也不是官方整板分数 |
| 布线几何（修改后） | 801 段、1,557.500 mm、205 个过孔 | 铜线长度不包括焊盘、铺铜及过孔垂直段；过孔均为通孔 |

使用完整工程副本（含本地库）重填并读回，DRC 发现与原工程保存状态一致。仅复制 PCB/项目文件的对照实验多出 10 项缺库警告，不是铜区退化。当前项目无逐项 DRC 豁免；7 种原有检查停用，其中包括缺少 courtyard 和孔落入 courtyard。现行规则全局最小铜间距 0.12 mm、Default 间距 0.15 mm、最小线宽 0.20 mm、孔间距 0.25 mm，未改动。

原生统计板框 65.00 × 56.50 mm；文件叠层 1.60 mm、四层各 35 µm、三层介质各 0.48 mm，尚未绑定板厂压合叠层。导出的内层铜图可定位反焊盘和开槽，不是阻抗或高频回流仿真。

原生网表复核：`RPI_3V3 → FB2 → +3.3V` 供 STM32 和逻辑；`RPI_5V → FB4 → +5V` 供 CAN 收发器和辅助输出支路。`USB_VBUS` 只连 J1、C26、R24、Q1 栅极，与两路 Pi 电源及舵机正电源不相连。FB2/FB4 的封装归档差异与磁珠额定电流、DCR 和 Pi 电源能力是不同问题；后者仍需实际料号和负载预算。

角度筛查接受顶点夹角 135° 或 180°（±0.5°）；基线 67 项中有 37 个近 90° 转角，不应一律当作锐角或电气故障。`RPI_5V` 在 J4.4 `(39.94, 63.838)` 的 0° 实为两段同网走线重叠约 2.508 mm，本次未改。

## 已修改：C33.1 处的 `SERVO_V` 锐角

- **定位：**B.Cu `(82.50, 91.80)` 的原走线中心线夹角 17.59°，落在 C33.1 同网焊盘内；它是几何提示，并非原生 DRC 违规。
- **修改方法：**从 C33.1 内 `(82.95, 91.65)` 以 2.25 mm 宽直线引到 `(82.95, 93.85)`，在这里做 T 形分支，往左以 1.50 mm 宽接原 F3 支路。F4 方向沿同一直线到 `(82.95, 94.30)`，再以 1.50 mm 宽、45° 斜接到 F4.1 内 `(81.20, 96.05)`；拐点内角为 135°。未动 F5、器件位置或过孔。
- **复验：**KiCad 10 重填后写回；最终原生 DRC 与基线逐项一致：188 项规则发现（7 个错误、181 个警告）、25 项未连接和 2 项原理图一致性警告。`SERVO_V` 未出现未连接，角度复测不再标记原 17.59° 锐角。局部走线合计 12.451 → 11.675 mm；本修改不验证或提高舵机电流额定值。

修改后证据：[原生 DRC](output/pcbrouteagent-review-20261208/c33-angle/kicad10-drc.json) · [ERC](output/pcbrouteagent-review-20261208/c33-angle/kicad10-erc.json) · [角度复测](output/pcbrouteagent-review-20261208/c33-angle/pcbworld-angle-heuristic.json) · [背面铜图](output/pcbrouteagent-review-20261208/c33-angle/kicad10-back-copper.png)

## 关键发现与关闭顺序

| 优先级 | 位置与实测证据 | 建议及验证 |
|---|---|---|
| 阻断 | **GND / U12.2、J3.4、C24.2 和 F/B 铜区**：6 项未连接，包括 3 项铜区之间或铜区自身断开。另有 C24.2、R32.2、J1.S1、C10.2、C28.2、U10.3、J5.1 各仅 1 条有效热辐条，低于规则要求的 2 条。 | 先处理 U12 保护控制器地、接口/去耦接地和孤岛。四层铜图显示 In1.Cu 有覆盖板主体的地铜，F/B 地铜则被走线分隔；按功能补接至实际参考层的地孔，重填后用原生 DRC 与逐层铜图确认，不按数量盲目增孔。 |
| 阻断 | **舵机功率 J8.1→F2.1**：`SERVO_IN` 70.50 mm、最窄 0.70 mm，沿右侧绕行，串联两次单孔换层（成品孔径尚未确认，设计钻孔分别 Ø0.30/0.40 mm）。以 35 µm 铜、20 °C 估算，这段走线约 30.8 mΩ，9 A 时约 0.28 V / 2.5 W，尚未计入端子、过孔、回流及温升。 | 以 J8、保险、TVS、MOSFET、支路与回流作为一块功率区重排，缩短共用主干、减少换层并核对断面；必要时用经验证的并联过孔。9 A 只是峰值验证条件，非连续额定。需确认连接器、孔壁、保护分断及压降/温升。 |
| 高 | **舵机输出钳位 D6**：D6.1 到 `SERVO_V` 宽干线的支路由两段 0.40 mm 走线组成，合计约 12.35 mm。这是瞬态钳位支路，不是三路舵机的直流主干。 | 功率区重排时同时缩短钳位供回环路；高电流回流就近回 J8.2。用受控负载验证插拔、反转/回馈时的母线和钳位波形。 |
| 阻断 | **USB-C J1→U3→U11→U1**：8 项 D±、2 项 CC、2 项 `USB_DATA_nOE` 未连接。U3 距 J1 数据焊盘约 2.4 mm，位置有利；`U3.3` 最近同网地过孔中心仍约 5.42 mm，未见局部直接短桩。 | 在 J1 近端合并 A/B 两组 D± 焊盘并缩短残桩，成对布好数据线、单独接 CC/OE，并在 U3.3 附近安排低电感泄放接地；按 [TPD2E2U06 布局指南](https://www.ti.com/lit/ds/symlink/tpd2e2u06.pdf) 和实际板厂叠层复核参考面、阻抗及枚举。VBUS 只作插入检测，不供板或舵机电源。 |
| 阻断 | **Pi SPI U8→U4**：`RPI_SPI_NSS/SCK/MOSI/MISO` 四条网络在这段无铜线，原生 DRC 共 7 项（四条主链、R20/R21/R22 三条偏置）。 | 把四路与 U4 北侧三路 PWM 一起规划出口、主干及换层回流，避免逐线挤占通道。F.Cu 邻近 In1.Cu GND；B.Cu 邻近 In2.Cu 3.3 V，不能把 In2 当成 GND。用实际铜区和上板边沿/时序核对，尤其是 U8 OE 和首拍。 |
| 高 | **电源去耦**：U12 的实际 VS 脚为 pin 5，距 C30.1 约 15.23 mm；U13.14 距 C32.1 约 14.94 mm（均是焊盘投影距离，不是回路长度）。 | 按 [LM74502-Q1](https://www.ti.com/lit/ds/symlink/lm74502-q1.pdf) 和 [TXU0104](https://www.ti.com/lit/ds/symlink/txu0104.pdf) 把供电脚、旁路电容和有效回流做成小环路，避免依赖长线或仅因为同接 3.3 V 而视为就近去耦。 |
| 中 | **CAN U7 / J3 / J7 / D3**：CANH/CANL 均已连通，但换层不对称（CANH 1 孔、CANL 3 孔，含两接口、TVS 和端接支路）。R12/R13 均为 60 Ω，当前原理图标为 DNP。 | 保持收发器近接口；按实际主干拓扑决定是否在 HAT 端装 120 Ω 分裂端接，并核对 D3 泄放及两线参考关系。全网长度含多个分支，不可直接相减当作点对点偏斜。 |
| 中 | **装配/丝印**：正反面图确认 J2 朝左、U7 到 J3 封装中心约 6.98 mm、C33 在背面。J11 courtyard 到右侧板框中心线约 0.085 mm，J9 到槽边中心线约 0.185 mm，J8 与 J9/J10 的 courtyard 纵向间隔约 0.35 mm。正面仍有失效的 `5V->3.3V` 标注。 | 保留 J2/CAN 已确认结构；重标 Pi 磁珠电源和 J8/J9–J11 极性/供电/信号。几何值不是插头间隙：用实际插头和线束检查板边、槽和锁扣，用实物核对背面 C33 与 Pi 5 散热器、FFC、焊脚及 16 mm 叠装。 |

三路 `SERVO_TIM3_CH1–3`、SWD、CAN 数据网及板上 `+3.3V` 均未出现在当前飞线清单；这不代表 CAN 共模/端接、Pi 供电压降、保护门限、USB ESD、舵机回流或整机机械间隙已验收。

## 修改前的审查证据

- [KiCad 原生 DRC 与原理图一致性 JSON](output/pcbrouteagent-review-20261208/kicad10-drc.json) · [ERC](output/pcbrouteagent-review-20261208/kicad10-erc.json) · [原生网表](output/pcbrouteagent-review-20261208/kicad10-netlist.xml) · [完整工程副本重填读回](output/pcbrouteagent-review-20261208/kicad10-refill-full-copy-readback.json)
- [走线角度和按网络统计 JSON](output/pcbrouteagent-review-20261208/pcbworld-angle-heuristic.json) · [原始文件 SHA-256](output/pcbrouteagent-review-20261208/source-sha256.json)
- [KiCad 10 几何导出脚本](output/pcbrouteagent-review-20261208/pcbrouteagent-review-input.py) · [PCBWorld 角度适配脚本](output/pcbrouteagent-review-20261208/pcbrouteagent-geometry-review.py)
- [正面](output/pcbrouteagent-review-20261208/kicad10-front.png) · [背面](output/pcbrouteagent-review-20261208/kicad10-back.png) · [F.Cu](output/pcbrouteagent-review-20261208/copper-layers/F_Cu.png) · [In1.Cu](output/pcbrouteagent-review-20261208/copper-layers/In1_Cu.png) · [In2.Cu](output/pcbrouteagent-review-20261208/copper-layers/In2_Cu.png) · [B.Cu](output/pcbrouteagent-review-20261208/copper-layers/B_Cu.png)
