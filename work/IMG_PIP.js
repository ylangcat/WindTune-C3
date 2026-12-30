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
// U6 pad rect x 12.8804..16.3804, y 12.4232..15.9232
const pad={x1:12.8804,x2:16.3804,y1:12.4232,y2:15.9232};
let total=0, hits=0, hitPts=[], ymaxHit=0, xmin=1e9, xmax=-1e9;
for(let x=pad.x1;x<=pad.x2;x+=0.1){ for(let y=pad.y1;y<=Math.min(pad.y2,13.5);y+=0.1){ total++; if(pip(x,y)){ hits++; if(y>ymaxHit) ymaxHit=y; if(x<xmin) xmin=x; if(x>xmax) xmax=x; } } }
// also sample around top band y 12.0..13.0 across x 1.9..30.4 to see top contour min distance
let top=[]; for(let x=2;x<=30.3;x+=0.25){ let ty=null; for(let y=13.6;y>=10;y-=0.05){ if(pip(x,y)){ ty=y; break; } } top.push([x,ty]); }
return {n,total,hits,ymaxHit:+ymaxHit.toFixed(2),xmin:+xmin.toFixed(2),xmax:+xmax.toFixed(2),p1:pip(14.63,12.55),p2:pip(14.63,12.65),p3:pip(14.63,13.0),top:top.filter(p=>p[1]!==null).map(p=>[+p[0].toFixed(1),+p[1].toFixed(2)])};
