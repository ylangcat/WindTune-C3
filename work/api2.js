const out={};
for(const k of Object.keys(eda).sort()){ if(/^lib|^sch_Lib|^dmt_Lib|^sys_|^dmt_/.test(k)){ try{ out[k]=typeof eda[k]==='object'?Object.keys(eda[k]).slice(0,40):typeof eda[k]; }catch(e){} } }
return out;
