const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const comps=await eda.pcb_PrimitiveComponent.getAll();
const list=comps.map(c=>({d:c.designator,id:c.primitiveId,x:mm(c.x),y:mm(c.y),
  fp:c.footprintName,net:c.net||'',L:c.layer,rot:c.rotation}));
const u3=list.filter(c=>c.d==='U3');
const u3like=list.filter(c=>/8403|PAM/i.test(String(c.fp))||/8403/.test(String(c.d)));
const pads=await eda.pcb_PrimitivePad.getAll();
// 这 9 个焊盘有没有 componentId
const ids=['f833bc53cb970284','b4f7535a4f2ce827','e8bc14ab591f955b','598a3d09b97611c4',
 '905a1d8193c4da1f','6e8d7e6ca9fc0223','d7ad2acae6d58abe','4c05ca18e075669e','d8c1efa9f52ae0d7'];
const own=[];
for(const id of ids){
  const p=pads.find(x=>(x.primitiveId||'')===id);
  own.push({id, n:String(p&&p.padNumber), net:p&&p.net,
    componentId:(p&&p.componentId)||'', padType:p&&p.padType});
}
return {u3, u3likeCount:u3like.length, u3like:u3like.slice(0,5), totalComps:list.length, own};
