const U=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const arr=(await eda.pcb_PrimitiveImage.getAll())||[];
const s=arr.find(q=>q.primitiveId==='0d419fdeaad964f4');
const path=s.complexPolygon[0];
const nums=path.match(/-?\d+(\.\d+)?/g).map(Number);
const bx=[],by=[]; for(let i=0;i+1<nums.length;i+=2){ bx.push(nums[i]*0.254); by.push(nums[i+1]*0.254); }
const n=bx.length;
function distTo(px,py,off){ let best=1e9; for(let i=0,j=n-1;i<n;j=i++){ const ax=bx[j],ay=by[j]+off, bxx=bx[i],byy=by[i]+off; const dx=bxx-ax,dy=byy-ay; let t=((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy||1); t=Math.max(0,Math.min(1,t)); const d=Math.hypot(px-(ax+t*dx),py-(ay+t*dy)); if(d<best) best=d; } return +best.toFixed(3); }
const vias={v1:[3,10],v2:[10,3],v3:[2,5],v4:[24,11]};
const padSamples={padC:[14.63,14.17],padBottomMid:[14.63,12.43],padBottomL:[13.5,12.6]};
const out={};
for(const off of [12.065,11.43,11.7,12.4]){ const o={}; for(const k in vias) o[k]=distTo(vias[k][0],vias[k][1],off); for(const k in padSamples) o[k]=distTo(padSamples[k][0],padSamples[k][1],off); out['off'+off]=o; }
// bbox at off=11.43
let ymin=1e9,ymax=-1e9; for(const v of by){ if(v<ymin)ymin=v; if(v>ymax)ymax=v; }
out.ySpanRel=[+ (ymin).toFixed(3), +(ymax).toFixed(3)];
return out;
