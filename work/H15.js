const log=[], err=[];
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const BATCH=[
  // PAM_L 旧路径
  ['452185b7abc3b52e','71b64e5613071a31','cf49ab40a3c8a6b7','59300bde97e4194e','61b5adb0ebe62721'],
  // PAM_R 旧路径
  ['1ac27a89e4f7c561','8ef2febc36397bad','8d43ca2bf1127207','ad98d16097c121b3','a329154954edf657'],
  // MONO 旧路径（通往老 R9 位置）
  ['ac79412433659778','dc76a60839141609','0ee96494f284dd34','0491e77753485512','6a5621a3ecd2d066']
];
for(let bi=0;bi<BATCH.length;bi++){
  for(const id of BATCH[bi]){
    try{ await eda.pcb_PrimitiveLine.delete(id); log.push('del '+id.slice(0,8)); }
    catch(e){ err.push('del '+id.slice(0,8)+': '+String(e).slice(0,60)); }
    await sleep(120);
  }
  await sleep(700);
}
await sleep(500);
const chk=(await eda.pcb_PrimitiveLine.getAll()||[]).length;
return {log,err,totalLines:chk};
