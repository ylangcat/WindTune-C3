# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw
import json, design, occ, bottomfit

TOPS = [(n, x, y, sz, c) for (n, x, y, sz, c) in design.SLOTS_TOP]
BOTS = [(n, x, y, sz, c) for (n, x, y, sz, c) in design.SLOTS_BOT]
S = 9

def cover(n, px):
    im = Image.open('art_png/a%s.png' % n).convert('RGB').resize((px, px), Image.LANCZOS)
    return im

def draw_top():
    im = Image.new('RGB', (100*S, 70*S), (110, 24, 26)); dr = ImageDraw.Draw(im)
    # traces hint: skip. pads grey, bodies outline, strings yellow
    for d in occ.b26.POS:
        x1, y1, x2, y2 = occ.body_rect(d)
        dr.rectangle([x1*S, (70-y2)*S, x2*S, (70-y1)*S], outline=(210, 170, 40), width=1)
    for (cx, cy), sh, w, h, ang in occ.pads():
        dr.ellipse([(cx-w/2)*S, (70-cy-h/2)*S, (cx+w/2)*S, (70-cy+h/2)*S], fill=(190, 195, 200))
    for (x1, y1, x2, y2), t in occ.strings():
        dr.rectangle([x1*S, (70-y2)*S, x2*S, (70-y1)*S], outline=(255, 220, 80))
    for name, x, y, s, c in TOPS:
        im.paste(cover(c, int(round(s*S))), (int(round(x*S)), int(round((70-y-s)*S))))
    im.save('preview_top_art.png')

def draw_bottom():
    im = Image.new('RGB', (100*S, 70*S), (110, 24, 26)); dr = ImageDraw.Draw(im)
    occb = bottomfit.occ; res = bottomfit.res
    for iy in range(len(occb)):
        for ix in range(len(occb[0])):
            if occb[iy][ix]:
                x = ix*res; y = 70-(iy+1)*res
                dr.rectangle([x*S, y*S, (x+res)*S, (y+res)*S], fill=(190, 190, 190))
    # mirror to bottom view: x' = 100 - x - s
    for name, x, y, s, c in BOTS:
        cv = cover(c, int(round(s*S)))
        xb = 100 - x - s
        im.paste(cv, (int(round(xb*S)), int(round((70-y-s)*S))))
    im.save('preview_bottom_art.png')

if __name__ == '__main__':
    draw_top(); draw_bottom(); print('ok')
