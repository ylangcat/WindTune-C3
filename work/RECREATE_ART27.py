# -*- coding: utf-8 -*-
"""Re-create the 17 colour-silkscreen objects at final design slots (current session)."""
import json, subprocess, sys, os, time
import design, gen_art_js
M = 39.3700787
PLAN = []
for (n, x, y, s, c) in design.SLOTS_TOP:
    PLAN.append(dict(name=n, side='TOP', layer=3, x=x, y=y, s=s, cover=c, mir='false'))
for (n, x, y, s, c) in design.SLOTS_BOT:
    PLAN.append(dict(name=n, side='BOT', layer=4, x=x, y=y, s=s, cover=c, mir='true'))
resall = []
for i, p in enumerate(PLAN):
    png = 'art_png/a%s.png' % p['cover']
    js = gen_art_js.TPL % (M, gen_art_js.data_uri(png), p['layer'], round(p['x']*M, 2), round((p['y']+p['s'])*M, 2),
                           round(p['s']*M, 2), round(p['s']*M, 2), 0, p['mir'], os.path.basename(png))
    fn = 'R_ART_%s.js' % p['name']
    open(fn, 'w', encoding='utf-8').write(js)
    r = subprocess.run([sys.executable, 'RUN27.py', fn, 'r_art_tmp.json', '60000'], capture_output=True, text=True)
    try:
        res = json.load(open('r_art_tmp.json', encoding='utf-8')); ok = bool(res.get('ok')); val = res.get('value')
    except Exception as e:
        ok = False; val = str(e)
    resall.append(dict(p, ok=ok, res=val))
    print(i+1, p['name'], p['side'], 'a'+p['cover'], 'ok' if ok else 'FAIL', (val or {}).get('out') if ok else val)
    time.sleep(0.15)
json.dump(resall, open('art_recreate_result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('done', sum(1 for r in resall if r['ok']), '/', len(resall))
