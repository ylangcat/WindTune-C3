// 查 C5：两个焊盘的网络、元件参数、以及两个网络上的所有成员
const M = 39.3700787;
const pads = await eda.pcb_PrimitivePad.getAll() || [];
const comps = await eda.pcb_PrimitiveComponent.getAll() || [];

const c5 = comps.filter(c => (c.designator||c.name||'') === 'C5' || (c.designator||'') === 'C5');
let c5info = c5.map(c => ({
  d: c.designator, name: c.name, device: c.deviceName || c.device,
  x: +((c.x||0)/M).toFixed(3), y: +((c.y||0)/M).toFixed(3),
  rot: c.rotation, fp: c.footprintName || c.footprint
}));

// C5 的焊盘：按 primitiveId 前缀或 componentId
const c5pads = pads.filter(p => (p.primitiveId||'').indexOf((c5[0]||{}).primitiveId||'__none__') === 0);
// 兜底：按坐标范围找
const near = pads.filter(p => p.x/M > 88 && p.x/M < 94 && p.y/M > 44 && p.y/M < 52);

const detail = (c5pads.length ? c5pads : near).map(p => ({
  n: p.padNumber, net: p.net, x: +(p.x/M).toFixed(3), y: +(p.y/M).toFixed(3),
  L: p.layer, pad: p.pad, hole: p.hole
}));

const nets = [...new Set(detail.map(d => d.net).filter(Boolean))];
const members = {};
for (const n of nets) {
  const ps = pads.filter(p => p.net === n);
  members[n] = ps.map(p => ({ c: p.componentId ? '?' : '?', n: p.padNumber, x: +(p.x/M).toFixed(2), y: +(p.y/M).toFixed(2) }));
  // 用元件焊盘前缀反查位号
  members[n] = ps.map(p => {
    const pid = p.primitiveId || '';
    let owner = '';
    for (const c of comps) {
      if (pid.indexOf(c.primitiveId||'') === 0) { owner = c.designator || ''; break; }
    }
    return owner + '.' + p.padNumber + '@(' + (p.x/M).toFixed(2) + ',' + (p.y/M).toFixed(2) + ')';
  });
}

// 该网络的走线长度/去向
return { c5info, detail, nets, members, padCount: pads.length, compCount: comps.length };
