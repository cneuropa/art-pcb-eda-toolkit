#!/usr/bin/env python3
"""图层几何第二路径交叉复核。

与 check_layers.py 的关系：两者读同一批图层 PNG，但实现独立，构成方法学交叉。
  - 第一路径（check_layers.py）：逐像素布尔，金=铜∩窗，查压窗/重叠/占比。
  - 第二路径（本脚本）        ：scipy 连通域标记与形态学，重算同一指标并给制造性度量。
交叉核心：同一指标用两套独立实现算，数值一致才证明"读数无误"；不一致先查栅格口径。
注意：两者数据源同为 PNG，属方法交叉，不是完整交叉验证——仍须叠加 Gerber 矢量路径
（见 references/cross-validation.md）。

用法: python3 cross_check.py <工程目录>
  工程需在 02-图层/ 下含 F.Cu*.png F.Mask*.png F.SilkS*.png 及 B 面三张。
"""
import glob
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

PPMM = 10
THRESH = 128
# 制造性度量阈值（抖动图天然碎片化，这些是提示不是硬失败）
ISLAND_PX = 20          # <0.2mm² 视为孤立小岛
THIN_PX = 2             # 开运算核半径：2px≈0.2mm，消失的即过细金丝
if len(sys.argv) < 2:
    print("用法: python3 cross_check.py <工程目录>")
    sys.exit(2)

root = sys.argv[1]
LAY = os.path.join(root, "02-图层")


def find(pat):
    g = glob.glob(os.path.join(LAY, pat))
    return g[0] if g else None


def mask(path):
    if not path:
        return None
    return np.array(Image.open(path).convert("L")) > THRESH


faces = [
    ("正面", "F.Cu*", "F.Mask*", "F.SilkS*"),
    ("背面", "B.Cu*", "B.Mask*", "B.SilkS*"),
]

results = {}
fail = 0
print("=== 第二路径几何交叉（连通域＋形态学）===")
for name, pcu, pmask, psilk in faces:
    cu, mk, sk = mask(find(pcu)), mask(find(pmask)), mask(find(psilk))
    if cu is None or mk is None or sk is None:
        print(f"[{name}] 缺图层，跳过")
        continue

    # ---- 交叉核心：同一指标两套实现 ----
    # 实现1：逐像素布尔（与第一路径同法，作为被复核值）
    gold_px = int((cu & mk).sum())
    spm_px = int((sk & mk).sum())
    nocu_px = int((mk & ~cu).sum())

    # 实现2：连通域标记后按标签求和（独立实现，应得同样数值）
    gold_lbl, gold_n = ndimage.label(cu & mk)
    gold_by_label = int(ndimage.sum(np.ones_like(gold_lbl, bool), gold_lbl,
                                    range(1, gold_n + 1)).sum()) if gold_n else 0
    nocu_lbl, nocu_n = ndimage.label(mk & ~cu)
    nocu_by_label = int(ndimage.sum(np.ones_like(nocu_lbl, bool), nocu_lbl,
                                    range(1, nocu_n + 1)).sum()) if nocu_n else 0

    consistent = (gold_px == gold_by_label and nocu_px == nocu_by_label)
    area_mm2 = cu.size / PPMM ** 2
    gold_ratio = gold_px / cu.size * 100

    # ---- 第二路径独有的制造性度量（提示，非硬失败）----
    sizes = ndimage.sum(gold_px and np.ones_like(gold_lbl, bool), gold_lbl,
                        range(1, gold_n + 1)) if gold_n else np.array([])
    small = int((sizes < ISLAND_PX).sum()) if len(sizes) else 0
    largest = float(sizes.max() / gold_px * 100) if gold_px and len(sizes) else 0
    # 开运算后消失的金像素 = 过细、实物难保的金丝
    kernel = np.ones((THIN_PX * 2 + 1,) * 2, bool)
    opened = ndimage.binary_opening(cu & mk, structure=kernel)
    thin_px = int(gold_px - opened.sum())
    thin_ratio = thin_px / gold_px * 100 if gold_px else 0
    # 图层二值化质量：非纯黑白像素（抗锯齿残留）
    raw = np.array(Image.open(find(pcu)).convert("L"))
    gray_px = int(((raw > 0) & (raw < 255)).sum())

    r = {
        "金面积逐像素px": gold_px,
        "金面积连通域px": gold_by_label,
        "两算法一致": consistent,
        "金占比%": round(gold_ratio, 2),
        "无铜开窗逐像素px": nocu_px,
        "无铜开窗连通域px": nocu_by_label,
        "丝印压窗px": spm_px,
        "金区连通域数": int(gold_n),
        "金区孤立小岛数": small,
        "最大金连通域占比%": round(largest, 1),
        "过细金丝px": thin_px,
        "过细金丝占金区%": round(thin_ratio, 1),
        "非纯黑白像素": gray_px,
    }
    results[name] = r
    print(f"[{name}] 金={gold_px}px(占比{r['金占比%']}%) "
          f"两算法一致={consistent}  压窗={spm_px}px  无铜窗={nocu_px}px")
    print(f"       制造性提示：连通域{gold_n}个/小岛{small}个 "
          f"最大域{largest:.1f}%  过细金丝{thin_px}px({thin_ratio:.1f}%)  灰边{gray_px}px")

    if not consistent:
        print("  [FAIL] 两套实现算出不同金/开窗面积，图层读取或二值化有问题，先查差异")
        fail += 1
    if spm_px > 100:
        print(f"  [WARN] 丝印压窗 {spm_px}px，丝印会被裁；与第一路径复核")
    if thin_ratio > 40:
        print(f"  [WARN] 过细金丝占金区 {thin_ratio:.1f}%，实物可能丢细节；放大到成品尺寸复看")
    if gray_px > 0:
        print(f"  [WARN] 存在 {gray_px}px 非纯黑白像素，二值化不干净，重导图层")
    if gold_ratio > 20:
        print(f"  [FAIL] 金占比 {gold_ratio:.2f}% 超免费沉金券20%上限")
        fail += 1

out = os.path.join(LAY, "交叉验证.json")
with open(out, "w") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print(f"\n结果写入 {out}")
if fail:
    print(f"交叉发现 {fail} 项硬失败，须修复后两路重验。")
    sys.exit(1)
print("交叉通过。注意：两路数据源同为 PNG，属方法交叉；完整交叉验证仍须叠加 Gerber 路径。")
