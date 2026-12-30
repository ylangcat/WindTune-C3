# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
import os
B="C:/Windows/Fonts/msyh.ttc"; BB="C:/Windows/Fonts/msyhbd.ttc"
def F(px,bold=False): return ImageFont.truetype(BB if bold else B, px)
BG=(10,17,31); TILE=(19,32,58); LINE=(35,56,90); TXT=(230,238,248); MUT=(147,166,192)
CY=(56,189,248); GR=(52,211,153); AM=(251,191,36); RD=(248,113,113)
def grad(w,h):
    im=Image.new('RGB',(w,h),BG); d=ImageDraw.Draw(im)
    for i in range(h):
        k=i/h; c=(int(9+6*k),int(15+10*k),int(28+18*k)); d.line([(0,i),(w,i)],fill=c)
    return im
def dtext(d,xy,s,px,bold=False,fill=TXT,anchor="la"):
    d.text(xy,s,font=F(px,bold),fill=fill,anchor=anchor)
def wrap(d,s,px,maxw):
    f=F(px); out=[]; cur=""
    for ch in s:
        if ch=='\n':
            out.append(cur); cur=""; continue
        if d.textlength(cur+ch,font=f)>maxw and cur:
            out.append(cur); cur=ch
        else: cur+=ch
    if cur: out.append(cur)
    return out
def para(d,x,y,s,px,fill=MUT,maxw=700,lh=None):
    lh=lh or int(px*1.45)
    for ln in wrap(d,s,px,maxw):
        d.text((x,y),ln,font=F(px),fill=fill); y+=lh
    return y
