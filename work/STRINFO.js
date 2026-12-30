await eda.dmt_EditorControl.openDocument('5a0ce3175f7b723a');
await eda.dmt_EditorControl.waitForDocumentReady('5a0ce3175f7b723a',30000);
await new Promise(r=>setTimeout(r,300));
const ss=await eda.pcb_PrimitiveString.getAll();
const pick=ss.filter(s=>['RDA5807','FM 88–108 MHz'].includes(s.text)).map(s=>{const o={};for(const k of Object.keys(s)){if(k.startsWith('_')||k==='async')continue;const v=s[k];if(typeof v!=='function')o[k]=(typeof v==='object')?JSON.stringify(v).slice(0,120):v;}return o;});
return pick;
