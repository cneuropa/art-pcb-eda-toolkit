# 输出文件验证方案

## 验证分五层，前四层离线，第五层实物

| 层 | 验证对象 | 主工具 | 独立交叉路径 | 实物 | 通过标准 |
|---|---|---|---|---|---|
| 1 规则 | 电气规则、间距 | `kicad-cli pcb drc` | 嘉立创 EDA DRC（跨工具） | 否 | 0 错误 0 警告 |
| 2 几何 | Gerber 图层、对齐 | `gerbv`、Tracespace | PNG 双路（`check_layers.py`＋`cross_check.py`）＋Gerber 矢量 | 否 | 图层齐全、无压焊、无短路 |
| 3 电气仿真 | NFC 电感与谐振 | `coil_calc.py` Wheeler | 同脚本 Maxwell/Neumann＋NXP Hub | 否 | L 在 2.5～2.7µH，f0 在 13.2～14.8MHz |
| 4 外观 | 正反图案、金白边界 | `kicad-cli pcb render`、Blender | 板厂 Gerber 上传预览 | 否 | 背面正读、孔槽贯通 |
| 5 实物 | 读距、LED、失谐 | 手机＋NanoVNA | 第二台手机／第二张卡 | 是 | 手机能读、触碰 LED 亮 |

第四层之前的结果都来自设计文件和数学计算，只能证明"文件正确"，不能证明"实物能用"。第五层是唯一能证明能用的环节。

## 交叉验证制度

五层回答"验什么"，交叉验证回答"凭什么信"。每个关键结论要两条独立路径一致才放行，同源不算交叉：

- **几何**：PNG 栅格（`check_layers.py`）与 PNG 连通域（`cross_check.py`）是方法交叉，仍同数据源；必须再叠 Gerber 矢量路径（EDA 回读或板厂上传预览）才是完整交叉。
- **电气**：`coil_calc.py` 四算法互验是现成范本，再叠 NXP Hub 跨工具确认。
- **工艺**：自己算的可行不等于能做，玫瑰金、彩印＋功能板、非标电镀要向板厂确认。
- **实物**：换第二台手机或第二张卡复测，排除单设备误判。

两条路径不一致时：停止放行→判断差异来自数据源/方法/单位坐标→制造态证据优先于设计态、实测优先于计算→修正后两路都重跑→差异与结果写进校验清单。完整原则与矩阵见 `references/cross-validation.md`。

交付里每个关键结论标证据等级：E1 单一脚本（仅"已计算"）、E2 双路一致（设计态通过）、E3 EDA 导出＋Gerber 回读一致（制造文件自洽）、E4 板厂 DFM/实物实测（可下单/可用）。声明"验证通过"必须写明等级和停在哪层，单一路径的层注明"未交叉"。

## 第1层：规则验证

带电路板的工程用 `kicad-cli` 跑 DRC，导出报告并要求零违规：

```bash
kicad-cli pcb drc --severity-all --exit-code-violations \
  --format report -o drc.rpt board.kicad_pcb
```

`--exit-code-violations` 让有违规时返回5，便于脚本判断。带原理图的工程加 `--schematic-parity` 检查 PCB 与原理图一致性。ERC 在原理图编辑器里单独跑，或通过工程检查一并执行。

装饰板的 DRC 要处理例外：走线悬空、阻焊桥这两类规则在无网络时天生违规，按 `fab-notes.md` 的办法显式关闭并写明理由，但间距、钻孔、板边距离、线宽、环宽、文字高度不能关。做法是先跑带例外的 DRC，再跑不关规则的严格 DRC 兜底。

## 第2层：几何验证

用 `gerbv` 加载全部 Gerber 与钻孔文件，图层叠加核查：

```bash
gerbv *.gbr drill.exc
gerbv --create-project board.gvp F.Cu.gbr B.Cu.gbr F.Mask.gbr B.Mask.gbr F.SilkS.gbr B.SilkS.gbr Edge.Cuts.gbr drill.exc
```

逐项看：

- 阻焊开窗是否只落在要露铜的位置，且都压在铜上。
- 丝印没有压焊盘、没有压开窗。
- 铜岛之间不断裂、不意外相连，细发丝完整。
- 钻孔与焊盘同心，板框闭合。
- 背面文字和图案叠加后阅读方向正确。

在线快速预览用 Tracespace 或 Gerblook，上传 Gerber ZIP 即可看分层和合成图，适合发给非专业同事确认。Tracespace 单次上传限 20MB，无 3D 预览。Gerblook 基于 WebGL，支持图层对比。两者都不能替代离线精查。

图层导入路线没有 Gerber 原生工程时，先在 PNG 中间态跑双路几何交叉：

```bash
python3 scripts/check_layers.py <工程目录>      # 逐像素布尔：金=铜∩窗、压窗、占比
python3 scripts/cross_check.py <工程目录>       # 连通域/形态学独立重算同指标＋制造性提示
```

两者都读 PNG，属方法交叉：金面积用逐像素与连通域两套实现算，数值必须相等；`cross_check.py` 另给过细金丝占比、碎片率、灰边像素，这些是抖动图实物风险的提示（抖动图天然碎片化，默认降为警告不是硬失败）。**两路都过仍不算完整交叉**，导出 Gerber 后必须再回到本节的 `gerbv` 回读或板厂上传预览，用好数据源独立的一路复核。

