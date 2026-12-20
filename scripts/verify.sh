#!/usr/bin/env bash
# 艺术 PCB 输出文件验证：跑 DRC、查 Gerber 完整性、算线圈电感
# 用法: bash verify.sh <工程目录>
#   工程目录需含 board.kicad_pcb 与 gerbers/ 子目录
set -uo pipefail

if [ $# -lt 1 ]; then
  echo "用法: bash verify.sh <工程目录>" >&2
  exit 2
fi

ROOT="$1"
PCB="$ROOT/board.kicad_pcb"
GERBERS="$ROOT/gerbers"
PASS=0
FAIL=0

ok()   { echo "  [OK]   $1"; PASS=$((PASS+1)); }
bad()  { echo "  [FAIL] $1"; FAIL=$((FAIL+1)); }
info() { echo "  [INFO] $1"; }

echo "=== 艺术 PCB 输出验证 ==="
echo "工程目录: $ROOT"

# 第1层：原生 DRC
echo
echo "[第1层] 规则验证"
if [ ! -f "$PCB" ]; then
  bad "找不到 board.kicad_pcb，跳过 DRC"
elif ! command -v kicad-cli >/dev/null 2>&1; then
  info "未安装 kicad-cli，跳过 DRC（装 KiCad 9/10 后重跑）"
elif kicad-cli pcb drc --severity-all --exit-code-violations \
    --format report -o "$ROOT/drc.rpt" "$PCB" >/dev/null 2>&1; then
  ok "DRC 通过，0 违规，报告见 drc.rpt"
else
  bad "DRC 有违规，查看 $ROOT/drc.rpt"
fi

# 第2层：Gerber 完整性
echo
echo "[第2层] Gerber 完整性"
if [ ! -d "$GERBERS" ]; then
  bad "找不到 $GERBERS 目录"
else
  for layer in F.Cu B.Cu F.Mask B.Mask F.SilkS B.SilkS Edge.Cuts; do
    if ls "$GERBERS"/*"$layer"* >/dev/null 2>&1; then
      ok "图层 $layer 存在"
    else
      bad "缺少图层 $layer"
    fi
  done
  if ls "$GERBERS"/*.drl "$GERBERS"/*drill* >/dev/null 2>&1; then
    ok "钻孔文件存在"
  else
    bad "缺少钻孔文件（纯装饰板可忽略此项）"
  fi
  if command -v gerbv >/dev/null 2>&1; then
    info "已装 gerbv，请手动叠加核查: gerbv $GERBERS/*"
  else
    info "未装 gerbv，可用在线 Tracespace/Gerblook 预览分层"
  fi
fi

# 第3层：线圈电感
echo
echo "[第3层] 线圈电感仿真"
CALC="$ROOT/coil_calc.py"
if [ ! -f "$CALC" ]; then
  info "未找到 coil_calc.py，跳过电感计算"
  info "从 RoyalFlux 仓库取脚本，按板形改 W/S/N/R_OUT 常量后重跑"
elif command -v python3 >/dev/null 2>&1; then
  info "运行电感计算（核对四算法偏差是否在±5%内）:"
  python3 "$CALC" 2>/dev/null | sed 's/^/    /' || info "计算失败，检查脚本常量"
else
  info "未找到 python3，跳过"
fi

# 汇总
echo
echo "=== 结果 ==="
echo "通过: $PASS   失败: $FAIL"
if [ "$FAIL" -gt 0 ]; then
  echo "离线验证未全通过，先修 FAIL 项再进入第4层外观与第5层实物验证。"
  exit 1
fi
echo "离线验证通过。仍须完成第4层外观核查与第5层实物测试，方可判定可用。"
