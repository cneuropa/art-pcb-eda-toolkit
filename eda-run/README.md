# EDA 实跑脚本（E3 证据复现）

本机：嘉立创 EDA 专业版 4.1.128。三个文件：

| 文件 | 作用 |
|---|---|
| `gen_e3_all.py` | 从 `wow-shaman-gift/02-图层/*.png` 生成 `e3_all.js`（内嵌 base64 + 坐标常量） |
| `e3_all.js` | 建 `ShamanCard` 板、画板框、导入五图层矢量图元 |
| `e3_drc.js` | 跑严格 DRC 并读回详细结果 |

## 复现顺序

```bash
PY="/c/Users/Brian/AppData/Local/Programs/Python/Python310/python.exe"
"$PY" gen_e3_all.py
SID=$("/c/Program Files/lceda-pro/lceda-pro" session list | tail -1 | "$PY" -c 'import sys,json; print(json.loads(sys.stdin.read())["value"][0]["sessionId"])')
"/c/Program Files/lceda-pro/lceda-pro" invoke --session "$SID" --code-file e3_all.js --timeout 600000
"/c/Program Files/lceda-pro/lceda-pro" invoke --session "$SID" --code-file e3_drc.js --timeout 600000
```

## 两个关键坐标坑（已修，勿回退）

1. `PCB_PrimitiveImage.create(x, y, ...)` 的 y 是**图元底边锚点**，图元向上延伸 H。传板框上边 y，不是左上角。
2. 板框坐标要外扩 20mil、图元内缩 20mil。两者同坐标会让 DRC 判"图元包围盒贴板框中心线"，产生 2 项间距违规。

`gen_e3_all.py` 每次只删除自己命名的 `ShamanCard` 板，不动工程里其他文档。
