#!/usr/bin/env python3
"""在六图层上挖 NPTH 钥匙链挂孔，并输出钻孔规格与带孔预览。

用法：
  python3 make_mounting_hole.py <图层目录> <输出目录> [选项]

图层目录需含 F.Cu/F.Mask/F.SilkS 与 B 面三张 PNG（L 模式，默认 10px/mm，50x100mm）。
脚本不改动输入，在输出目录写带孔的六层 PNG、钻孔规格 JSON 和预览。

挂孔 = NPTH 非金属化孔：孔壁无铜、纯机械，只能钻在铜的净空区里。
孔位默认板顶居中（钥匙链常挂一端），孔径默认 3.2mm（穿 M3 环／钥匙圈），
孔边到铜留 0.3mm 净空，孔边到板边留 ≥0.5mm。带 NFC 天线时孔不得切断天线回路。
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

PPMM_DEFAULT = 10


def load_layers(src):
    names = ["F.Cu", "F.Mask", "F.SilkS", "B.Cu", "B.Mask", "B.SilkS"]
    found, arrs = {}, {}
    for n in names:
        hits = [f for f in os.listdir(src)
                if f.startswith(n) and f.lower().endswith((".png", ".bmp"))]
        if not hits:
            sys.exit(f"[FAIL] 缺图层 {n}*（{src}）")
        p = os.path.join(src, sorted(hits)[0])
        arrs[n] = np.array(Image.open(p).convert("L")) > 127
        found[n] = p
    return arrs, found


def save_mask(arr, path):
    Image.fromarray(np.where(arr, 255, 0).astype(np.uint8)).save(path)


def disc_mask(shape, cx, cy, r_px):
    """返回以 (cx,cy) 为心、半径 r_px 的圆布尔掩膜。"""
    h, w = shape
    yy, xx = np.mgrid[0:h, 0:w]
    return (xx - cx) ** 2 + (yy - cy) ** 2 <= r_px ** 2


def main():
    ap = argparse.ArgumentParser(description="六图层挖 NPTH 钥匙链挂孔")
    ap.add_argument("src", help="图层目录")
    ap.add_argument("dst", help="输出目录")
    ap.add_argument("--x", type=float, default=25.0, help="孔心 X，mm（自板左边；默认居中25）")
    ap.add_argument("--y", type=float, default=5.0, help="孔心 Y，mm（自板顶边；默认5）")
    ap.add_argument("--dia", type=float, default=3.2, help="孔径 mm（默认3.2，穿M3/钥匙圈）")
    ap.add_argument("--cu-clear", type=float, default=0.3, help="孔边到铜净空 mm（默认0.3）")
    ap.add_argument("--edge-clear", type=float, default=0.5, help="孔边到板边最小距离 mm（默认0.5）")
    ap.add_argument("--ppmm", type=float, default=PPMM_DEFAULT, help="像素每毫米（默认10）")
    ap.add_argument("--back", action="store_true", help="同时在背面同位置挖孔（通孔；默认即通孔，两面都挖）")
    args = ap.parse_args()

    ppmm = args.ppmm
    arrs, found = load_layers(args.src)
    h, w = next(iter(arrs.values())).shape
    board_w, board_h = w / ppmm, h / ppmm
    os.makedirs(args.dst, exist_ok=True)

    cx, cy = args.x * ppmm, args.y * ppmm
    r_hole = args.dia / 2 * ppmm
    r_cu = r_hole + args.cu_clear * ppmm

    # --- 几何硬校验 ---
    errs = []
    edge_d = min(args.x - args.dia / 2, args.y - args.dia / 2,
                 board_w - args.x - args.dia / 2, board_h - args.y - args.dia / 2)
    if edge_d < args.edge_clear - 1e-6:
        errs.append(f"孔边到板边仅 {edge_d:.2f}mm，小于要求 {args.edge_clear}mm（孔会破板边）")
    if args.dia < 0.5:
        errs.append(f"孔径 {args.dia}mm 小于 NPTH 工艺下限 0.5mm")
    if cx - r_hole < 0 or cx + r_hole > w or cy - r_hole < 0 or cy + r_hole > h:
        errs.append("孔超出板框")
    if errs:
        for e in errs:
            print(f"[FAIL] {e}")
        sys.exit(1)

    hole = disc_mask((h, w), cx, cy, r_hole)
    cu_keepout = disc_mask((h, w), cx, cy, r_cu)

    # 挖孔前统计孔净空区内原有铜面积，用于提示"是否切到天线/走线"
    cu_before = int(arrs["F.Cu"][cu_keepout].sum()) + int(arrs["B.Cu"][cu_keepout].sum())
    cu_before_mm2 = cu_before / (ppmm ** 2)

    out = {}
    for n, a in arrs.items():
        b = a.copy()
        if n.endswith(".Cu"):
            # 铜层：孔＋净空全部去铜，保证孔壁无铜、周围无悬空铜岛
            b[cu_keepout] = False
        elif n.endswith(".Mask"):
            # 阻焊层：孔区开窗（露基材，随后被钻掉），净空环保持盖油
            b[hole] = False
        elif n.endswith("SilkS"):
            # 丝印层：孔＋净空环不印丝印（避免丝印悬在孔边被裁）
            b[cu_keepout] = False
        out[n] = b
        save_mask(b, os.path.join(args.dst, n.replace(".", "_") + "_带孔.png"))

    # --- 带孔预览：金/暗金/白/黑 四态 ---
    def render(cu, mask, silk):
        img = np.zeros((*cu.shape, 3), dtype=np.uint8)
        img[:] = (14, 15, 20)
        img[cu & ~mask] = (92, 70, 32)
        img[cu & mask] = (206, 162, 60)
        img[silk] = (240, 236, 224)
        img[hole] = (0, 0, 0)  # 孔：黑（透空）
        # 孔壁描一圈灰，示意钻切边缘
        rim = disc_mask((h, w), cx, cy, r_hole + 1.2) & ~hole
        img[rim] = (120, 120, 125)
        return img

    prev = render(out["F.Cu"], out["F.Mask"], out["F.SilkS"])
    Image.fromarray(prev).save(os.path.join(args.dst, "预览_正面_带挂孔.png"))
    prev_b = render(out["B.Cu"][:, ::-1], out["B.Mask"][:, ::-1], out["F.SilkS"][:, ::-1])
    Image.fromarray(prev_b).save(os.path.join(args.dst, "预览_背面_带挂孔.png"))

    # --- 自检 ---
    checks = {}
    for side in ("F", "B"):
        checks[f"{side}孔净空区残余铜"] = int(out[f"{side}.Cu"][cu_keepout].sum())
        checks[f"{side}孔区有铜(须为0)"] = int(out[f"{side}.Cu"][hole].sum())
    fail = any(v > 0 for k, v in checks.items() if "残余铜" in k or "孔区有铜" in k)

    spec = {
        "孔类型": "NPTH 非金属化通孔（孔壁无铜，纯机械，不可作为电气连接/接地）",
        "孔心mm": {"x": round(args.x, 3), "y": round(args.y, 3), "原点": "板左上角"},
        "孔径mm": round(args.dia, 3),
        "孔径公差mm": "±0.08（JLCPCB 常规机械孔；下单按成品孔径标注）",
        "孔边到铜净空mm": args.cu_clear,
        "孔边到板边实测mm": round(edge_d, 3),
        "孔边到板边要求mm": args.edge_clear,
        "孔净空区原有铜面积mm2": round(cu_before_mm2, 2),
        "天线提示": ("孔净空区原铜 >0，可能切到天线/走线；天线回路被切断会作废，"
                 "务必把孔挪到天线闭环外侧或重画天线绕开孔") if cu_before_mm2 > 0.5
                 else "孔净空区无原有铜，未切到天线/走线",
        "下单项": "钻孔文件标 NPTH（非金属化），不可设 PTH；孔壁不得镀铜",
        "圆角板提示": "挂孔布在圆角卡的一端时，孔边到圆弧最近距离也要 ≥0.5mm",
        "自检": checks,
    }
    with open(os.path.join(args.dst, "钻孔规格.json"), "w") as f:
        json.dump(spec, f, ensure_ascii=False, indent=2)

    print(json.dumps(spec, ensure_ascii=False, indent=2))
    if fail:
        print("\n[FAIL] 孔净空区仍有铜，自检未过。")
        sys.exit(1)
    print("\n[OK] 挂孔自检通过：两面孔壁无铜、净空区无残余铜。此结果只证明图层几何，制造以钻孔文件为准。")


if __name__ == "__main__":
    main()
