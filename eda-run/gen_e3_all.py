import base64
from pathlib import Path
from PIL import Image

LAYERS = Path("D:/art-pcb/wow-shaman-gift/02-图层")
HERE = Path(__file__).resolve().parent

# 50x100 mm in mil
X0, Y0 = 1020, 1020
W, H = 1929, 3897
X1, Y1 = X0 + W, Y0 + H

# name -> (layer id, mirror)
LAYER_MAP = {
    "F.Cu": (1, False),
    "F.Mask": (5, False),
    "F.SilkS": (3, False),
    "B.Cu": (2, True),
    "B.Mask": (6, True),
}

entries = []
for name, (layer, mirror) in LAYER_MAP.items():
    png = LAYERS / f"{name}.png"
    img = Image.open(png).convert("L")
    b64 = base64.b64encode(png.read_bytes()).decode("ascii")
    entries.append(f"""['{name}', '{b64}', {img.width}, {img.height}, {layer}, {'true' if mirror else 'false'}]""")

js = f"""const out = {{}};
// 只清理本脚本上一轮生成的同名板，避免过程板堆积；不动工程里其他文档
const allBefore = await eda.dmt_Pcb.getAllPcbsInfo();
for (const p of allBefore) {{
  if ((p.name || '').toLowerCase() === 'shamancard') await eda.dmt_Pcb.deletePcb(p.uuid);
}}
await eda.dmt_Project.waitForReady().catch(()=>false);
const pcbUuid = await eda.dmt_Pcb.createPcb();
await eda.dmt_Project.waitForReady().catch(()=>false);
const tabId = await eda.dmt_EditorControl.openDocument(pcbUuid);
if (!tabId || !(await eda.dmt_EditorControl.waitForDocumentReady(tabId))) return {{ error: 'PCB not ready' }};
await eda.dmt_Pcb.modifyPcbName(pcbUuid, 'ShamanCard');
await eda.dmt_Project.waitForReady().catch(()=>false);
out.pcbName = (await eda.dmt_Pcb.getPcbInfo(pcbUuid))?.name;
const X0={X0},Y0={Y0},X1={X1},Y1={Y1},W={W},H={H};
// 板框外扩 20mil，图元内缩，避免 DRC 判图元包围盒贴板框中心线
const BX0={X0-20},BY0={Y0-20},BX1={X1+20},BY1={Y1+20};
const outline = eda.pcb_MathPolygon.createPolygon([BX0,BY0,'L',BX1,BY0,BX1,BY1,BX0,BY1,BX0,BY0]);
out.boardLine = (await eda.pcb_PrimitivePolyline.create('',11,outline,10,false)).getState_PrimitiveId();
const cases = [{','.join(entries)}];
for (const [name,b64,w,h,layer,mirror] of cases) {{
  const t = Date.now();
  try {{
    const bin=atob(b64); const arr=new Uint8Array(bin.length);
    for(let i=0;i<bin.length;i++) arr[i]=bin.charCodeAt(i);
    const blob=new Blob([arr],{{type:'image/png'}});
    const poly=await eda.pcb_MathPolygon.convertImageToComplexPolygon(blob,w,h,0.01,0.5,0,0,true,true);
    if(!poly) {{ out[name]={{error:'trace undefined'}}; continue; }}
    // create(x, y, ...) 的 y 是图元底边锚点，图元向上延伸 H；传 Y1 才能让包围盒落在板框内
    const pic=await eda.pcb_PrimitiveImage.create(X0,Y1,poly,layer,W,H,0,mirror,false);
    out[name]=pic ? {{ id:pic.getState_PrimitiveId(), layer:pic.getState_Layer(),
      mirror:pic.getState_HorizonMirror(), polygons:poly.getSourceStrictComplex().length,
      ms:Date.now()-t }} : {{ error:'create undefined' }};
  }} catch(e) {{ out[name]={{error:String(e).slice(0,160)}}; }}
}}
out.pcbUuid = pcbUuid;
out.tabId = tabId;
const zoomed = await eda.pcb_Document.zoomToBoardOutline();
out.zoomed = zoomed;
return out;
"""
(HERE / "e3_all.js").write_text(js, encoding="utf-8")
print("generated", len(js))
