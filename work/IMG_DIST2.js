const U=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const arr=(await eda.pcb_PrimitiveImage.getAll())||[];
const s=arr.find(q=>q.primitiveId==='0d419fdeaad964f4');
const path=s.complexPolygon[0];
const nums=path.match(/-?\d+(\.\d+)?/g).map(Number);
const bx=[],by=[]; for(let i=0;i+1<nums.length;i+=2){ bx.push(nums[i]*0.254); by.push(nums[i+1]*0.254); }
const n=bx.length;
function distAll(off){ const vias=[[3,10],[10,3],[2,5],[24,11]]; return vias.map(([px,py])=>{ let best=1e9; for(let i=0,j=n-1;i<n;j=i++){ const ax=bx[j],ay=by[j]+off, bxx=bx[i],byy=by[i]+off; const dx=bxx-ax,dy=byy-ay; let t=((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy||1); t=Math.max(0,Math.min(1,t)); const d=Math.hypot(px-(ax+t*dx),py-(ay+t*dy)); if(d<best) best=d; } return +best.toFixed(2); }); }
const scan=[]; for(let off=9;off<=15.01;off+=0.25){ scan.push([+off.toFixed(2),distAll(off)]); }
return scan;
