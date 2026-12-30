const strs=await eda.pcb_PrimitiveString.getAll()||[];
return strs.filter(s=>s.layer===3&&s.y/39.3700787>34.5&&s.y/39.3700787<36.5&&s.x/39.3700787<9).map(s=>({t:s.text,x:s.x/39.3700787,y:s.y/39.3700787,fs:s.fontSize/39.3700787,lw:s.lineWidth/39.3700787,keys:Object.keys(s),proto:Object.getOwnPropertyNames(Object.getPrototypeOf(s)).slice(0,30)}));
