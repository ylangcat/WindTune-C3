const out={};
try{ out.name = await eda.pcb_Drc.getCurrentRuleConfigurationName(); }catch(e){out.e1=String(e)}
try{ const c = await eda.pcb_Drc.getCurrentRuleConfiguration(); out.cfg = JSON.parse(JSON.stringify(c,(k,v)=>typeof v==='function'?'[fn]':v)); }catch(e){out.e2=String(e).slice(0,200)}
try{ const nr = await eda.pcb_Drc.getNetRules(); out.net = JSON.parse(JSON.stringify(nr,(k,v)=>typeof v==='function'?'[fn]':v)).slice(0,3000); }catch(e){out.e3=String(e).slice(0,200)}
return out;
