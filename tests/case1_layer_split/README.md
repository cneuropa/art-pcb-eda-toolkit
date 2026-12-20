# 案例 1：徽记一键分层

## 解决什么问题

给定一张透明底的徽记／图标／线稿，拆成铜（F.Cu）、阻焊开窗（F.Mask）、丝印（F.SilkS）三层 PNG。透明区必须先填纯黑，否则便携版把透明区当高亮，金面积虚高到 70% 以上。

## 输入

- `input/徽记_原图.png`：暴雪萨满职业徽记（透明底 PNG）。
- `input/徽记_黑底.png`：已填黑的对照图（本案例产出物的参考）。

## 运行命令

方式一：手动用便携版（无依赖，推荐先看效果）

1. 双击打开 `tools/PCB_lightgraph_便携版.html`。
2. 载入 `input/徽记_原图.png`（若是透明底，先按方式二第一步填黑）。
3. 设 silkThreshold t1=55、maskThreshold t2=110。
4. 导出铜／开窗／丝印三层 PNG。

方式二：脚本全自动（需 Playwright）

```bash
# 第 1 步：透明底填黑
python3 scripts/prep_black.py tests/case1_layer_split/input/徽记_原图.png /tmp/徽记_黑底.png

# 第 2 步：便携版自动导出三层 PNG（参数依次：图片、输出目录、t1、t2）
python3 scripts/export_plg_layers.py /tmp/徽记_黑底.png /tmp/case1_out 55 110
```

## 预期结果

- 第 1 步输出 `/tmp/徽记_黑底.png`，尺寸与原图一致，透明区变纯黑。
- 第 2 步在 `/tmp/case1_out` 产出 `Top_Copper.png`、`Top_Mask.png`、`Top_Silk.png` 三层 PNG，并打印各层占比。参考实测：金约 10.68%、开窗约 11.29%、丝印约 78.02%（不同客户端版本略有浮动属正常）。
- 参数守卫：若把 t2≤t1（如 `110 55`）传入，脚本应报错退出，不产出图层。

## 判定标准

- 三层 PNG 齐全、尺寸一致。
- 金面积占比落在 10%～18% 区间，未出现 70% 以上的虚高。
- 透明底填黑这一步不可跳过，跳过即判定失败。
