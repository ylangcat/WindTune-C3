const U=39.3700787,mm=v=>+(v/U).toFixed(2);
const st=await eda.pcb_PrimitiveString.getAll();
return st.map(s=>({id:s.primitiveId,t:s.text,x:mm(s.x),y:mm(s.y),L:s.layer,h:mm(s.fontSize||0),rot:s.rotation||0}));