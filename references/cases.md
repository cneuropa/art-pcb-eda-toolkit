# GitHub 参考案例

按用途索引。开工前按主题和路线挑 1～2 个细读，不要泛读。

## 沉金角色卡（纯装饰，图层导入路线）

- `observer0703/-kurisu-enig-pcb`：牧濑红莉栖主题，约 49.87×99.87mm，FR-4 双层 1.6mm，黑阻焊白丝印＋局部沉金。提供可编辑 `.epro`、分层 SVG/PNG、板框 DXF、复刻工艺说明。正面人物和标题走铜＋开窗出金色，小字走丝印。顶部挂绳槽与两圆孔。纯装饰无器件。学习图层拆分的首选范本。
- `daiz95526-lang/rei-00-pcb-art`：绫波丽主题，65×95mm，R2 圆角，电气网络与焊盘过孔钻孔均为 0。提供 Gerber 回读预览、验收报告、原生 DRC 记录。学习如何写验收与量化沉金面积占比。
- `wangyz666888/AI-PCB-Art`：四个 AI 拟人角色，60×100mm R4 竖卡，双面彩色丝印＋沉金描边，无电气功能。学习彩色丝印＋沉金组合。
- `adenzhou1350/enig-pcb-art`：桐人／亚丝娜、Mob、夏油三套黑金通行证，提供复刻 kit，`build.py` 从固定 Release 拉取模板并校验 SHA256，生成 `.epro2` 与 8 文件 Gerber ZIP。学习参数化复刻与版本管理。
- `Rengar-Yang/CyberFuPCB`：赛博福徽章，红阻焊＋沉金，含源工程与 Gerber。学习小红书风格的福字挂件。

## 名画复刻与色彩增强

- `sytnocui/star-pcb-drawing`：梵高星月夜 PCB，拾 6 色映射到蓝板＋银喷锡的物理层，OpenCV＋NumPy 量化、颜色分离、按公式合并成 5 个板层图，阻焊层导入取反。艺术调色板映射的首选范本。同项目有背光灯画复刻：IP5306＋12 颗 5730 黄光 LED＋2mm 亚克力，M3 铜柱 12mm。
- `warm-flame-core/dsh-jlc-art-pcb`：三分支工艺（OSP 露铜／沉金 2～3 色／付费彩印）＋八阶段门控，Python 做图像分色、轮廓追踪、形态学、贝塞尔平滑。提供 `jlc_validate_constraints`、`jlc_build_artwork`、`jlc_build_colorful` 工具。沉金券金面积≤20%、彩印硬约束的来源。MIT。
- `community.element14.com` 的 The Scream：5 色板，Photoshop 分色，400 DPI，Bitmap2Component 阈值 63，把 copper／mask／silk 三个 `.kicad_mod` 合成一个封装。学习分层合并的具体操作。
- `b-karl/KBIC65`：抖动 PCB art 实操，169 DPI（0.15mm）、Ditherlicious 抖动、bitmap2component 会混合像素不保真、生成多变体比对。学习抖动参数与踩坑。

## 带功能的艺术板

- `alislaboratory/RoyalFlux`：NFC 扑克筹码，⌀39mm，NT3H2111＋6 圈线圈＋VOUT LED，无电池，过 DRC/ERC，CERN-OHL-P-2.0。含天线计算脚本 `coil_calc.py`、完整 BOM、JLCPCB 贴片参数。做 NFC 的首选范本。
- `wjat2333/bluedafeiyu-pcb`：蓝色大肥鱼 NFC 卡，有／无 NFC 两版本，NT3H2111＋板载线圈＋0603 红 LED 预留，圆角带挂孔。学习同一主题出两版本。
- `alsunmengy/Claude-PCB-Art`：四层 FR-4，双面彩色丝印＋沉金，预留 NFC 线圈，CC BY-NC-SA 4.0。学习带 NFC 的四层板与版权说明写法。
- `HeyPCB` 系列（badge-blob、torch-cat、plant-buddy、moon-light 等）：KiCad 10，CR2032＋ATTINY412/CH32V003＋LED，部分带 CO2／土壤湿度传感器，CERN-OHL-S。学习触摸／传感＋发光的小体积玩法。
- `LifeOnAFarm/SAO-PCB-Art`：Inkscape SVG 转 KiCad，1206 LED＋51Ω 电阻的 SAO 徽章。学习 SVG 转板与灯位布局。
- `14790897/NFC-Card-LightMeUp`：85.6×54mm 卡，天蓝阻焊＋彩色丝印插画，右上角金属包边挂孔，NFC＋4 LED，立创 EDA `.epro2`，Gerber 里 `.GTO/.GBO` 常规丝印与 `.FCTS/.FCBS` 彩印文件分开。学习彩印＋NFC 共存与彩印文件组织；金属包边孔对天线的影响要自行评估。
- `Rainier-PS/DogFace-PCB-Art`：异形狗头钥匙扣，5.3mm 挂孔，KiCad 自定义 DXF 板框，2 LED＋3 按键＋振动马达。学习异形板框＋挂孔一体设计。
- `rkfael/PCB-Xmas-Badge` 系列（Moon-Patrol、Back-To-The-Future 等）：EasyEDA 画、嘉立创打样的钥匙扣徽章，大圆角＋挂孔多主题复用板框。学习挂件的量产化板框复用。

