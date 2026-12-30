const U=39.3700787;
const mods=[['fc9a075ce90e770c',16.35,33.85],['71cac32abb540fac',29.2,69.0]];
const log=[];
for(const [id,x,y] of mods){
  try{ await eda.pcb_PrimitiveString.modify(id,{x:x*U,y:y*U}); log.push('mod '+id.slice(0,6)+' ok'); }
  catch(e){ log.push('ERR '+id+' '+String(e).slice(0,150)); }
  await new Promise(r=>setTimeout(r,200));
}
await new Promise(r=>setTimeout(r,500));
let sav='n/a'; try{ sav=JSON.stringify(await eda.pcb_Document.save()).slice(0,80); }catch(e){ sav='ERR '+String(e).slice(0,100); }
return {log,sav};
