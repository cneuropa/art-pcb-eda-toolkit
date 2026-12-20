# 嘉立创 EDA CLI 接入

本章给出把设计送进嘉立创 EDA 专业版、自动跑 DRC 并导出 Gerber 的可执行接口。结论：CLI 能操作真实编辑器完成建工程、导入图层、DRC、导出制造文件，但只在桌面客户端可用，在线版不支持，且 `ok:true` 只代表脚本执行完，不代表业务成功，必须读返回值和磁盘产物再判断。

**CLI 是接口，不是 AI。** 官方明确说命令行工具不含 AI 模型，AI 来自用户自己接的 Agent（Claude Code、Codex、Gemini CLI、Cursor 等），"任何能跑 shell 命令、读写文件、危险操作前先问的 Agent 都够用"。嘉立创开放的是插座，不是电器。2026 年 12 月官方没有发布名为 Agent 的成品，市面上能用的 Agent 全是社区或第三方做的，见文末生态节。本节方法经 2026-12-20 官方博客与扩展广场原文核实。

## 能力边界，先读再接

- CLI 内置在专业版桌面客户端，国内版命令 `lceda-pro`，国际版 `easyeda-pro`。浏览器／在线版没有会话与桥接，不支持 CLI。同一个程序既起图形界面又提供 CLI，无需单独安装，也没有桥接服务要常驻。
- 需要专业版 4.1.70 或以上（教程门槛；官方文档以本机 `--help` 与 `doc` 输出为准）。以安装的客户端输出为权威，线上文档可能滞后。
- **工作模式要选半离线或离线，不能选在线**。半离线是默认：编辑器本地跑，器件库仍需联网；`--target offline` 切全本地；在线模式固定不支持 CLI 所需的会话与桥接。之所以限制模式，是让客户端成为"执行＋呈现终端"，离线更安全。
- Agent 要能执行命令行、读写工程文件。官方要求危险操作前先问用户，不要在存重要数据的机器上开"跳过所有权限"。
- CLI 可通过 `eda.pcb_MathPolygon.convertImageToComplexPolygon` 把 PNG 描摹成矢量复杂多边形，再按层建图元；铜层与阻焊层只接受矢量轮廓。菜单"放置→图片"是可视化兜底。参数范围见 `eda-api-quickref.md`。
- CLI 可调用 EDA 内置自动布线器（`startAutoRouting`），不必再导出 DSN 给 Freerouting 布完再导回，见"自动布线"节。
- CLI 不支持 SPICE 仿真、不支持电磁／热仿真、不能导出 3D 光追图。这三项要手动或在外部工具做。
- 浏览器版无法用；3D 光追预览要在客户端手动打开。

## 六条核心命令

命令都带 JSON 返回，检查 `ok` 字段和 `value`。路径一律用正斜杠，反斜杠在 shell 和 JSON 里会被吞。

| 命令 | 作用 |
|---|---|
| `lceda-pro doctor` | 探端点，看 `connected`、`versionMatch`、`bridgeVersion` |
| `lceda-pro open --path <工程.eprj3> --headless true` | 打开工程，返回 `sessionId` |
| `lceda-pro invoke --session <id> --code '<JS>'` | 在会话里执行 JavaScript，调扩展 API |
| `lceda-pro invoke --session <id> --code-file f.js` | 大脚本走文件，绕开 Windows 约32KB 命令行上限 |
| `lceda-pro session list` / `session close --session <id> --destroy` | 列出／关闭会话；脚本里必带 `--destroy` 防窗口堆积 |
| `lceda-pro --mcp stdio` | 作为本机 MCP server，Agent 当工具调，不必拼 shell 字符串 |
| `lceda-pro --mcp http --port 3030 --token <t> --host 127.0.0.1` | HTTP 模式 MCP；超出 localhost 一律设 token |

两种 MCP 模式操作的是同一个编辑器，和 shell 调用等价，只是入口不同。本机已装专业版桌面客户端 4.1.128，`doctor`、`open`、`invoke` 与 `doc api` 均已实测可用；旧版写的"本环境无法实测"已作废。本机同时安装 `easyeda-gateway` 语义工具，优先走语义工具，CLI 用于图元级兜底。

不确定命令名时用 `lceda-pro --search <关键词>`，查 API 用 `doc api --class-name <类名>`，查设计格式用 `doc format`。校验工程源文件用 `format validate --file P1.esch2`。

## 从图层到 Gerber 的标准流程

本技能产出六张 PNG 图层后，接下面流程。注意 `.eprj3` 是文件夹式工程、编辑器与磁盘双向同步，不要让脚本直接读写 `.eprj3` 内部文件，会和编辑器竞态损坏工程。

