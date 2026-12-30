// 查 +5V / GND 上所有电容的料号与容值
const M = 39.3700787;
const comps = await eda.pcb_PrimitiveComponent.getAll() || [];
const capD = ['C1','C2','C3','C4','C5','C6','C7','C8','C18','C19','C20','C21','C22','C23','C24','C25'];
const list = comps.filter(c => capD.includes(c.designator)).map(c => ({
  d: c.designator, mfr: c.manufacturer, mfrId: c.manufacturerId, lcsc: c.supplierId,
  x: +(c.x/M).toFixed(2), y: +(c.y/M).toFixed(2),
  fp: (c.footprintName && c.footprintName.name) || (c.footprint && c.footprint.name) || ''
}));
// 全部元件里所有 C 开头
const allC = comps.filter(c => /^C\d+$/.test(c.designator||'')).map(c => c.designator).sort((a,b)=>+a.slice(1)-(+b.slice(1)));
return { list, allC, total: comps.length };
