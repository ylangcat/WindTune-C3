const M=39.3700787; const out={};
const sysLib='0819f05c4eef4c71ace90d822a990e87';
async function mk(dev, x, y, rot){
  const c=await eda.pcb_PrimitiveComponent.create(dev, 1, x*M, y*M, rot||0, false);
  const id=c.primitiveId||c.getState_PrimitiveId&&c.getState_PrimitiveId();
  let pins=[]; try{ pins=(await eda.pcb_PrimitiveComponent.getAllPinsByPrimitiveId(id)||[]).map(p=>({id:p.primitiveId,n:p.padNumber,net:p.net,x:+(p.x/M).toFixed(3),y:+(p.y/M).toFixed(3),pad:p.pad,layer:p.layer})); }catch(e){ pins='ERR '+e; }
  const attrs=(await eda.pcb_PrimitiveAttribute.getAll()).filter(a=>a.parentPrimitiveId===id).map(a=>({id:a.primitiveId,k:a.key,v:String(a.value||'').slice(0,40),x:+(a.x/M).toFixed(2),y:+(a.y/M).toFixed(2)}));
  return {id, designator:c.designator, pins, attrs};
}
try{ out.cap=await mk({libraryUuid:sysLib, uuid:'aa6f916383374785be390c4ddc7bf610'}, 60, 30, 0); }catch(e){ out.capErr=String(e).slice(0,300); }
if(out.cap&&out.cap.id){ try{ await eda.pcb_PrimitiveComponent.delete(out.cap.id); out.capDel=true; }catch(e){ out.capDelErr=String(e).slice(0,200); } }
try{ const hs=await eda.lib_Device.search('HDR1X4'); out.hdr=(hs||[]).slice(0,6).map(x=>({name:x.name,fp:x.footprintName||x.footprint,uuid:x.uuid,lib:x.libraryUuid,sup:x.supplierId})); }catch(e){ out.hdrErr=String(e).slice(0,200); }
try{ out.hdrC=await mk({libraryUuid:sysLib, uuid:'4487ccc3214b48468e87d407f24a3054'}, 62, 30, 0); }catch(e){ out.hdrCErr=String(e).slice(0,300); }
if(out.hdrC&&out.hdrC.id){ try{ await eda.pcb_PrimitiveComponent.delete(out.hdrC.id); out.hdrDel=true; }catch(e){ out.hdrDelErr=String(e).slice(0,200); } }
return out;
