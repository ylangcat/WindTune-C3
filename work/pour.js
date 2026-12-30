const PCB = '5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB, 30000);
await new Promise(r=>setTimeout(r,800));
const out = {};
try { const p = await eda.pcb_PrimitivePour.getAll(); out.pourCount = Array.isArray(p)?p.length:typeof p; out.pours = (p||[]).slice(0,5).map(x=>({net:x.net, layer:x.layer})); } catch(e){ out.pourErr = String(e).slice(0,120); }
try { const f = await eda.pcb_PrimitiveFill.getAll(); out.fillCount = Array.isArray(f)?f.length:typeof f; } catch(e){ out.fillErr = String(e).slice(0,120); }
try { const v = await eda.pcb_PrimitiveVia.getAll(); out.viaCount = Array.isArray(v)?v.length:typeof v; } catch(e){ out.viaErr = String(e).slice(0,120); }
try { const t = await eda.pcb_PrimitiveText.getAll(); out.textCount = Array.isArray(t)?t.length:typeof t; } catch(e){ out.textErr = String(e).slice(0,120); }
return out;
