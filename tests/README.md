# 测试案例

3 个案例覆盖工具链核心能力，全部可运行、可复现。每个案例给出输入、命令、预期结果。一键跑全部：`bash tests/run_all.sh`，预期 `PASS=7 FAIL=0`。

Windows 上可用 `PYTHON=<python 路径>` 指定能正常导入 NumPy 的解释器；`export_plg_layers.py` 通过 `PLAYWRIGHT_CHROMIUM_PATH` 指定 Chrome，未指定时回退到 Playwright 自带浏览器。守卫类测试会核对错误文案，脚本导入失败不再算作"守卫成功"。

依赖安装见仓库根 README。案例 1 的自动导出需 Playwright，但**分层工具本身是单文件 HTML，双击即可用**，没有 Playwright 也能手动完成案例 1。案例 2、3 只需 numpy＋pillow（案例 2 的交叉脚本另需 scipy）。

| 案例 | 能力 | 主要脚本 | 依赖 |
|---|---|---|---|
| 1 徽记一键分层 | 透明底填黑＋三选一分层 | `prep_black.py`、`export_plg_layers.py` | 手动用 HTML 则无额外依赖；自动导出需 Playwright |
| 2 几何双路交叉验证 | 逐像素布尔＋连通域形态学互证 | `check_layers.py`、`cross_check.py` | numpy、pillow、scipy |
| 3 挂孔与天线避让 | NPTH 挖孔＋净空自检 | `make_mounting_hole.py` | numpy、pillow |

## 案例 1：徽记一键分层

`case1_layer_split/README.md` —— 彩色透明底徽记转铜／窗／丝印三层，验证透明底填黑后金面积可控。

## 案例 2：几何双路交叉验证

`case2_geometry_xcheck/README.md` —— 六图层上跑两条独立实现，金面积逐像素一致，无铜开窗／压窗／金丝重叠均为 0。

## 案例 3：挂孔与天线避让

`case3_mounting_hole/README.md` —— 顶边居中挖 3.2mm NPTH 挂孔，孔壁无铜、孔不破边，并报告孔净空区原有铜量是否可能切到天线。

## 统一约定

- 所有路径用正斜杠，反斜杠在 shell 和 JSON 里会被吞。
- 图层为 500×1000 的 L 模式 PNG（10px/mm，50×100mm）。
- 案例 2 的自检脚本固定读 `<工程>/02-图层/`，所以输入放在 `case2_geometry_xcheck/input/02-图层/`。
- 案例 3 的挖孔脚本直接读传入的图层目录，所以输入直接放 `case3_mounting_hole/input/`。
- 测试只证明图层几何自洽，不代表 Gerber／实物可用；证据等级见根 README。
