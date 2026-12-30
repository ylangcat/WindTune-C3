const U=39.3700787, mm=v=>+(v/U).toFixed(4);
const comps=await eda.pcb_PrimitiveComponent.getAll();
const pads=await eda.pcb_PrimitivePad.getAll();
const strs=await eda.pcb_PrimitiveString.getAll();
return {
  compKeys:Object.keys(comps[0]||{}),
  compSample: JSON.stringify(comps[0]).slice(0,600),
  padKeys:Object.keys(pads[0]||{}),
  padSample: JSON.stringify(pads[0]).slice(0,600),
  strKeys:Object.keys(strs[0]||{}),
  strSample: JSON.stringify(strs[0]).slice(0,600),
  nC:comps.length, nP:pads.length, nS:strs.length
};
