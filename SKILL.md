---
name: art-pcb-designer
description: Design fabrication-ready artistic PCBs from a theme (anime/game character, brand, text, painting, pattern) with black solder mask + ENIG gold + silkscreen, optionally adding battery-free NFC tap LEDs, ESD protection, mounting holes for keychains, multi-color surface finishes and full-color UV printing, plus painting-grade color enhancement. Use when the user asks to turn a theme or image into a collectible PCB card, badge, pendant, keychain, or art print, or asks about immersion-gold PCB art, rose-gold/silver/color PCB art, PCB painting reproduction, or Starry Night PCB.
description_zh: 把主题（动漫/游戏角色、品牌、文字、油画、图案）设计成可打样的艺术 PCB：黑阻焊＋沉金＋丝印显影，浮动调色板＋抖动算法还原油画层次，默认无电池，可选挂载 NFC 触碰读写、感应取电触碰发光、背光灯画、ESD 防静电、钥匙链挂孔（NPTH）、玫瑰金/沉银/OSP 等多色表面处理与彩色 UV 打印。用于角色纪念板、徽章、挂件、钥匙扣、沉金艺术卡、名画复刻的需求。
description_en: Turn a theme into a fabrication-ready art PCB using black mask, ENIG gold and silkscreen, with painting-grade palette mapping and dithering, optional battery-free NFC tap LEDs, NPTH mounting holes for keychains, multi-color finishes (rose gold, silver, OSP) and full-color UV printing, backlit art, and ESD protection.
version: "1.4.0"
---

# 艺术 PCB 设计

给一个主题，产出可直接送厂的艺术电路板：可编辑工程、分层素材、Gerber、功能电路 BOM、工艺下单说明。

## 先说八条硬约束

- **沉金显色不是彩色打印**。金色来自"铜＋同面阻焊开窗＋ENIG"，白色来自丝印，黑色来自阻焊。沉金只有金色，层次靠浮动调色板和抖动算法叠出来，最多约5～6阶明暗。要真彩色走付费 UV 彩印，那是另一条工艺路线。见 `references/artistic-color.md` 与 `references/color-finishes.md`。
- **玫瑰金不是一种沉金**。标准 ENIG 只有一个淡金色，"玫瑰金"要么靠沉金/铜底上覆彩色丝印（观感接近），要么靠非标电镀金合金（真金属色，需单独问厂），要么用 OSP 铜色近似（会氧化）。用户说"玫瑰金"先问要观感还是真金属，别当沉金参数改。见 `references/color-finishes.md`。
- **挂孔是结构件不是装饰**。钥匙链挂孔走 NPTH 非金属化孔，孔壁无铜；孔周必须避铜 0.3mm 以上，带天线的卡还要保证孔不切断天线回路。打孔位置随板框一起定，画完板再随便打孔会切走天线。见 `references/mounting-holes.md`。
- **功能决定路线**。纯装饰板走"图层导入"（嘉立创 EDA 专业版），不需要原理图和网络；带电路板走"完整工程"（KiCad 优先），必须补原理图、BOM、贴片文件。两条路的校验方式不同。
- **工艺分支先定再画**。免费沉金券要求金面积≤20%，超面积改 OSP 露铜；要全彩走付费 UV 彩印，硬约束更多。选错分支整块板重做。见 `references/artistic-color.md` 三分支表。
- **动漫角色是同人非商用**。角色版权归权利人，工程按 CC BY-NC-SA 4.0 处理，禁止商用。开工前默认按此执行，除非用户明确声明拥有版权。
- **关键结论必须交叉验证**。单一路径得出的结论不写进交付：几何用 `check_layers.py`＋`cross_check.py` 且叠 Gerber 路径，电感用多算法互验，工艺可行性向板厂确认。同源不算交叉（同一份 PNG 用两个脚本算不是两条路径），不一致先查差异来源再放行。见 `references/cross-validation.md`。
- **文字先 OCR 核对，重要字用真字体重排**。AI 生成或图片转层的字常缺笔、粘连、错字，进图层后难补救。定稿图含文字先跑 OCR 逐字比对，标题／品牌／人名用 TrueType 矢量重排成丝印或铜层，装饰字可抖动但要注明不保证可读。见 `references/layer-craft.md` 文字处理节。

## 工作流（三阶段协作，阶段间设确认关卡）

