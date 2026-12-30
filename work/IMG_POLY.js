const U=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const arr=(await eda.pcb_PrimitiveImage.getAll())||[];
const out=[];
for(const s of arr){
  let path=s.complexPolygon? s.complexPolygon[0] : null;
  let bbox=null,n=0;
  if(typeof path==='string'){
    const nums=path.match(/-?\d+(\.\d+)?/g)||[]; n=nums.length;
    let xs=[],ys=[];
    for(let i=0;i+1<nums.length;i+=2){ xs.push(+nums[i]); ys.push(+nums[i+1]); }
    bbox={minx:Math.min(...xs),maxx:Math.max(...xs),miny:Math.min(...ys),maxy:Math.max(...ys)};
  }
  out.push({id:s.primitiveId,layer:s.layer,x_mm:+(s.x/U).toFixed(2),y_mm:+(s.y/U).toFixed(2),w_mm:+(s.width/U).toFixed(2),h_mm:+(s.height/U).toFixed(2),rot:s.rotation,pathType:typeof path,n,nums:path?path.length:0,bbox,head:typeof path==='string'?path.slice(0,120):null});
}
return out;
