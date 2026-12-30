import json, sys
from PIL import Image, ImageDraw, ImageFont
D = json.load(open('work/geo10.json', encoding='utf-8'))['value']
U = 39.3700787
X1, Y1, X2, Y2 = 72.0, 4.0, 95.0, 30.0
S = 46.0
W, H = int((X2-X1)*S), int((Y2-Y1)*S)
img = Image.new('RGB', (W, H), (14, 20, 16)); dr = ImageDraw.Draw(img, 'RGBA')
def P(x, y): return ((x-X1)*S, (Y2-y)*S)
f  = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 13)
fs = ImageFont.truetype("C:/Windows/Fonts/consola.ttf", 11)
for gx in range(int(X1), int(X2)+1):
    dr.line([P(gx, Y1), P(gx, Y2)], fill=(255, 255, 255, 14))
for gy in range(int(Y1), int(Y2)+1):
    dr.line([P(X1, gy), P(X2, gy)], fill=(255, 255, 255, 14))
# 模块轮廓
dr.rectangle([P(74.128, 28.275)[0], P(74.128, 28.275)[1], P(92.128, 7.275)[0], P(92.128, 7.275)[1]],
             outline=(255, 80, 80, 190), width=2)
dr.text(P(74.4, 27.95), 'U3 module outline 18 x 21 mm', font=fs, fill=(255, 120, 120, 230))
# 焊盘
U3 = [p for p in D['pads'] if p.get('L') == 12 and p.get('pad') and p['pad'][0] in ('RECT', 'ELLIPSE')
      and p['pad'][1] > 1.0 and 73.5 < p['x'] < 93.0 and 7.0 < p['y'] < 29.0]
for p in U3:
    x, y = p['x'], p['y']; pd = p['pad']
    if pd[0] == 'RECT':
        w, h = pd[1]/U, pd[2]/U
    else:
        w = pd[1]; h = pd[2]/U
    a = [P(x-w/2, y-h/2)[0], P(x-w/2, y-h/2)[1], P(x+w/2, y+h/2)[0], P(x+w/2, y+h/2)[1]]
    a = [min(a[0], a[2]), min(a[1], a[3]), max(a[0], a[2]), max(a[1], a[3])]
    dr.rectangle(a, fill=(196, 142, 62, 235), outline=(255, 214, 130, 255))
    # 孔 1.0mm
    hr = 0.5*S
    dr.ellipse([P(x, y)[0]-hr, P(x, y)[1]-hr, P(x, y)[0]+hr, P(x, y)[1]+hr], fill=(18, 22, 18, 255))
    lbl = '%s·%s' % (p['n'], p['net'])
    px, py = P(x, y+h/2)
    dr.text((px-len(lbl)*3.0, py+3), lbl, font=fs, fill=(255, 240, 200, 245))
# 中心距标注（上排、下排）
top = sorted([p for p in U3 if p['y'] > 20], key=lambda p: p['x'])
bot = sorted([p for p in U3 if p['y'] < 12], key=lambda p: p['x'])
def dim(row, ylev, tag):
    for i in range(len(row)-1):
        x1, x2 = row[i]['x'], row[i+1]['x']
        d = x2-x1
        yy = P(0, ylev)[1]
        dr.line([P(x1, ylev), P(x2, ylev)], fill=(120, 220, 255, 170), width=1)
        dr.line([P(x1, ylev-0.25), P(x1, ylev+0.25)], fill=(120, 220, 255, 170), width=1)
        dr.line([P(x2, ylev-0.25), P(x2, ylev+0.25)], fill=(120, 220, 255, 170), width=1)
        dr.text(((P(x1, ylev)[0]+P(x2, ylev)[0])/2-10, yy-14), '%.2f' % d, font=fs, fill=(140, 230, 255, 240))
dim(top, 29.4, 'top')
dim(bot, 3.4, 'bottom')
# 排距
dr.line([P(93.6, top[0]['y']), P(93.6, bot[0]['y'])], fill=(255, 190, 90, 190), width=1)
dr.text(P(93.75, (top[0]['y']+bot[0]['y'])/2), 'pitch %.2f' % (top[0]['y']-bot[0]['y']), font=fs, fill=(255, 210, 130, 240))
dr.text((8, 6), 'U3 pads after fix: RECT 1.6x1.6mm, hole 1.0mm  |  grid 1mm, S=46px/mm', font=f, fill=(230, 230, 230, 240))
img.save('work/u3_pads_final.png')
print(img.size, 'pads', len(U3))
