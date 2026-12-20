#!/usr/bin/env bash
# 初始化一个艺术 PCB 工程的标准目录结构
# 用法: bash scaffold.sh <项目名>
set -euo pipefail

if [ $# -lt 1 ]; then
  echo "用法: bash scaffold.sh <项目名>" >&2
  exit 2
fi

ROOT="$1"
if [ -e "$ROOT" ]; then
  echo "目录已存在: $ROOT" >&2
  exit 1
fi

mkdir -p "$ROOT"/{01-设计素材,02-图层,03-EDA工程,04-Gerber,05-校验,06-文档,scripts}

cat > "$ROOT/06-文档/README.md" <<'EOF'
# 项目名称

主题、正反图案说明、版权声明。

## 规格

板材 / 层数 / 板厚 / 铜厚 / 阻焊 / 丝印 / 表面处理 / 圆角。

## 功能

有则列出 NFC、触摸发光、ESD 的实现与供电方式；无则写"纯装饰，无电气功能"。

## 复刻流程

导入工程 → 3D 核对正反面 → DRC → 导出 Gerber → 工厂确认工艺 → 打样。

## 版权

> 本项目为非官方、非商业同人作品。角色及相关视觉元素权利归各自权利人。
EOF

cat > "$ROOT/06-文档/校验清单.md" <<'EOF'
# 校验清单

- [ ] 原生工程重开后严格 DRC：0 错误 0 警告
- [ ] 最小铜间距（正／背）：
- [ ] 丝印到开窗最小净距（正／背）：
- [ ] 无铜开窗面积：0 mm²
- [ ] 丝印压开窗面积：0 mm²
- [ ] 沉金面积占比：
- [ ] 3D 双面阅读方向、孔槽贯通、板框闭合
- [ ] Gerber 回读：铜／开窗／丝印／板框／钻孔齐全
- [ ] ERC 通过（带电路时）
- [ ] 天线区无铜、金环有缺口、VOUT 走线不穿天线区（默认 NFC 板）
- [ ] 触摸电极无开窗露铜、TVS 靠近引脚（仅可选触摸方案启用时）
EOF

echo "已创建工程骨架: $ROOT"
find "$ROOT" -type f | sort
