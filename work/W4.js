const U=39.3700787;
await eda.pcb_PrimitiveLine.modify('21274fe27c927aea',{lineWidth:0.432*U});
const a=await eda.pcb_PrimitiveLine.get('21274fe27c927aea');
await eda.pcb_Document.save();
return {w:+(a.lineWidth/U).toFixed(3)};
