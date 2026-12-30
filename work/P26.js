const U='23074723ea554aabb43ab1604ec1d120';
let r={};
try{ const info=await eda.dmt_Project.getCurrentProjectInfo(); r.info=info&&{uuid:info.uuid,name:info.friendlyName||info.name}; }catch(e){ r.ierr=String(e).slice(0,300); }
const PCB='5a0ce3175f7b723a';
try{ await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000); r.doc=true; }catch(e){ r.docErr=String(e).slice(0,300); }
try{ const cs=await eda.pcb_PrimitiveComponent.getAll(); r.comps=(cs||[]).map(c=>({id:c.id,d:c.designator,fp:c.footprintName||c.footprint||c.fp,x:c.x,y:c.y,rot:c.rotation||c.rot,layer:c.layer})); }catch(e){ r.compErr=String(e).slice(0,300); }
try{ const cs=await eda.pcb_PrimitiveComponent.getAll(); r.one=cs&&cs[0]&&Object.keys(cs[0]); }catch(e){}
try{ const ps=await eda.pcb_PrimitivePad.getAll(); r.pads=(ps||[]).length; r.pad0=ps&&ps[0]&&Object.keys(ps[0]); }catch(e){ r.padErr=String(e).slice(0,300); }
try{ const ls=await eda.pcb_PrimitiveLine.getAll(); r.lines=(ls||[]).length; }catch(e){}
try{ const vs=await eda.pcb_PrimitiveVia.getAll(); r.vias=(vs||[]).length; }catch(e){}
try{ const ss=await eda.pcb_PrimitiveString.getAll(); r.strs=(ss||[]).length; }catch(e){}
try{ const dr=await eda.pcb_Drc.checkDetailed({}); r.drc=dr.totalCount; r.drcList=(dr.errors||dr.list||[]).length; }catch(e){ r.drcErr=String(e).slice(0,300); }
return r;
