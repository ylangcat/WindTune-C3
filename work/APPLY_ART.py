# -*- coding: utf-8 -*-
"""Create all 17 colour-silkscreen image objects (5 top + 12 bottom) one call each."""
import json, subprocess, sys, os, time
import design, gen_art_js

M = 39.3700787
PLAN = []
for (n, x, y, s, c) in design.SLOTS_TOP:
    PLAN.append(dict(name=n, side='TOP', layer=3, x=x, y=y, s=s, cover=c, mir='false'))
for (n, x, y, s, c) in design.SLOTS_BOT:
    PLAN.append(dict(name=n, side='BOT', layer=4, x=x, y=y, s=s, cover=c, mir='true'))

def run():
    out = []
    for i, p in enumerate(PLAN):
        js = 'ART_%s.js' % p['name']
        tpl = gen_art_js.TPL
        png = 'art_png/a%s.png' % p['cover']
        body = tpl % (M, gen_art_js.data_uri(png), p['layer'], round(p['x']*M, 2), round((p['y']+p['s'])*M, 2),
                      round(p['s']*M, 2), round(p['s']*M, 2), 0, p['mir'], os.path.basename(png))
        # keep a marker in the pcb so objects can be identified later
        body = body.replace("return {out, sv};", "return {out, sv, tag:'ART:%s'};" % p['name'])
        open(js, 'w', encoding='utf-8').write(body)
        r = subprocess.run([sys.executable, 'RUN26.py', js, 'art_tmp_out.json', '60000'], capture_output=True, text=True)
        res = json.load(open('art_tmp_out.json', encoding='utf-8'))
        rec = dict(p); rec['ok'] = bool(res.get('ok')); rec['res'] = res.get('value'); rec['err'] = res.get('error')
        out.append(rec)
        print(i+1, p['name'], p['side'], p['cover'], 'ok' if rec['ok'] else 'FAIL', (res.get('value') or {}).get('out') if rec['ok'] else res.get('error'))
        time.sleep(0.2)
    json.dump(out, open('art_apply_result.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('done', sum(1 for r in out if r['ok']), '/', len(out))
if __name__ == '__main__':
    run()
