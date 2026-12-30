let r={};
try{ const info=await eda.dmt_Project.getCurrentProjectInfo(); r.info=info&&{uuid:info.uuid,name:info.friendlyName||info.name}; }catch(e){ r.ierr=String(e).slice(0,200); }
const PCB='5a0ce3175f7b723a';
try{ await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000); r.doc=true; }catch(e){ r.docErr=String(e).slice(0,200); }
try{ const cs=await eda.pcb_PrimitiveComponent.getAll(); r.comps=(cs||[]).length; }catch(e){ r.compErr=String(e).slice(0,200); }
try{ const ps=await eda.pcb_PrimitivePad.getAll(); r.pads=(ps||[]).length; }catch(e){ r.padErr=String(e).slice(0,200); }
try{ const ls=await eda.pcb_PrimitiveLine.getAll(); r.lines=(ls||[]).length; }catch(e){ r.lineErr=String(e).slice(0,200); }
try{ const vs=await eda.pcb_PrimitiveVia.getAll(); r.vias=(vs||[]).length; }catch(e){}
try{ const ss=await eda.pcb_PrimitiveString.getAll(); r.strs=(ss||[]).length; }catch(e){}
try{ const zs=await eda.pcb_PrimitiveZone.getAll(); r.zones=(zs||[]).length; r.zone0=zs&&zs[0]&&Object.keys(zs[0]); }catch(e){ r.zoneErr=String(e).slice(0,200); }
try{ const dr=await eda.pcb_Drc.checkDetailed({}); r.drc=dr.totalCount; r.drcList=(dr.errors||dr.list||[]).slice(0,12).map(e=>({rule:e.rule||e.ruleName,type:e.type,pos:e.pos||[e.x,e.y],m1:e.message||e.msg})); }catch(e){ r.drcErr=String(e).slice(0,200); }
return r;
