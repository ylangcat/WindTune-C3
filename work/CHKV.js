const s=await eda.pcb_PrimitiveString.getAll(); const M=39.3700787;
return s.filter(x=>x.layer===4 && ['R1','C1','C22'].includes(x.text)||x.text==='10k'||x.text==='100uF').map(x=>x.text+'@'+(x.x/M).toFixed(2)+','+(x.y/M).toFixed(2));
