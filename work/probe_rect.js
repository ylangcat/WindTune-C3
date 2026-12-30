const U=39.3700787;
const id='905a1d8193c4da1f';
const M=+(1.6*U).toFixed(3);
await eda.pcb_PrimitivePad.modify(id,{pad:['RECT',M,M,0]});
const p=await eda.pcb_PrimitivePad.get(id);
const pad=p.getState_Pad?p.getState_Pad():p.pad;
return {written:['RECT',M,M,0], readBack:pad, mm:Array.isArray(pad)?[+(pad[1]).toFixed(3),+(pad[2]/U).toFixed(3)]:null,
        sm: p.getState_SolderMaskAndPasteMaskExpansion?p.getState_SolderMaskAndPasteMaskExpansion():p.solderMaskAndPasteMaskExpansion,
        padType:p.getState_PadType?p.getState_PadType():p.padType};
