const id1='ae04aa0c0def8ea8', id2='367491538665ffe9';
const log=[], err=[];
const all=await eda.pcb_PrimitiveComponent.getAll();
const c1=all.find(c=>c.primitiveId===id1);
if(!c1) return {err:'C1 not found'};
const op=Object.assign({}, c1.otherProperty||{});
op['Value']='1uF';
op['LCSC Part Name']='1uF ±10% 16V';
op['Description']='容值:1uF;精度:±10%;额定电压:16V;温度系数:X5R;';
op['Temperature Coefficient']='X5R';
op['Datasheet']='';
try{ await eda.pcb_PrimitiveComponent.modify(id1,{otherProperty:op}); log.push('C1 modified'); }
catch(e){ err.push('C1 '+String(e).slice(0,120)); }
try{ await eda.pcb_PrimitiveComponent.modify(id2,{otherProperty:op}); log.push('C2 modified'); }
catch(e){ err.push('C2 '+String(e).slice(0,120)); }
const a2=await eda.pcb_PrimitiveComponent.getAll();
for(const id of [id1,id2]){
  const c=a2.find(z=>z.primitiveId===id);
  log.push(id.slice(0,4)+' -> '+(c&&c.otherProperty?c.otherProperty['Value']:'?'));
}
return {log,err};
