const U=39.3700787, PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB);
await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
await new Promise(r=>setTimeout(r,300));
const ids=["594fc50e0397985a", "1f353c885e507382", "5cda644cdeb9752d", "212bc88cc6d33885", "8945ef0cebc589d0", "81ef1cfea56f3c98", "a5a7bcbf3eec6ed5", "a0201238d8401301", "015fd1f7b9d0bd21", "9fed3efb31723803", "746bb2dfcf425362", "6c2b7fb7b6653cf0", "6dc14ebbcd391639", "bb76bb4442aeb904", "358c2254731e743b", "b6ba53c32adc2f8e", "71cac32abb540fac", "ff305432a1d52c21", "a7b172504e00cf20", "98877547e219523e", "ec95accee12a1411", "e4062b7c0ae6c061", "bb6e708a815f9093", "55a692817c151bc7", "fa1dff2cad3eb8bb", "62308e89cf3c1f67", "9b5bec8a38a976ca", "8a719401515aae09", "9c77b4b75f8dc4a6", "16c804c94413353d", "fc9a075ce90e770c", "cc1bd8851de3107a", "d19bcaa81b68ea3f", "8416c3b001014158", "1ddff1b57503bf38"];
const strs=(await eda.pcb_PrimitiveString.getAll())||[];
let done=0, err=[];
for(const s of strs){ if(!ids.includes(s.primitiveId)) continue;
  try{ await eda.pcb_PrimitiveString.modify(s.primitiveId,{fontSize:0.8*U,lineWidth:0.15*U}); done++; }catch(e){ err.push(String(e).slice(0,80)); }
}
await new Promise(r=>setTimeout(r,800));
let sav='n/a'; try{ sav=JSON.stringify(await eda.pcb_Document.save()).slice(0,80); }catch(ex){ sav='ERR '+String(ex).slice(0,100); }
const all=(await eda.pcb_PrimitiveString.getAll())||[];
const chk=all.filter(s=>ids.includes(s.primitiveId)).map(s=>({t:s.text,fs:+(s.fontSize/U).toFixed(2),lw:+(s.lineWidth/U).toFixed(2)}));
const bad=chk.filter(c=>Math.abs(c.fs-0.8)>0.01||Math.abs(c.lw-0.15)>0.01);
return {done,err,sav,n:all.length,nChk:chk.length,bad};