## 工具链

- `badgeek/svg2shenzhen`：Star 800+，Inkscape SVG 转 KiCad PCB／封装。描摹路线的主力工具。
- `jaseg/gerbolyze`：直接把 SVG 叠层渲染成 Gerber 与 Excellon 钻孔。
- `PCB_lightgraph` 便携版（单 HTML，MIT，本技能收在 `tools/`）：图片三选一灰度分层，一键出铜/窗/丝印三层 PNG，双击离线可用，无 MCP；用 `scripts/export_plg_layers.py` 驱动。招牌经验：透明底必须先填黑（否则背景按白底合成、金面积虚高，实测从71%降到5.8%）；灰度三选一互斥（luma<t1 丝印、t1≤luma<t2 开窗、luma≥t2 铜），t2 必须大于 t1；金面积随 t2 单调下降，按20%上限反推阈值。适合徽记、图标、线稿；渐变照片仍走 ditherboard。落地案例见本项目 `wow-shaman-gift`。
- `mgyenik/ditherboard`：图片转 PCB art，Rust/wasm 抖动，输出 KiCad footprint。五种物理色调＋十余种误差扩散与有序抖动矩阵。招牌经验：默认 luminance 匹配、serpentine 与 error clamp 默认开、背景 cell 固定不参与抖动、所见即所导出。做照片风格图案用。
- `edrethardo/mini3090`：Python 调 KiCad `pcbnew` API 生成 `.kicad_pcb`，`kicad-cli` 导 Gerber 与预览。招牌经验：占位图 `occupancy.py`（0.05mm/cell）让冲突不产生、先器件后装饰两阶段、`strict_drc.py` 不关规则兜底、6mil/4mil 双 DRC 报告。做参数化／批量主题用。
- `No1089/kicad-blender-render`：KiCad 板转 Blender Cycles 渲染，生成焊点、ENIG 金、亮面阻焊。出效果图用。
- `30350n/pcb2blender`：KiCad 转 Blender 3D 模型工作流。
- `TecAlfred/pcb-tricolor-forge`：金／白／黑三色 PCB art，AI 重绘＋本地量化两步，Gerber 几何直出与 EDA 原生导出分开，下单前从 EDA 再导一次并在 `checks.json` 记五级证据（本地几何／脚本结构／实机 EDA 回读／Gerber 独立解析／板厂 DFM）。学习三色配色与 Gerber 回读纪律。
- `mayday-wh/PCB-Art-Workstation`：PCB 艺术色卡系统，用 S 丝印／M 阻焊／L 喷锡／B 底层／T 顶层组合出多种颜色，带录入与聚集功能；强调背光改色、喷锡层不能直接丝印。学习把"层组合→观感色"系统化。
- 嘉立创 EDA 专业版 CLI（官方内置，命令 `lceda-pro`／`easyeda-pro`）：`doctor`／`open`／`invoke`／`session`／`--mcp`，能跑 DRC、导出 Gerber/BOM/坐标，只在本机桌面客户端可用、浏览器版不支持、无图片导入 API。详见 `references/eda-cli.md`。
- `v0id-byte/lceda-pcb-automation`：MIT，把焊盘／走线／过孔／铺铜导出成 shapely 几何，做 A* 布线、DRC、网表比对、独立 Gerber 检查，本身是 Agent Skill，带 37 条踩坑记录。局限：板框只支持一个矩形加矩形禁布区。

## 避坑点