按用户指定流程推进：先定目标，再一起选图案，最后跑设计。每阶段结束等用户确认，未确认不进下一阶段。目标未定不选图案，图案未定不跑设计。

### 阶段一：定目标

对齐"要做什么"，产出目标确认单。

1. **锁定需求**：主题、用途场景、受众、形态尺寸、圆角与否（默认圆角，直角需明确）、功能、配色、是否挂孔（孔径/位置/穿绳）、版权状态。缺项先问，一次问完。见 `references/design-workflow.md` 第 1 节。
2. **定艺术路线**：三分支 A（OSP 露铜）／B（沉金 2～3 色，默认）／C（付费 UV 彩印）先定死；选 B 时确认金面积≤20%。金属色要金黄／玫瑰金／银／铜色先定，玫瑰金按"观感还是真金属"问清。见 `references/artistic-color.md`、`references/color-finishes.md`。
2b. **定结构**：要挂钥匙链就定 NPTH 挂孔孔径（默认 3.2mm）、孔位（默认顶边居中，避开圆角与天线）、孔边净空；孔位和板框一起定，别等画完再打。见 `references/mounting-holes.md`。
3. **目标确认＋交叉**：把以上决定汇总成目标确认单，用户点头才进入阶段二。玫瑰金工艺可行性、非标电镀、彩印＋功能板共存这类结论要向板厂确认，用户复述与确认单一致才算过关，不靠自己推断。见 `references/cross-validation.md` 决策层。

### 阶段二：选图案

一起选，不单方面定稿。这一步的核心是给用户可比较的候选，由用户拍板。

4. **出候选方案**：每个主题给 2～3 个候选图案，附缩略预览与对比说明。候选来源为用户供图、AI 生成线稿、矢量描摹、名画取图。
5. **方案对比**：逐个写清视觉走向、图层可行性（能否拆成铜／窗／丝印）、工艺风险、适配哪条艺术路线。不写"都不错"这类空话。
6. **用户拍板**：选定一个或要求调整。图案未确认前不做矢量化、不做调色板量化、不进图层分离。
6b. **局部精修＋文字核对**：全局阈值定大关系后，圈出眼睛／五官／发丝／文字等局部单独精修，用像素差分确认只动目标区域、四层同步检查、旧包另存新版本。含文字先 OCR 逐字比对，重要字用真字体重排。见 `references/layer-craft.md` 局部精修与文字处理节。
7. **图案定稿＋交叉**：确认正反主视觉各一张，给出六图层方案预览，再进阶段三。定稿前交叉"预览好看"与"分层可行"——抖动图先看 `cross_check.py` 的过细金丝和碎片率预判，别让好看但分不出层的图进阶段三。见 `references/cross-validation.md`。

### 阶段三：跑设计

8. **图层分离**：把定稿图案拆成铜、阻焊开窗、丝印，正反各三份，共六份图层。明暗分明的徽记／图标／线稿优先用 `PCB_lightgraph` 便携版一键分层（见 `references/lightgraph-tool.md`）；艺术画走浮动调色板量化＋按区域选抖动算法。本机有 Windows 完整版时可走 MCP 导出四层并读沉金比例，作便携版之外的第二路径（沙箱跑不了，见 `references/lightgraph-mcp.md`）。见 `references/layer-craft.md` 与 `references/artistic-color.md`。
9. **挂孔开孔**：定了挂孔就用 `scripts/make_mounting_hole.py` 在六图层上挖 NPTH 孔、孔周避铜、出钻孔规格 JSON 并自检孔壁无铜、孔不压天线。带天线务必核对脚本的"孔净空区原有铜"提示。见 `references/mounting-holes.md`。
10. **挂载功能**：按选定功能套成熟电路模板。默认无电池，先确认感应取电的功率边界再布线；观赏灯画需电池，与无电池方案二选一。见 `references/functional-modules.md`。
11. **DFM 校验＋双路交叉**：铜间距、丝印到开窗距离、铜岛、天线区避让、金面积占比、DRC。几何结论必须两路：`check_layers.py`（逐像素布尔）＋`cross_check.py`（连通域/形态学）都跑且一致；两者同为 PNG，须再叠 Gerber 路径（EDA 回读或板厂预览）才算完整交叉。见 `references/fab-notes.md`、`references/cross-validation.md`。
12. **送 EDA 出文件**：按 `references/eda-cli.md` 在嘉立创 EDA 专业版里导入图层、放挂孔、跑 DRC、导出 Gerber/BOM/坐标；写 JS 前按 `references/eda-api-quickref.md` 核对本机签名、枚举、单位与异步屏障；`ok:true` 不代表业务成功，必须回读返回值与磁盘产物。
13. **产出交付**：工程文件＋ Gerber ZIP＋BOM＋下单说明＋README。见 `references/design-workflow.md` 第 6 节。
14. **输出验证**：五层验证，前四层离线、第五层实物。用 `scripts/verify.sh` 跑规则、Gerber 完整性和电感计算。每层关键结论按 `references/cross-validation.md` 叠加独立路径，交付里标注证据等级 E1～E4 和当前停在哪层；单一路径的层要注明"未交叉"。见 `references/verification.md`。

