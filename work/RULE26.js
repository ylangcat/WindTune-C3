const out={};
try{ const n=await eda.pcb_Drc.getCurrentRuleConfigurationName(); out.name=n; }catch(e){ out.nerr=String(e).slice(0,200); }
try{ const c=await eda.pcb_Drc.getCurrentRuleConfiguration(); out.cfg=c; }catch(e){ out.cerr=String(e).slice(0,200); }
try{ const l=await eda.pcb_Drc.getAllRuleConfigurations(); out.all=l; }catch(e){ out.aerr=String(e).slice(0,200); }
return out;
