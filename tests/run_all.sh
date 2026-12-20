#!/usr/bin/env bash
# 一键跑通 3 个测试案例。缺可选依赖时跳过对应步骤并说明，不静默失败。
set -u
cd "$(dirname "$0")/.." || exit 1
PY=${PYTHON:-python3}
OUT=/tmp/art-pcb-skill-selftest
rm -rf "$OUT"
mkdir -p "$OUT"

pass=0; fail=0
ok(){ echo "  [PASS] $1"; pass=$((pass+1)); }
no(){ echo "  [FAIL] $1"; fail=$((fail+1)); }

echo "========== 案例 1：徽记一键分层 =========="
if "$PY" -c "import playwright" 2>/dev/null; then
  "$PY" scripts/prep_black.py tests/case1_layer_split/input/徽记_原图.png "$OUT/徽记_黑底.png" \
    && ok "透明底填黑" || no "透明底填黑"
  "$PY" scripts/export_plg_layers.py "$OUT/徽记_黑底.png" "$OUT/case1" 55 110 \
    && ok "便携版自动导出三层" || no "便携版自动导出三层"
  echo "  参数守卫（t2<=t1 应报错）："
  if "$PY" scripts/export_plg_layers.py "$OUT/徽记_黑底.png" "$OUT/case1_bad" 110 55 >"$OUT/case1_bad.log" 2>&1; then
    no "参数守卫未拦下非法阈值"
  elif grep -q "maskThreshold(t2)" "$OUT/case1_bad.log"; then
    ok "参数守卫拦下非法阈值"
  else
    no "参数守卫报错原因不符（可能环境问题）"
  fi
else
  echo "  [SKIP] 未安装 playwright，跳过自动导出；便携版 HTML 双击可手动完成本案例"
fi

echo "========== 案例 2：几何双路交叉验证 =========="
"$PY" scripts/check_layers.py tests/case2_geometry_xcheck/input \
  && ok "check_layers.py 逐像素自检" || no "check_layers.py 逐像素自检"
if "$PY" -c "import scipy" 2>/dev/null; then
  "$PY" scripts/cross_check.py tests/case2_geometry_xcheck/input \
    && ok "cross_check.py 第二路径交叉" || no "cross_check.py 第二路径交叉"
  # cross_check 会把结果写进输入目录，清理掉以免污染仓库输入
  rm -f tests/case2_geometry_xcheck/input/02-图层/交叉验证.json
else
  echo "  [SKIP] 未安装 scipy，跳过第二路径交叉"
fi

echo "========== 案例 3：挂孔与天线避让 =========="
"$PY" scripts/make_mounting_hole.py tests/case3_mounting_hole/input "$OUT/case3" --x 25 --y 5 --dia 3.2 \
  && ok "正常挖孔与自检" || no "正常挖孔与自检"
if "$PY" scripts/make_mounting_hole.py tests/case3_mounting_hole/input "$OUT/case3_bad" --x 25 --y 1 --dia 3.2 >"$OUT/case3_bad.log" 2>&1; then
  no "边界守卫未拦下贴板边的孔"
elif grep -q "孔边到板边" "$OUT/case3_bad.log"; then
  ok "边界守卫拦下贴板边的孔"
else
  no "边界守卫报错原因不符（可能环境问题）"
fi

echo "========== 汇总 =========="
echo "PASS=$pass FAIL=$fail  产物目录：$OUT"
[ "$fail" -eq 0 ] || exit 1
