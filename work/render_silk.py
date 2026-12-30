import json, math
from PIL import Image, ImageDraw, ImageFont
D = json.load(open('work/dump.json', encoding='utf-8'))['value']
S = 16.0
W, H = int(100*S)+60, int(70*S)+60
img = Image.new('RGB', (W, H), (12, 14, 16))
dr = ImageDraw.Draw(img, 'RGBA')
ox = oy = 30
def P(x, y): return (ox+x*S, oy+(70.0-y)*S)
f = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 11)
# 板框
dr.rectangle([P(0,70), P(100,0)], outline=(70,110,70,255), width=2)
# 焊盘（只画轮廓，示意阻焊开窗）
for p in D['pads']:
    x, y = P(p['x'], p['y'])
    r = 3.2 if p.get('L') in (12,) else 2.6
    dr.ellipse([x-r, y-r, x+r, y+r], outline=(200,170,90,220), width=1)
# 过孔
for v in D['vias']:
    x, y = P(v['x'], v['y'])
    dr.ellipse([x-2, y-2, x+2, y+2], outline=(120,120,130,200), width=1)
# 丝印文字：顶层白 / 底层淡青
for s in D.get('strs', []):
    x, y = P(s['x'], s['y'])
    if s.get('L') == 4:
        dr.text((x-len(s['t'])*2.6, y-5), s['t'], font=f, fill=(105,130,140,230))
    else:
        dr.text((x-len(s['t'])*2.6, y-5), s['t'], font=f, fill=(245,245,245,245))
img.save('work/silk_top.png')
print('ok', img.size)