1. 先探测：`lceda-pro doctor`，`connected:false` 就先打开客户端或跑 `open`。
2. 打开工程：`lceda-pro open --path "C:/.../MyBoard.eprj3" --headless true`，记下返回的 `sessionId`。
3. 导入图层：优先调 `pcb_MathPolygon.convertImageToComplexPolygon` 把每张 PNG 描摹成矢量多边形，再按物理层建填充；参数与分块读取见 `eda-api-quickref.md`。菜单"放置→图片"作为可视化兜底。六张图分到 F.Cu/F.Mask/F.SilkS 与 B 面三层，按工具约定设置反相与镜像（见 `lightgraph-tool.md` 层映射）。
4. 保存：`invoke --code "await eda.pcb_Document.save(); return true;"`。写 Source 数据后用 `waitForPersistReady`，跑 DRC 前用 `pcb_Document.save()` 加画布重建。
5. DRC：`const passed=await eda.pcb_Drc.check(true,false,false); const detail=passed?null:await eda.pcb_Drc.checkDetailed();`。strict 传 true，脚本里界面参数传 false。装饰板要按 `fab-notes.md` 处理悬空走线、阻焊桥例外，但要跑一遍不关规则的严格 DRC 兜底。
6. 导出制造文件，保存到项目目录内：

```javascript
const dir = 'C:/Users/me/Documents/EasyEDA-Pro/projects/MyBoard/outputs/';
const gerber = await eda.pcb_ManufactureData.getGerberFile('MyBoard-Gerber');
const bom    = await eda.pcb_ManufactureData.getBomFile('MyBoard-BOM','xlsx');
const pnp    = await eda.pcb_ManufactureData.getPickAndPlaceFile('MyBoard-PnP','csv');
const results = [
  await eda.sys_FileSystem.saveFileToFileSystem(dir, gerber),
  await eda.sys_FileSystem.saveFileToFileSystem(dir, bom),
  await eda.sys_FileSystem.saveFileToFileSystem(dir, pnp)
];
return { results, files: await eda.sys_FileSystem.listFilesOfFileSystem(dir) };
```

7. `saveFileToFileSystem(uri,file,fileName?)` 以 `/` 结尾当目录；同名文件不覆盖、返回 false，重导出前先用 `deleteFileInFileSystem` 删旧文件或换个新目录，逐个检查返回的布尔值。只能写项目目录内。
8. 关闭：`session close --session <id> --destroy`。

Gerber 还能定制层和对象，传参给 `getGerberFile` 的第五、六项：层数组（`EPCB_LayerId.TOP/BOTTOM/BOARD_OUTLINE` 加 `isMirror`）和对象数组（`Pad/Via/Track/BoardOutline`）；第二项控制英制公制，第三项控制整数小数位。

## 自动布线：调 EDA 内置引擎

CLI 能直接调嘉立创 EDA 自带的布线器，不必再走"导出 Specctra DSN→外部 Freerouting→导回"的老路（旧版 CLI 没开放这个 API，才需要绕）。入口是扩展 API，不是 CLI 命令本身：

```javascript
// 1. 启动布线作业，optimization:2 是"超快速"目标
const job = await eda.pcb_Document.startAutoRouting({
  optimization: 2,
  engineConfig: { /* 各层走线方向、网络类线宽、差分对规则 */ }
});
// 2. 轮询作业状态，只有 completed 才提交几何
const st = await eda.pcb_Document.getAutoJobStatus(job.jobId);
// 3. 未 completed 前不要读走线结果，也不要重复启动
```

要点：`startAutoRouting()` 返回 `jobId`，`getAutoJobStatus()` 轮询到 `completed` 才算完成，未完成的作业不提交几何。参考案例布线耗时 144 秒，超过默认 60 秒，所以要么放宽 `--timeout`，要么分批。`engineConfig` 里可指定各层走线方向、网络类线宽、差分对规则。

自动布线只解决"连上"，不解决"连对"。DRC 清零不等于电气意图正确，网表仍需人工读，且每次生成的网表可能不同。这条边界和 `cross-validation.md` 的证据等级一致。

## Agent 生态：官方做接口，社区做 Agent

这块最容易传错，按查证结果定死：**嘉立创官方没有发布自己的 Agent 成品**，只开放了 CLI＋扩展 API＋MCP 三件套，并办了"AI 驱动硬件开发工具生态热身赛"（分 Agent 与工具生态两赛道，奖池超百万，截止 2027-02-12，获奖者可获 offer）征集社区工具。官方直播给的时间预期是"到 2027 年年中 AI 自动画 PCB 达到可用阶段"。

对本技能的意义：不用自研 Agent，CLI 可被任意 Agent 驱动。真正不可替代的是艺术设计规则——分层决策、金面积钳制、天线避让、交叉验证，这些通用 Agent 和模型都没有，正是艺术 PCB 这一层的护城河。工具越普及，这些约束越值钱。

生态里几个真实项目（均非嘉立创官方产品，能力供参考，本沙箱均未实测）：