## 关键决策表

| 用户想要 | 走哪条路 | 核心工具 |
|---|---|---|
| 纯装饰角色卡/挂件 | 图层导入，零电气 | 嘉立创 EDA 专业版 `.epro2`，Layer→铜/窗/丝印 |
| 徽记/图标/线稿一键分层 | 便携版三选一灰度分层 | `tools/PCB_lightgraph_便携版.html`＋`scripts/export_plg_layers.py`，透明底先填黑 |
| 完整版 MCP 第二路径／读沉金比例 | 本机 Windows 完整版走 MCP | `references/lightgraph-mcp.md`，`layers_export`＋`app_state`；沙箱跑不了，只写方法 |
| 主体细节被全局阈值吞掉 | 全局后再局部精修 | `references/layer-craft.md` 局部精修节：选区＋像素差分＋四层同步＋旧包另存 |
| 图案含文字／商标／人名 | 先 OCR 核对，重要字真字体重排 | `references/layer-craft.md` 文字处理节，装饰字注明不保证可读 |
| 沉金＋彩色插画 | 路线 B 沉金 2～3 色，金面积≤20% | 嘉立创 EDA，浮动调色板＋抖动 |
| 油画/名画复刻 | 路线 B 沉金仿真，或路线 C 全彩 | OpenCV 量化＋按区域选抖动，或 UV 彩印 |
| 大面积露铜线稿 | 路线 A OSP 露铜，免费 | 铜／丝印矢量多边形 |
| 银色／铜色／多色板 | 金属色换表面处理：沉银／OSP／沉锡 | `references/color-finishes.md` 五色对照，喷锡不做艺术色 |
| 玫瑰金 | 观感=沉金底＋彩印覆玫瑰金；真金属=电镀金合金非标问厂；平替=OSP 铜色 | `references/color-finishes.md`，先问观感还是真金属 |
| 照片级全彩插画 | 路线 C 付费 UV 彩印，2/4 层白阻焊沉金 | `.FCTS/.FCBS` 是嘉立创私有格式，只能 EasyEDA Pro 导出，必须过 EDA |
| 钥匙链／挂绳挂孔 | NPTH 非金属化孔，孔周避铜 ≥0.3mm，避开天线与圆角 | `scripts/make_mounting_hole.py`，出钻孔规格 JSON |
| NFC 触碰读写 | 完整工程，被动 NFC | KiCad，NT3H2111＋板载线圈 |
| 无电池触碰发光 | 完整工程，同一块 NFC 板 | KiCad，NT3H2111＋线圈＋VOUT 驱动 LED，手机读写与发光共存 |
| 门禁 IC 卡（本人有权门禁） | 完整工程，Mifare 兼容 | KiCad，FM11RF08／MF1S50＋13.56MHz 矩形天线；无 VOUT 不发光，不破解加密扇区 |
| 观赏背光灯画 | 需电池，与无电池方案二选一 | IP5306＋12 颗 5730 LED＋2mm 亚克力 |
| 防静电 | 有芯片才需要，加 TVS | TVS 二极管并到暴露焊盘 |
| 批量多主题/参数化 | 程序生成 | KiCad `pcbnew` Python API |
| 送 EDA 出 Gerber／DRC | 嘉立创 EDA 专业版 CLI，桌面端才有 | `lceda-pro invoke`＋`pcb_ManufactureData`，见 `references/eda-cli.md` |

上面两行 NFC 通常是同一块板：NT3H2111 既能被手机读写 NDEF，又用 VOUT 点亮 LED。不要做成两块板。

