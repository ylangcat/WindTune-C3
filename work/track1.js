const U=39.3700787, mm=v=>+(v/U).toFixed(3);
const lines=await eda.pcb_PrimitiveLine.getAll();
const t=lines.find(l=>l.primitiveId==='6b781c175af589de');
const out={t:t?{net:t.net,L:t.layer,w:mm(t.lineWidth),a:[mm(t.startX),mm(t.startY)],b:[mm(t.endX),mm(t.endY)]}:null};
// 找出与该端点接近的其他线
if(t){ const ax=mm(t.startX), ay=mm(t.startY), bx=mm(t.endX), by=mm(t.endY);
 const close=(x,y)=>lines.filter(l=>l.primitiveId!==t.primitiveId).filter(l=>[0,2].some(i=>Math.hypot(mm(i?l.endX:l.startX)-x, mm(i?l.endY:l.startY)-y)<0.6))
   .map(l=>({net:l.net,a:[mm(l.startX),mm(l.startY)],b:[mm(l.endX),mm(l.endY)]}));
 out.aNear=close(ax,ay); out.bNear=close(bx,by);
}
return out;
