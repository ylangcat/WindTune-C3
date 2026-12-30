const out={};
for(const k of Object.keys(eda)) if(/^sch_Source|^sch_Primitive|^sch_Net/.test(k)){ try{ out[k]=Object.keys(eda[k]); }catch(e){} }
return out;