`coil_calc.py`、`gerber_raster.py` 这类脚本（见 `cases.md` 的 mini3090 与 RoyalFlux）能对导出的 Gerber 做几何级 DRC 和栅格回读，适合参数化工程做自动校验。mini3090 进一步把 DRC 分成 6mil 与 4mil 两份报告加一份同网间距报告，下单时按厂家实际工艺能力选对应那份。

程序生成的图案封装有一个必须实测的假设：同层相邻矩形边角相接会不会触发 clearance 错误。ditherboard 的做法是先导出 footprint、放进空板、跑 `kicad-cli pcb drc --severity-error --exit-code-violations`，确认无误才定稿；若报错，退路是改用 4 连通区域的轮廓多边形。这个决定要在实现第一步由测试结果定，不能靠猜。原则是"预览和导出用同一份数据，所见即所导出"，导出后仍要回读验证，不因为预览好看就跳过。

## 第3层：电气仿真

NFC 天线是唯一需要真正计算的部分，三种工具按精度递增使用。

**1. `coil_calc.py`（离线，最快）**：RoyalFlux 提供，四种独立算法交叉算电感——Mohan 电流片公式、Wheeler 平面螺旋公式、Maxwell 同心环求和、Neumann 实铜走线积分。四种结果互相验证，偏差应在±5%以内，超出说明几何或脚本参数有问题。

注意这个脚本把线圈几何（线宽0.30mm、间距0.30mm、圈数6.022、外半径18.8mm）写死在常量 `W/S/N/R_OUT` 里，是⌀39mm 板专用。换板形必须改这几个常量再跑，不能直接套用。输入 `.kicad_pcb` 时还能走 Neumann 积分核对真实布线。

**2. NXP NFC Antenna Design Hub（在线，官方）**：GUI 输入线圈几何与基材参数，算电感、谐振和匹配。支持 NTAG I²C Plus 标签调谐，正好对应 NT3H2111。配套应用笔记 AN12810、AN11535 讲用 NanoVNA 测天线，UM11232 是工具手册。

**3. 嘉立创扩展 NFC 工具箱（EDA 内，中文）**：`klxf/eext-nfc-tools`，含矩形／圆形线圈计算器、LC 谐振计算器，能自动在画布上绘图。谐振计算器支持三种反算：给定电容与电感算频率、给定电容与频率算电感、给定电感与频率算外部电容。适合在嘉立创 EDA 里边画边验。

**判定**：电感落在2.5～2.7µH，按约50pF 内部电容算出的 f0 落在13.2～14.8MHz（典型值约13.9MHz，略高于13.56MHz 给手靠近留余量）。若 f0 偏低，只能减圈数，调谐电容只能降频，帮不上忙。

## 第4层：外观验证

`kicad-cli pcb render` 用板子自身的颜色渲染正反面 3D 图，检查背面文字是否镜像可读、孔槽是否贯通、金色区域是否落在预期位置：

```bash
kicad-cli pcb render --side top -o front.png board.kicad_pcb
kicad-cli pcb render --side bottom -o back.png board.kicad_pcb
```

要真实的 ENIG 金属反光、亮面阻焊和焊点质感，用 `kicad-blender-render`（`No1089/kicad-blender-render`），它按 KiCad 的铜、阻焊、丝印层决定哪里出金、哪里出绿油，一条命令 headless 出图。这是效果图，不是制造文件，不能代替 Gerber 检查。

## 第5层：实物验证

模拟器覆盖不了三件事，必须打样后测：

- **失谐**：手或手机靠近会把谐振频率拉低，真实幅度取决于握持方式，无法离线精确仿真。
- **读距**：磁场耦合强度、天线 Q 值、手机型号共同决定，只能实测。
- **LED 亮度与反光**：丝印厚度、ENIG 反光、电池或 VOUT 实际压降都影响观感。

测法：NanoVNA 加环形探头贴近线圈扫频，看谐振点是否落在13.2～14.8MHz；再用手机 NFC 触碰，确认能读 NDEF、LED 随触碰点亮。NXP 应用笔记 AN12810、AN11535 给出 NanoVNA／MiniVNA 的具体测法。

注意 RoyalFlux 的实物板在下单阶段尚未实测，它的参数是"设计通过 DRC/ERC"级别，不等于量产验证。首件必须自己走完第五层。

## 工具清单

| 工具 | 用途 | 获取 |
|---|---|---|
| `kicad-cli` | DRC、ERC、3D 渲染、Gerber 导出 | KiCad 9／10 自带 |
| `gerbv` | Gerber 叠加查看、测量、项目文件 | `apt install gerbv`，GPL |
| Tracespace / Gerblook | 在线快速分层预览 | 网页上传 Gerber ZIP |
| `coil_calc.py` | 电感四算法交叉、谐振计算 | RoyalFlux 仓库，改常量复用 |
| NXP Antenna Design Hub | 官方天线合成与匹配 | NXP 官网在线工具 |
| `klxf/eext-nfc-tools` | 嘉立创内线圈计算与自动绘图 | JLC 扩展广场，Apache-2.0 |
| `kicad-blender-render` | ENIG 质感效果图 | GitHub，需 Blender |
| NanoVNA＋手机 | 实物谐振与读距验证 | 硬件，必买 |

## 一条边界

能离线证明的是"文件几何正确、电气参数算得对、外观符合预期"。不能离线证明的是"实物在读、LED 亮度合适、手握不失谐"。任何只跑了前四层就宣称"验证通过"的说法都不成立，交付文档里要写明当前停在第几层和证据等级（E1～E4）。每层关键结论若只有单一路径，如实写"未交叉"，不要用同源的两个脚本冒充两条独立路径。
