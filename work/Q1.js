const keys=Object.keys(eda||{}).filter(k=>/pcb|sch|dmt|doc/i.test(k));
let cur=null; try{ cur=await eda.dmt_EditorControl.getCurrentDocumentInfo(); }catch(e){ cur=String(e)+String(e&&e.stack||''); }
let ctx=null; try{ ctx=await eda.dmt_EditorControl.getCurrentDocumentContext(); }catch(e){ ctx=String(e); }
return {keys,cur:JSON.stringify(cur).slice(0,600),ctx:JSON.stringify(ctx).slice(0,600), hasPcb: typeof eda.pcb_PrimitiveComponent};
