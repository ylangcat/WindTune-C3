const out={};
const PCB='5a0ce3175f7b723a';
await eda.dmt_EditorControl.openDocument(PCB); await eda.dmt_EditorControl.waitForDocumentReady(PCB,30000);
const NETS=['AUDIO_L','AUDIO_R','ENC_A','ENC_B','ENC_SW','MONO','PAM_L','PAM_R','RGB_1A','RGB_DATA','RGB_DIN','SCL','SDA','VBAT_SENSE'];
try{ const job=await eda.pcb_Document.startAutoRouting({RoutingNets:NETS}); out.job=job; }catch(e){ out.aerr=String(e).slice(0,500); }
out.lines=(await eda.pcb_PrimitiveLine.getAll()||[]).length;
return out;