**默认采用无电池方案**。被动 NFC 卡只靠线圈感应取电就能通信，不加电池。要额外点亮 LED，选带能量收集输出的芯片（NT3H2111），其 VOUT 约2V／最大5mA，够驱动一颗微亮 LED，这就是"手机碰一下亮一下"。普通 CUID／NTAG213 兼容卡的取电只够芯片自身通信，没有输出驱动 LED。感应取电做不到"随时摸随时亮"的触摸待机——手机离开后电流归零，触摸电路失去供电。详见 `references/functional-modules.md`。

## 输出规范（所有交付文档遵守）

- 结论先行，判断在前，理由和例子在后。
- 单段单义，段首即结论，因果必须真实成立。
- 禁用元话语（"综上所述""接下来我们""值得注意的是"）、假强调（"极其""非常非常重要"）、二元翻案句式（"不是……而是……"用滥）、教学姿态（"大家可以"）。
- 具体优先：给数值、型号、文件路径，不给"合适的方法""适当调整"。
- 中文全角标点；数字前后不加空格；英文与型号保留原样。

## 参考索引

- `references/design-workflow.md`：六步流程展开、需求清单、交付清单。
- `references/layer-craft.md`：沉金显色原理、图层拆分、图案矢量化与抖动。
- `references/artistic-color.md`：三分支工艺路线、浮动调色板映射、丝印深浅双调、抖动算法选择、背光灯画。
- `references/color-finishes.md`：沉金之外颜色——五种表面处理色卡、玫瑰金真相与三条实现路、付费 UV 彩印约束、GitHub 案例、选色速查。
- `references/mounting-holes.md`：NPTH 钥匙链挂孔 DFM 参数、孔周避铜、NFC 天线避让、脚本用法、Gerber/下单要点、GitHub 案例。
- `references/eda-cli.md`：嘉立创 EDA 专业版 CLI 命令、图层到 Gerber 流程、会话超时坑、ok:true 陷阱、社区工具；本机 4.1.128 已实测可用。
- `references/eda-api-quickref.md`：API 四条铁律、文档状态门禁、异步写入屏障、图片转矢量图元、文件落盘与失败处置；与本机 `doc api` 冲突时以本机为准。
- `references/cross-validation.md`：交叉验证制度——同源不算交叉原则、几何/电气/决策三层矩阵、差异处置、证据等级 E1～E4、与五层验证的关系。
- `references/lightgraph-tool.md`：PCB_lightgraph 便携版一键分层、透明底填黑、T1/T2 阈值调参、层映射与验证衔接。
- `references/lightgraph-mcp.md`：完整版本机 MCP 接入、工具表（ui_act/layers_export/app_state/preview_screenshot）、作交叉验证第二路径、Windows 桌面限制（沙箱无法实测）。
- `references/functional-modules.md`：NFC 感应取电与 LED 电路模板与 BOM；触摸感应与 ESD 为可选章节。
- `references/fab-notes.md`：工艺参数、金面积约束、DFM 规则、校验清单。
- `references/verification.md`：五层验证方案、工具清单、模拟器能做什么不能做什么。
- `references/cases.md`：GitHub 参考项目索引与避坑点。
- `scripts/scaffold.sh`：初始化一个标准工程目录。
- `scripts/verify.sh`：离线验证脚本，跑 DRC、查 Gerber 完整性、算线圈电感（适用于 KiCad 原生工程）。
- `scripts/check_layers.py`：图层 PNG 模式几何自检，查金=铜∩窗、无铜开窗、丝印压窗、金面积占比（适用于图层导入路线）。
- `scripts/prep_black.py`：透明底 PNG 填纯黑，防止便携版把透明区当高亮算成大面积金。
- `scripts/export_plg_layers.py`：Playwright 驱动便携版导出铜/窗/丝印三层 PNG，参数依次为图片、输出目录、t1、t2。
- `scripts/make_mounting_hole.py`：六图层挖 NPTH 挂孔、孔周避铜、出钻孔规格 JSON 与带孔预览，并自检孔壁无铜／孔不压天线。
- `scripts/cross_check.py`：几何第二路径交叉复核，用连通域/形态学独立重算金面积、查过细金丝与碎片率，与 `check_layers.py` 互为方法交叉。
- `tools/PCB_lightgraph_便携版.html`：单文件离线分层工具，MIT，双击可用。
