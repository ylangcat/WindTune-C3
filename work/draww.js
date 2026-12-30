let det=null; try { det = await eda.pcb_Drc.checkDetailed({}); } catch(e){ return {err:e.message}; }
const v0 = (det.violations||[])[0] || {};
return { total:det.totalCount, keys:Object.keys(v0), sample:JSON.parse(JSON.stringify(v0)), all:(det.violations||[]).map(x=>JSON.parse(JSON.stringify(x))) };
