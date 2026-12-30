const U=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const arr=(await eda.pcb_PrimitiveImage.getAll())||[];
const s=arr.find(q=>q.primitiveId==='0d419fdeaad964f4');
const path=s.complexPolygon[0];
const nums=path.match(/-?\d+(\.\d+)?/g).map(Number);
const px=[],py=[]; for(let i=0;i+1<nums.length;i+=2){ px.push(nums[i]*0.254); py.push(nums[i+1]*0.254+12.065); }
const n=px.length;
function pip(x,y){ let inside=false; for(let i=0,j=n-1;i<n;j=i++){ if((py[i]>y)!==(py[j]>y)){ const xi=px[i]+(y-py[i])*(px[j]-px[i])/(py[j]-py[i]); if(x<xi) inside=!inside; } } return inside; }
const topAt=(x)=>{ for(let y=13.2;y>=11.5;y-=0.01){ if(pip(x,y)) return +y.toFixed(2); } return null; };
const xsamp=[2,3,10,14.63,15,16,17,20,24,28,30];
const res={}; for(const x of xsamp) res[x]=topAt(x);
const vias={v1:pip(3,10),v2:pip(10,3),v3:pip(2,5),v4:pip(24,11)};
// continuous x-range at y=12.5 inside
let runs=[],cur=null;
for(let x=1.9;x<=30.4;x+=0.05){ const on=pip(x,12.5); if(on&&!cur) cur=[+x.toFixed(2)]; if(!on&&cur){ cur.push(+(x-0.05).toFixed(2)); runs.push(cur); cur=null; } }
if(cur){ cur.push(30.4); runs.push(cur); }
return {res,vias,runs};
