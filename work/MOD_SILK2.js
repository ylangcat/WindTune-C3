const U=39.3700787;
let r=null,e=null;
try{ r=await eda.pcb_PrimitiveString.modify('8416c3b001014158',{x:95.55*U,y:55.5*U,fontSize:0.6*U,lineWidth:0.14*U}); }catch(ex){ e=String(ex).slice(0,200); }
await new Promise(r=>setTimeout(r,600));
let sav='n/a'; try{ sav=JSON.stringify(await eda.pcb_Document.save()).slice(0,80); }catch(ex){ sav='ERR '+String(ex).slice(0,100); }
return {r:r?String(r).slice(0,80):null,e,sav};
