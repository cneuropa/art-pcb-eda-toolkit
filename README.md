# 艺术 PCB 分层与工艺验证工具链

> 参赛话题：#嘉立创EDA AI生态热身赛

把一张主题图（角色／徽记／线稿／油画）拆成可制造的艺术 PCB 六图层，并对分层结果做工程级交叉验证。聚焦"设计→可送厂文件"这条链路里最少人做、最容易翻车的一段：**艺术图案怎么落到铜／开窗／丝印三层，以及怎么证明落对了**。

## 参赛信息

| 项 | 内容 |
|---|---|
| 赛道 | 工具生态赛道（核心不依赖大模型，模型只作增强） |
| 解决的问题 | 彩色图转沉金艺术板时，图层拆分靠经验、金面积靠猜、工艺可行性靠运气；本工具链把这三件事变成可运行、可复现、可交叉验证的流程 |
| 交付形态 | GitHub 公开仓库＋中文文档＋3 个可运行测试案例＋演示视频 |
| 与嘉立创 EDA 的关系 | 产出六图层 PNG 后，按 `references/eda-cli.md` 导入嘉立创 EDA 专业版、跑 DRC、导出 Gerber；CLI 接入方法与人工审查清单已写入文档 |
| 目标验收表 | 见 `目标验收表.md` |

## 核心能力

1. **一键分层**：明暗分明的徽记／图标／线稿，用内置便携版 `PCB_lightgraph` 拆成铜／开窗／丝印；透明底先填黑，避免金面积虚高。
2. **艺术画抖动量化**：彩色插画走浮动调色板＋Floyd–Steinberg 误差扩散，把渐变压进黑／暗金／金／白四态。
3. **几何双路交叉验证**：`check_layers.py`（逐像素布尔）与 `cross_check.py`（连通域／形态学）独立重算金面积，一致才放行，杜绝"同源自我印证"。
4. **挂孔与天线避让**：`make_mounting_hole.py` 在六图层上挖 NPTH 挂孔、孔周避铜，并核对孔净空区是否切到天线。
5. **工艺约束钳制**：金面积≤20%、开窗⊆铜、丝印与开窗互斥、背面镜像、证据等级 E1～E4。

## 安装

```bash
# 1. 拉取仓库
git clone https://github.com/cneuropa/art-pcb-eda-toolkit.git
cd art-pcb-eda-toolkit

# 2. Python 依赖（Python 3.9+）
pip install numpy pillow scipy

# 3. 无依赖脚本可直接用，仅 cross_check.py 需要 scipy
python3 --version
```

便携版分层工具是单文件 HTML（`tools/PCB_lightgraph_便携版.html`），双击即可用，无需安装。若要脚本自动导出图层，另需 Playwright：

```bash
pip install playwright
playwright install chromium
```

国内网络下载 Chromium 被拒时改用镜像：

```bash
PLAYWRIGHT_DOWNLOAD_HOST=https://cdn.npmmirror.com/binaries/playwright python3 -m playwright install chromium
```

Windows 上部分 Python 3.13 环境导入 NumPy 会报 `DLL load failed while importing _multiarray_umath`。换用能正常导入 NumPy 的解释器即可，`tests/run_all.sh` 支持用环境变量指定；浏览器路径也可用环境变量显式指定，避免脚本依赖 Linux 固定路径：

```bash
PYTHON="<可用的 python 可执行文件>" \
PLAYWRIGHT_CHROMIUM_PATH="<chrome.exe 路径>" \
bash tests/run_all.sh
```

预期结果：`PASS=7 FAIL=0`。`PLAYWRIGHT_CHROMIUM_PATH` 不设时脚本回退到 Playwright 自带浏览器。

## 快速开始

```bash
# 案例一：徽记一键分层（透明底填黑 → 便携版导出三层）
python3 scripts/prep_black.py tests/case1_layer_split/input/徽记_原图.png /tmp/徽记_黑底.png
python3 scripts/export_plg_layers.py /tmp/徽记_黑底.png /tmp/layer_out 55 110

# 案例二：几何双路交叉验证
python3 scripts/check_layers.py tests/case2_geometry_xcheck/input
python3 scripts/cross_check.py tests/case2_geometry_xcheck/input

# 案例三：挂孔挖孔与天线避让自检
python3 scripts/make_mounting_hole.py tests/case3_mounting_hole/input /tmp/hole_out --x 25 --y 5 --dia 3.2
```

三个案例的完整说明、输入、命令与预期结果见 `tests/README.md`。一键跑全部案例：`bash tests/run_all.sh`。

## 当前证据等级与诚实边界

本工具链目前达到 **E3（EDA 导出＋Gerber 回读一致）**：

| 等级 | 状态 | 说明 |
|---|---|---|
| E1 单一路径 | 已过 | 单个脚本／预览已产出 |
| E2 双路交叉一致 | 已过 | 几何用两套独立实现互证，数值一致 |
| E3 EDA 导出＋Gerber 回读 | **当前** | 2026-12-20 本机嘉立创 EDA 4.1.128 实跑：六图层导入、严格 DRC 零违规、Gerber 导出回读。见 `../wow-shaman-gift/06-文档/EDA实跑报告.md` 与 `eda-run/` |
| E4 板厂 DFM／实物 | 未做 | 实物验证留给打样后 |

**必须说清**：本仓库已有真实 Gerber（`../wow-shaman-gift/04-Gerber/ShamanCard_Gerber.zip`），但板上无元件封装，天线/门禁电气功能属 E4/E5 未验证。`ok:true` 只代表脚本执行完，DRC 读 `value.passed`、导出读布尔返回值和磁盘产物。任何"验证通过"的声明都要写明等级和停在哪层。详见 `references/cross-validation.md` 与 `references/verification.md`。

## 目录结构

```
art-pcb-eda-toolkit/
├── SKILL.md                  技能入口：三阶段流程、决策表、硬约束
├── references/               13 份参考文档（分层、工艺、色彩、验证、EDA CLI 等）
├── scripts/                  7 个脚本（分层、自检、交叉、挂孔、导出）
├── tools/                    便携版 PCB_lightgraph 单文件 HTML
├── tests/                    3 个可运行测试案例＋素材＋一键脚本
├── examples/                 示例产出
├── 目标验收表.md             量化验收项
└── SUBMISSION.md             提交清单与演示视频脚本大纲
```

## 版权

工具脚本按 MIT 使用；示例图案为同人非商用，角色版权归权利人，按 CC BY-NC-SA 4.0 处理，禁止商用。详见 `LICENSE` 与 `references/cases.md`。