- `zhoushoujianwork/easyeda-agent`：MIT，1594 星，一段需求到过 DRC 的板，支持 CLI／Agent Skill／MCP；配套 EdaDesk 桌面工作台（1.1 正式版，2026-12-13）。
- `yinc/ai-pcb-agent`：扩展广场"AI 画板助手"，填模型 API Key 直连 DeepSeek／Kimi／混元等 14 家平台，操作先预览后确认，模型不直接改图。
- `Run API Gateway`：扩展广场桥接插件（Apache-2.0，V2 用 mcp/http），把 EDA 工程桥给 WorkBuddy／Trae／Codex／Claude Code，自带 SKILL，装好扩展让 Agent 自己装服务即可。
- `MCviseron/dsh-eda-mcp`：官方透传 3 工具（help／discover／call）＋8 个增值工具，含网表 ERC 烟雾测试、原理图几何审计、PCB 设计规则审计、交付清单串跑。
- `lceda-connect`：npm 包，9 个仓库合并，含 cdp／official／eda／routing／epro2／eprj3／dfm／mcp 等命令组，支持 WSL 拉起 Windows 侧实例。

这些是"功能板从需求到 Gerber"的通用 Agent，和本技能聚焦的"艺术板分层与工艺验证"是互补关系，不是替代。要用它们出制造文件时，仍按本章流程回读返回值与磁盘产物。

## 会话与超时的坑

- 一个编辑器窗口等于一个 session。`open` 创建 session，后面命令都挂这个 id。
- `invoke --timeout` 单位 ms，默认60000，上限86400000。超时后代码不会被中断，迟到结果会被丢弃——遇到 `REQUEST_TIMEOUT` 先查会话状态和磁盘文件，别急着重试。
- 批量器件分20～25个一批 invoke，避免超时。
- `ok:true` 只说明脚本跑完。DRC 是否通过读 `value.passed`／`violationCount`；导出是否成功读 `results` 布尔和 `listFilesOfFileSystem`；格式校验读 `value.summary`／`value.problems`。
- Source 写入 `ok:true` 只代表写进 Source 数据，网表／DRC／区域查询约1秒后异步刷新。读到旧快照先等正确的 barrier：`waitForAllDocsConsistent`（DRC/网表/渲染前）、`waitForPersistReady`（读 `.esch2/.epcb2`、关工程前）、`waitForReady`（建工程后）、`waitForDocumentReady`（打开文档后）。这些 barrier 不能混用。

## 与已有验证链路的关系

EDA CLI 替代的是 `verification.md` 第1层和第4层里"用 kicad-cli 做 DRC、导出 Gerber"这一步，改为在嘉立创原生工程里做，产物是嘉立创可下单的 Gerber。它不替代第2层几何自检（`check_layers.py` 仍要先跑，图层几何对了再进 EDA）和第5层实物测试。

官方列的人工审查清单不能省：`A clean DRC is not proof the board is correct`。DRC 只查规则，不查电气意图、机械装配、热余量。网表要人读（AI 原理图可能连错、每轮网表可能不同）；器件要有立创编号且在库（"商城有货"和"能 SMT 贴片"是两回事）；SPICE／EM／热仿真要外部工具做；上传后看平台回读的层数与尺寸对不对。生成器再强，这层判断留给工程师。

用 CLI 导出 Gerber 后仍要做独立回读：板厂平台上传预览读回层数与尺寸，或 `gerbv` 叠加核查。pcb-tricolor-forge 的做法是把 Gerber 几何直出与 EDA 原生导出分开，下单前仍从 EDA 导一次，并在 `checks.json` 里分五级证据：本地几何／脚本结构／实机 EDA 回读／Gerber 独立解析／板厂 DFM。没有第3～5级证据不要说"能下单"。

## 社区工具，减少自己写 JS

- `v0id-byte/lceda-pcb-automation`：MIT，把焊盘／走线／过孔／铺铜导出成 shapely 几何，做 A* 布线、修复浮空地、DRC、网表比对、独立 Gerber 检查。它本身是 Agent Skill，每个工具也是普通脚本。带 37 个真实踩坑记录和一块 4 层电机板实例。局限：板框只支持一个矩形加矩形禁布区，异形板框要自己替换 `pcbgeo.OUTLINE`。
- `luoleiyong/jlc-pcb-design-skill`：把嘉立创工艺规范＋G0～G7 阶段门＋CLI/Source API 操作打成 Agent 技能，覆盖线宽线距、过孔、焊环、阻焊桥、字符、拼板、天线净空。
- `Miyue.PcbCliTool`：离线命令行工具，无需浏览器或 EDA 客户端即可读写嘉立创文件夹工程，导出原理图 PDF、网表、BOM、Gerber、钻孔、贴片坐标，还能跑天线电磁仿真。有跨平台安装包。
- `easyeda/easyeda-cli-mcp-feature-demo`：官方 AI 调用 CLI 的示例工程，四层徽章从零到 Gerber 全流程。

本机已实测 CLI 可用，交付不再停在 PNG 中间态；判断依据以 `doctor`、`doc api` 返回与磁盘产物为准，不沿用旧文档的环境描述。每次导入、导出后把 DRC 报告和 Gerber 回读结果写回校验清单。
