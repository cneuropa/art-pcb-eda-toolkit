#!/usr/bin/env python3
"""把透明底 PNG 填成纯黑，避免 PCB_lightgraph 把透明区当高亮算成金。"""
import sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGBA')
bg = Image.new('RGBA', im.size, (0, 0, 0, 255))
bg.alpha_composite(im)
bg.convert('RGB').save(dst)
print(f'{src} -> {dst} {im.size}')
