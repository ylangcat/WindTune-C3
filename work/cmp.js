const out={};
try{ out.net = await eda.sys_Tool.netlistComparison(); }catch(e){ out.netErr=String(e).slice(0,150); }
return {net: out.net===undefined?'undef':JSON.stringify(out.net).slice(0,1200), netErr:out.netErr};