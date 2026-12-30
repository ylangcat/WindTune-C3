const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const D=1.6, MIL=+(D*U).toFixed(3); // 62.992 mil
const list=[
 ['f833bc53cb970284','5','SPK_L-'],
 ['b4f7535a4f2ce827','6','SPK_L+'],
 ['e8bc14ab591f955b','7','SPK_R+'],
 ['598a3d09b97611c4','8','SPK_R-'],
 ['905a1d8193c4da1f','9','MONO'],
 ['6e8d7e6ca9fc0223','3','GND'],
 ['d7ad2acae6d58abe','4','MONO'],
 ['4c05ca18e075669e','1','+5V'],
 ['d8c1efa9f52ae0d7','2','GND'],
];
const res=[];
for(const [id,n,net] of list){
  let err=null;
  try{
    await eda.pcb_PrimitivePad.modify(id,{pad:['ELLIPSE',MIL,MIL]});
  }catch(e){ err=String(e&&e.message||e); }
  const p=await eda.pcb_PrimitivePad.get(id);
  const pad=p.getState_Pad?p.getState_Pad():p.pad;
  const hole=p.getState_Hole?p.getState_Hole():p.hole;
  res.push({n,net,pad,hole,err,
    padMm:Array.isArray(pad)?[+(pad[1]).toFixed(3), +(pad[2]/U).toFixed(3)]:null,
    holeMm:Array.isArray(hole)?+(hole[1]/U).toFixed(3):null});
}
return {MIL, res};
