const U='23074723ea554aabb43ab1604ec1d120';
let r={};
try{ r.opened=await eda.dmt_Project.openProject(U); }catch(e){ r.err=String(e).slice(0,300); }
try{ if(eda.dmt_Project.waitForReady) await eda.dmt_Project.waitForReady(U, 20000); }catch(e){ r.werr=String(e).slice(0,200); }
try{ const info=await eda.dmt_Project.getCurrentProjectInfo(); r.info=info&&{uuid:info.uuid,name:info.friendlyName||info.name}; }catch(e){ r.ierr=String(e).slice(0,200); }
const PCB='5a0ce3175f7b723a';
try{ await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000); r.doc=true; }catch(e){ r.docErr=String(e).slice(0,200); }
try{ const d=await eda.pcb_Drc.checkDetailed({}); r.drc=d.totalCount; }catch(e){ r.drcErr=String(e).slice(0,200); }
try{ const ss=await eda.pcb_PrimitiveString.getAll(); r.strs=(ss||[]).length; }catch(e){ r.strErr=String(e).slice(0,200); }
try{ const cs=await eda.pcb_PrimitiveComponent.getAll(); r.comps=(cs||[]).length; }catch(e){ r.compErr=String(e).slice(0,200); }
try{ const imgs=await eda.pcb_PrimitiveImage.getAll(); r.images=(imgs||[]).length; }catch(e){ r.imgErr=String(e).slice(0,200); }
try{ const lines=await eda.pcb_PrimitiveLine.getAll(); r.lines=(lines||[]).length; }catch(e){}
return r;
