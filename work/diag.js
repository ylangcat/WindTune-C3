const ws = await eda.sch_PrimitiveWire.getAll();
const near = ws.filter(w => {
  const l = w.line; if(!l) return false;
  for (let i=0;i<l.length;i+=2) { if (Math.abs(l[i+1]-675)<3 && Math.abs(l[i]-555)<40) return true; }
  return false;
}).map(w=>({net:w.net,line:w.line}));
const attrs = await eda.sch_PrimitiveAttribute.getAll();
return { wireCount: ws.length, near, attrCount: attrs.length, attrs: attrs.slice(0,10).map(a=>({t:a.primitiveType, net:a.net, x:a.x, y:a.y, keys:Object.keys(a)})) };
