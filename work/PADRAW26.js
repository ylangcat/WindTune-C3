const M=39.3700787;
const ps=await eda.pcb_PrimitivePad.getAll();
const want=['35866239c55e9da2','b0b18593e45e8ca6','61afb0aa52ffb6fe'];
const out={};
for(const p of ps){ if(['SW1','J1','SW2'].includes(p.padNumber)){} }
// dump pads with padNumber 1/2 and coords near SW1, J1, SW2
const near=(x,y,r)=>Math.abs(p=>0);
let res=[];
for(const p of ps){
  const x=p.x/M,y=p.y/M;
  if((Math.abs(x-6.35)<1 && y>21 && y<29 && Math.abs(y-22.9)<0.5) || (Math.abs(x-6.35)<1 && Math.abs(y-27.9)<0.5) || (Math.abs(x-6.35)<2 && Math.abs(y-38.1)<0.2) || (Math.abs(x-45.3)<1 && Math.abs(y-6.92)<0.2)){
    res.push({n:p.padNumber,x:+x.toFixed(2),y:+y.toFixed(2),pad:p.pad,rot:p.rotation,hole:p.hole});
  }
}
return res;
