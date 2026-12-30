const out={};
const tries=['pcb_Layer','pcb_LayerManager','dmt_Layer','pcb_Layers','dmt_LayerManager'];
for(const k of tries){ out[k]=typeof eda[k]; }
// dump keys containing 'ayer' on eda
try{ out.edaKeys=Object.keys(eda).filter(k=>/ayer/i.test(k)); }catch(e){ out.e1=String(e); }
try{ if(eda.pcb_Layer){ out.layers=await eda.pcb_Layer.getAll(); } }catch(e){ out.e2=String(e).slice(0,200); }
return out;
