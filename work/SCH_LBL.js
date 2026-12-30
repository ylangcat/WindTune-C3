const PAGE='e98faaf326b0ff2a';
await eda.dmt_EditorControl.openDocument(PAGE);
await eda.dmt_EditorControl.waitForDocumentReady(PAGE,30000);
await new Promise(r=>setTimeout(r,1000));
const at=await eda.sch_PrimitiveAttribute.getAll();
const w=await eda.sch_PrimitiveWire.getAll();
const ids={'j1pin2_gnd':'0da9ab46cfa710e2','u5pin3_gnd':'d4ea3355ef487d69','c25_vsysbulk':'2a7e6fc223c5d776','u5pin4_gnd':'aef8b7e812d28056'};
const sda=w.find(x=>x.net==='SDA'); const scl=w.find(x=>x.net==='SCL');
if(sda) ids.sda=sda.primitiveId; if(scl) ids.scl=scl.primitiveId;
const out={nAttr:at.length, ids};
for(const k of Object.keys(ids)){
  const id=ids[k];
  out[k]=at.filter(a=>a.parentPrimitiveId===id).map(a=>({key:a.key,val:a.value,x:Math.round(a.x*10)/10,y:Math.round(a.y*10)/10,net:a.net||'',id:a.primitiveId}));
}
// any attribute that looks like a net label anywhere? group keys where value is a net name
const netnames=new Set(['GND','VSYS','VSYS_BULK','VBAT','BAT_NEG','SDA','SCL','+5V','+3V3','ANT']);
out.netlike=at.filter(a=>netnames.has(String(a.value))).map(a=>({key:a.key,val:a.value,x:Math.round(a.x*10)/10,y:Math.round(a.y*10)/10,id:a.primitiveId,pid:a.parentPrimitiveId||null})).slice(0,30);
// wires: where is VSYS label near c25? list wires near (1170,620)
out.near=w.filter(x=>{const l=x.line||[];for(let i=0;i<l.length;i+=2){if(Math.abs(l[i]-1170)<40&&Math.abs(l[i+1]-620)<40)return true;}return false;}).map(x=>({id:x.primitiveId,net:x.net,line:x.line}));
return out;
