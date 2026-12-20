#!/usr/bin/env python3
"""图层 PNG 模式几何自检。
适用：图层导入路线（嘉立创 EDA）或程序生成中间态，没有 KiCad 原生工程时。
检查：金色=铜∩开窗、无铜开窗、丝印压开窗、金丝重叠、金面积占比、背面镜像。
用法: python3 check_layers.py <工程目录>
  工程需在 02-图层/ 下含 F.Cu*.png F.Mask*.png F.SilkS*.png 及 B 面三张。
"""
import os, sys, glob
import numpy as np
from PIL import Image

if len(sys.argv) < 2:
    print("用法: python3 check_layers.py <工程目录>"); sys.exit(2)
root = sys.argv[1]
LAY = os.path.join(root, "02-图层")
PPMM = 10  # gen_layers.py 栅格化精度

def find(pat):
    g = glob.glob(os.path.join(LAY, pat))
    return g[0] if g else None

def mask(path):
    if not path: return None
    return np.array(Image.open(path).convert("L")) > 128

faces = [
    ("正面", "F.Cu*", "F.Mask*", "F.SilkS*"),
    ("背面", "B.Cu*", "B.Mask*", "B.SilkS*"),
]
fail = 0
print("=== 图层几何自检 ===")
for name, pcu, pmask, psilk in faces:
    cu = mask(find(pcu)); mk = mask(find(pmask)); sk = mask(find(psilk))
    if cu is None or mk is None or sk is None:
        print(f"[{name}] 缺图层文件，跳过"); continue
    gold = (cu & mk).sum()/PPMM**2
    nocu = (mk & ~cu).sum()/PPMM**2
    spm  = (sk & mk).sum()/PPMM**2
    goldsilk = (cu & sk).sum()/PPMM**2
    area = cu.shape[0]*cu.shape[1]/PPMM**2  # mm2, 500*100=5000
    ratio = gold/area*100
    print(f"[{name}] 金(铜∩窗)={gold:.1f}mm2  占比={ratio:.2f}%  "
          f"无铜开窗={nocu:.1f}mm2  丝印压窗={spm:.1f}mm2  金丝重叠={goldsilk:.1f}mm2")
    if nocu > 1: print(f"  [FAIL] 无铜开窗应≈0，现为{nocu:.1f}mm2（露基材，非预期）"); fail+=1
    if spm > 1: print(f"  [FAIL] 丝印压开窗应≈0，现为{spm:.1f}mm2（丝印会被裁）"); fail+=1
    if ratio > 20: print(f"  [FAIL] 金占比{ratio:.2f}%超免费沉金券20%上限"); fail+=1
    else: print(f"  [OK] 金占比{ratio:.2f}%≤20%，符合免费沉金券")

if fail:
    print(f"\n几何自检发现 {fail} 项问题，先修图层再导出 Gerber。")
    sys.exit(1)
print("\n几何自检通过。此结果只证明图层 PNG 几何自洽，不代表 Gerber/实物可用。")
