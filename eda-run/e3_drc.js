let gate = null, gateErr = null, detail = null, detailErr = null;
try { gate = await eda.pcb_Drc.check(true, false, false); }
catch (e) { gateErr = String(e).slice(0, 300); }
try { detail = await eda.pcb_Drc.checkDetailed({ includeGroups: true }); }
catch (e) { detailErr = String(e).slice(0, 300); }
let summary = null;
if (detail) {
  const keys = Object.keys(detail);
  summary = { keys };
  for (const k of keys) {
    const v = detail[k];
    if (typeof v === 'number' || typeof v === 'boolean') summary[k] = v;
    else if (Array.isArray(v)) summary[k] = { count: v.length, first: JSON.stringify(v[0] ?? null).slice(0, 400) };
    else if (v && typeof v === 'object') summary[k] = { keys: Object.keys(v).slice(0, 20), sample: JSON.stringify(v).slice(0, 600) };
  }
}
return { gate, gateErr, detailErr, summary };