- 低分辨率导入压缩铜岛间距，导致 DRC 报警。用 100px/mm 以上精度导入并微调局部几何。
- 背面图层忘镜像，实物文字反读。导出前看 3D 双面。
- 丝印压开窗被厂家裁掉。丝印与开窗之间留约 0.15mm 净距。
- 金色装饰环在 NFC 板上做成闭合铜环，形成短路匝吞掉手机信号。留约 1.1mm 缺口。
- 装饰铜皮先放、器件后放，结果器件没位置。先摆器件和天线，再放装饰。
- 以为沉金能出彩色。沉金只有金色，层次靠调色板＋抖动，真彩色靠 UV 彩印。
- 沉金图案露铜面积超 20%，免费沉金券失效被收费。压面积或改 OSP。
- 抖动图存成 JPEG，高频噪声被有损压缩抹平。中间文件用 PNG。
- 在小细节、边缘多的区域做抖动，成品成了脏点。抖动只用于大面积渐变。
- 未定艺术路线就开画，选错分支整块板重做。P0 先定 A／B／C。
- 同人角色商用卖板，触碰版权红线。默认非商用并按 CC BY-NC-SA 处理。
- 误以为 DRC 全过就能投产。Economic 贴片要工艺孔、extended 料号有上料费、贴片预览芯片 pin1 装反整批报废。下单前逐项核对装配预览。
- 预览好看就跳过导出回读。抖动图案的同层相邻矩形可能触发 clearance 错误，必须导出 footprint 跑一次严格 DRC 才能定稿。
- 取色匹配模式选错。一般 PCB 色调用 luminance 就够，colour 匹配只在跨色相调色板（金＋绿＋白）才有意义，滥用反而失真。
- 大卡照搬小徽章的天线调谐结论。⌀39mm 圆板频率偏低只能减圈数，50×100mm 大卡电感偏大、需并接电容降频，方向相反。按板形重算。
- 以为"玫瑰金"是一种沉金参数。ENIG 只有一个淡金色，玫瑰金靠彩印覆色／电镀金合金／OSP 铜色近似，三条路成本与真实性不同，先问清要哪种。
- 画完板再随便打挂孔，孔压在天线走线上切断回路，NFC 直接失效。孔位随板框先定，孔周避铜 ≥0.3mm，带天线留到 0.5mm 并用 `make_mounting_hole.py` 查净空区原有铜。
- 挂孔贴在圆角弧顶或板边太近，受力从孔裂到板边。孔放直线段、离圆角一个孔径以上，孔边到板边 ≥0.5mm。
- 挂孔误设 PTH 或钻孔文件未标 NPTH，孔壁镀铜短路或碰到天线。下单备注写清 NPTH 非金属化。
- 金属钥匙环挂在 NFC 卡孔上导致失谐、读距变短。用非金属绳，或把孔布在远离天线侧并实测读距。
- 以为 EDA CLI 返回 `ok:true` 就是导出成功。它只代表脚本执行完，DRC 读 `value.passed`、导出读布尔返回值和磁盘文件列表，缺一不可。
- 拿同源当交叉验证。同一份 PNG 用两个自写脚本算金面积、数值接近就宣布"交叉通过"——这只能证明两脚本读同一张图读出同样结果。真正第二路径要换数据源（PNG↔Gerber）或换方法（逐像素布尔↔连通域形态学、Wheeler↔Maxwell）。见 `cross-validation.md`。
- 两路数值不一致时挑顺眼的放行。要按停、定源、判真、双路重验、留痕五步走，制造态优先设计态、实测优先计算。Gerber 与 PNG 冲突默认信 Gerber，除非证明 Gerber 是旧的。
- 把 E2（设计态双路一致）说成"验证通过"。E2 只证明设计态自洽；可下单要 E3（EDA 导出＋Gerber 回读），可用要 E4（板厂 DFM／实物）。交付里标明证据等级和停在哪层。
- 把抖动图的制造性提示当硬错误。抖动图天然碎片化、细金丝多，`cross_check.py` 的过细金丝率默认降为警告，按成品尺寸打样复看即可，不要据此判图层不合格。
- 用一组全局阈值定最终稿。眼睛、五官、发丝、文字被一刀切吞掉或糊成一团。先全局后局部精修，像素差分＋四层同步＋旧包另存，见 `layer-craft.md`。
- 直接拿 AI 生成或图片转层的文字进图层。缺笔、粘连、错字难补救。先 OCR 逐字核对，重要字用真字体重排，装饰字注明不保证可读。
- 离线自研生成 `.FCTS/.FCBS` 当彩印文件。这是嘉立创私有格式，板厂不认，彩印层会丢。彩印文件只能由 EasyEDA Pro 导出，路线 C 必须过 EDA。
- 拿便携版＋完整版两路一致说成"完整交叉验证"。两版同属 PCB_lightgraph 算法家族，只是方法交叉的弱形式，仍须叠 EDA 导出＋Gerber 回读才到 E3；且完整版是 Windows 桌面软件，沙箱只能写方法不能实跑。