def pill(d,x,y,s,px,fg,bg=None,pad=18,h=None,bold=False):
    f=F(px,bold); tw=d.textlength(s,font=f); h=h or px+22
    d.rounded_rectangle([x,y,x+tw+pad*2,y+h],radius=h//2,fill=bg or TILE,outline=fg,width=2)
    d.text((x+pad,y+h/2),s,font=f,fill=fg,anchor="lm")
    return x+tw+pad*2
def fit(im,w,h):
    r=min(w/im.width,h/im.height); nw,nh=int(im.width*r),int(im.height*r)
    return im.resize((nw,nh),Image.LANCZOS),(w-nw)//2,(h-nh)//2

# ============ 1. 封面：EDA 整板实景 ============
W,H=1600,1200
im=grad(W,H); d=ImageDraw.Draw(im)
pill(d,60,44,"#嘉立创EDA AI生态热身赛 · AI Agent 赛道",24,AM,pad=18)
dtext(d,(60,104),"ESP32-C3 多功能 FM 收音机主板",54,True)
dtext(d,(60,176),"硬件审查与交付 Agent 实战验证 · 嘉立创EDA Pro 工程实景截图",26,False,MUT)
shot=Image.open("ea_full19.png").convert("RGB").crop((42,44,902,692))
nw=1140; nh=int(shot.height*nw/shot.width)
shot=shot.resize((nw,nh),Image.LANCZOS)
x0=(W-nw)//2; y0=222
d.rounded_rectangle([x0-3,y0-3,x0+nw+3,y0+nh+3],radius=14,fill=(28,44,74))
im.paste(shot,(x0,y0))
d.rounded_rectangle([x0-2,y0-2,x0+nw+2,y0+nh+2],radius=12,outline=(56,189,248),width=2)
# bottom chips
chips=[("27 网 · 131 脚  0 差异",GR),("丝印 34 → 69 条",CY),("DRC 10 → 1 条（9 条已归因）",AM)]
cx=60; cy=1128
for s,c in chips:
    cx=pill(d,cx,cy,s,26,c,pad=22,h=52,bold=True)+16
im.save("share_1_board.png"); print("s1",im.size)

# ============ 2. 数据卡 ============
W,H=1600,1200
im=grad(W,H); d=ImageDraw.Draw(im)
pill(d,60,40,"AI Agent 赛道 · 实测结果",24,AM,pad=18)
dtext(d,(60,96),"把硬件审查做成可复验的闭环",54,True)
dtext(d,(60,168),"只读审查 → 问题清单与补丁 → 自动修复 → 复验输出报告",26,False,MUT)
tiles=[
 ("① 原理图 / PCB 网表","0 差异","27 个网络 / 131 个引脚逐脚比对一致","补画 C26 去耦符号、Unique ID 对齐，网表同步无缺漏"),
 ("② 顶层丝印补齐与避让","34 → 69 条","新增 35 条：27 规格值 + 8 条 ± 极性","统一 0.8 mm 字高 / 0.15 mm 线宽，碰撞检查 0 重叠"),
 ("③ DRC 分类归因","10 → 1 条","9 条 Safe Spacing 归因：4 颗 GND 过孔×2 + 图形超板边 0.64 mm","余 1 条为 U3 / J2 裸焊盘结构性 Netlist Error，已给建议"),
 ("④ 工程规模（实时复核）","40 元件","147 焊盘 · 344 走线 · 51 过孔 · 2 铺铜","丝印 69 条（顶层 64 / 底层 5）· 原理图 42 元件"),
]
for i,(lab,big,d1,d2) in enumerate(tiles):
    x=60+(i%2)*760; y=230+(i//2)*350; rw,rh=720,325
    d.rounded_rectangle([x,y,x+rw,y+rh],radius=22,fill=TILE,outline=LINE,width=2)
    dtext(d,(x+34,y+26),lab,25,True,CY)
    dtext(d,(x+34,y+72),big,68,True,TXT)
    yy=para(d,x+34,y+178,d1,25,TXT,rw-68,36)
    para(d,x+34,yy+6,d2,23,MUT,rw-68,34)
# footer
d.rounded_rectangle([60,960,1540,1120],radius=20,fill=(15,28,50),outline=LINE,width=2)
dtext(d,(90,984),"规则确定化：网表解析 / 间距归因 / 丝印坐标均由确定性脚本计算，模型负责规划与解释，结果可复现。",25,False,TXT)
pill(d,90,1046,"#嘉立创EDA AI生态热身赛",25,AM,pad=18,h=48,bold=True)
im.save("share_2_metrics.png"); print("s2",im.size)

# ============ 3. 沉金图形 ============
W,H=1600,1200
im=grad(W,H); d=ImageDraw.Draw(im)
pill(d,60,40,"专项审查 · 特殊工艺",24,AM,pad=18)
dtext(d,(60,96),"沉金图形：铜层图片 + 阻焊开窗",52,True)
dtext(d,(60,166),"layer1 铜图 与 layer5 阻焊开窗：同尺寸 28.45 × 12.7 mm、同位置对齐 → 单色露铜沉金图形",25,False,MUT)
g=Image.open("v_gold_edge2.png").convert("RGB")
g2=Image.new("RGB",(720,600),(0,0,0))
gg=g.resize((720,int(g.height*720/g.width)),Image.LANCZOS)
g2.paste(gg,(0,0))
im.paste(g2,(60,230)); d.rectangle([58,228,782,832],outline=(56,130,200),width=2)
dtext(d,(60,850),"EDA 实景：灰色方焊盘为 U6 pad4（+5V），下方横线即图形上沿",24,False,MUT)
d.rounded_rectangle([60,900,782,1065],radius=18,fill=TILE,outline=LINE,width=2)
dtext(d,(86,920),"为什么是单色金",26,True,AM)
para(d,86,966,"铜箔蚀刻线宽约 0.127 mm，眼睛 / 发丝等细线会粘连成块；成品为金色剪影 / 线稿，不是彩色印刷。",24,MUT,670,36)
fx=830; fw=710
blocks=[
 ("① 下沿超板边 0.64 mm", AM, "图形 y = −0.64 mm 越出板底边，会被铣掉一截（唯一一条板框类 DRC）；不能整体上移——上移会碰到 +5V 焊盘。"),
 ("② 与 4 颗 GND 过孔零间距", GR, "过孔 (2,5) (3,10) (10,3) (24,11) 全为 GND → 图形铜接地，无电气影响；阻焊开窗同时把这 4 个孔开窗露金。"),
 ("③ 距 U6 +5V 焊盘 0.36 mm", CY, "图上可见明显间隙：未压到 +5V，不会短路；图形区域内无其他网络走线/焊盘。"),
]
y=230
for t,c,body in blocks:
    d.rounded_rectangle([fx,y,1580,y+190],radius=18,fill=TILE,outline=LINE,width=2)
    dtext(d,(fx+26,y+22),t,32,True,c)
    para(d,fx+26,y+78,body.replace("087 ",""),25,TXT,fw-52,38)
    y+=212
dtext(d,(60,1100),"结论：沉金图形方案成立，电气 0 影响；3 项外观/工艺注意点已逐项核清。",26,True,GR)
im.save("share_3_gold.png"); print("s3",im.size)

# ============ 4. 丝印细节 ============
W,H=1600,1200
im=grad(W,H); d=ImageDraw.Draw(im)
pill(d,60,40,"丝印审查 · 规格值与极性",24,AM,pad=18)
dtext(d,(60,96),"顶层丝印：34 → 69 条",52,True)
dtext(d,(60,166),"新增 27 条规格值 + 8 条极性 · 0.8 mm 字高 / 0.15 mm 线宽 · 避开焊盘、过孔、位号与原丝印",25,False,MUT)
b16=Image.open("board16.png").convert("RGB")
def crop_mm(x1,y1,x2,y2):
    return b16.crop((int(x1*20),int((70-y2)*20),int(x2*20),int((70-y1)*20)))
tilesp=[("C22 100uF ±（电解电容极性）",crop_mm(55.5,0.8,80.5,10.8)),
        ("C25 100uF ± · D1 SS34 的 K / A",crop_mm(9.2,27.2,26.8,41.2)),
        ("D2 WS2812B ±（pin1 +5V / pin3 GND）",crop_mm(84,48.8,99.2,64.2)),
        ("C3 / C4 100nF · R1 / R2 10kΩ（ESP32-C3 区）",crop_mm(62,40.5,86,56.5))]
for i,(cap,cim) in enumerate(tilesp):
    x=60+(i%2)*760; y=225+(i//2)*430; rw,rh=720,405
    d.rounded_rectangle([x,y,x+rw,y+rh],radius=18,fill=(232,236,241))
    fi,fx_,fy_=fit(cim,rw-30,rh-72); im.paste(fi,(x+15+fx_,y+14+fy_))
    d.rectangle([x,y,x+rw,y+rh],outline=LINE,width=2)
    capim=grad(rw,0) if False else None
    dtext(d,(x+22,y+rh-48),cap,25,True,CY)
dtext(d,(60,1120),"原有 33 条功能标注、产品名 WindTune C3、彩图和 40 个位号全部保留未动。",25,False,MUT)
im.save("share_4_silk.png"); print("s4",im.size)
