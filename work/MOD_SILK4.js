const U=39.3700787;
const mods=[['cc1bd8851de3107a',10.65,36.18],['d19bcaa81b68ea3f',15.1,36.18]];
const log=[];
for(const [id,x,y] of mods){
  try{ await eda.pcb_PrimitiveString.modify(id,{x:x*U,y:y*U}); log.push('ok '+id.slice(0,6)); }
  catch(e){ log.push('ERR '+String(e).slice(0,120)); }
  await new Promise(r=>setTimeout(r,200));
}
await new Promise(r=>setTimeout(r,500));
let sav='n/a'; try{ sav=JSON.stringify(await eda.pcb_Document.save()).slice(0,80); }catch(e){ sav='ERR '+String(e).slice(0,100); }
return {log,sav};
