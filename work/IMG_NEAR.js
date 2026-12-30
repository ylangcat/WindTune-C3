const U=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const arr=(await eda.pcb_PrimitiveImage.getAll())||[];
const s=arr.find(q=>q.primitiveId==='0d419fdeaad964f4');
const path=s.complexPolygon[0];
const nums=path.match(/-?\d+(\.\d+)?/g).map(Number);
let pts=[];
for(let i=0;i+1<nums.length;i+=2) pts.push([nums[i]*0.254, nums[i+1]*0.254+12.065]);
// bbox in board mm
let xs=pts.map(p=>p[0]), ys=pts.map(p=>p[1]);
const bb={x1:Math.min(...xs),x2:Math.max(...xs),y1:Math.min(...ys),y2:Math.max(...ys)};
// U6 pad 4 rect
const pad={x1:14.6304-1.75,x2:14.6304+1.75,y1:14.1732-1.75,y2:14.1732+1.75};
let inPad=0, nearBand=0; let highest=0;
for(const p of pts){ if(p[0]>pad.x1&&p[0]<pad.x2&&p[1]>pad.y1&&p[1]<pad.y2) inPad++; if(p[1]>12.35) nearBand++; if(p[1]>highest) highest=p[1]; }
// how many points >12.2 and their x range
let tops=pts.filter(p=>p[1]>12.2); let tx=tops.length?[Math.min(...tops.map(p=>p[0])),Math.max(...tops.map(p=>p[0]))]:null;
return {n:pts.length,bb,padAreaPts:inPad,nearBand,highest:+highest.toFixed(2),topPts:tops.length,topX:tx};
