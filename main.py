#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""World's Worst Alarm Clock: Wake the Cat - stdlib-only PNG scene."""
import os, struct, zlib, math, random

W = H = 1024
buf = bytearray(W * H * 3)
rng = random.Random(42)

def clamp(v): return 0 if v < 0 else 255 if v > 255 else int(v)
def shade(c, f): return tuple(clamp(x * f) for x in c)
def mix(a, b, t): return tuple(clamp(a[i] + (b[i] - a[i]) * t) for i in range(3))

def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        # subtle deterministic dither for colour richness
        d = ((x * 37 + y * 91) % 13) - 6
        i = (y * W + x) * 3
        buf[i] = clamp(c[0] + d); buf[i+1] = clamp(c[1] + d); buf[i+2] = clamp(c[2] - d)

def rect(x0, y0, x1, y1, c, c2=None):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    for y in range(max(0, y0), min(H, y1)):
        col = mix(c, c2, (y - y0) / max(1, y1 - y0)) if c2 else c
        for x in range(max(0, x0), min(W, x1)):
            px(x, y, col)

def ellipse(cx, cy, rx, ry, c, c2=None):
    for y in range(int(cy-ry), int(cy+ry)+1):
        if y < 0 or y >= H: continue
        t = (y - cy) / ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1 - t*t)
        col = mix(c, c2, (t+1)/2) if c2 else c
        for x in range(int(cx-dx), int(cx+dx)+1):
            px(x, y, col)

def circle(cx, cy, r, c, c2=None): ellipse(cx, cy, r, r, c, c2)

def ring(cx, cy, r, wdt, c):
    for y in range(int(cy-r-wdt), int(cy+r+wdt)+1):
        for x in range(int(cx-r-wdt), int(cx+r+wdt)+1):
            d = math.hypot(x-cx, y-cy)
            if abs(d - r) <= wdt/2: px(x, y, c)

def poly(pts, c, c2=None):
    ys = [p[1] for p in pts]; y0, y1 = int(min(ys)), int(max(ys))
    for y in range(max(0, y0), min(H, y1+1)):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, yy1 = pts[i]; x2, yy2 = pts[(i+1) % n]
            if (yy1 <= y < yy2) or (yy2 <= y < yy1):
                xs.append(x1 + (y - yy1) * (x2 - x1) / (yy2 - yy1))
        xs.sort()
        col = mix(c, c2, (y-y0)/max(1, y1-y0)) if c2 else c
        for i in range(0, len(xs)-1, 2):
            for x in range(int(xs[i]), int(xs[i+1])+1): px(x, y, col)

def line(x0, y0, x1, y1, wdt, c):
    steps = max(2, int(math.hypot(x1-x0, y1-y0)))
    for i in range(steps+1):
        t = i/steps
        circle(x0+(x1-x0)*t, y0+(y1-y0)*t, wdt/2, c)

def arc(cx, cy, r, a0, a1, wdt, c):
    steps = max(8, int(abs(a1-a0)*r/3))
    for i in range(steps+1):
        a = a0 + (a1-a0)*i/steps
        circle(cx+r*math.cos(a), cy+r*math.sin(a), wdt/2, c)

def star(cx, cy, r, c, rot=-math.pi/2):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r*0.45
        a = rot + i*math.pi/5
        pts.append((cx+rr*math.cos(a), cy+rr*math.sin(a)))
    poly(pts, c)

def heart(cx, cy, s, c):
    circle(cx-s*0.45, cy-s*0.2, s*0.5, c); circle(cx+s*0.45, cy-s*0.2, s*0.5, c)
    poly([(cx-s*0.9, cy), (cx+s*0.9, cy), (cx, cy+s*1.1)], c)

def flower(cx, cy, r, petal, center):
    for k in range(6):
        a = k*math.pi/3
        circle(cx+r*0.75*math.cos(a), cy+r*0.75*math.sin(a), r*0.55, petal)
    circle(cx, cy, r*0.45, center)

# ---------- palette ----------
CREAM=(255,241,214); INK=(58,38,62); ORANGE=(248,138,36); ORANGE2=(255,178,64)
DARKOR=(214,92,24); BELLY=(255,226,178); PINK=(255,150,170); RED=(232,62,78)
TEAL=(28,184,178); BLUE=(66,135,245); PURPLE=(146,92,230); GREEN=(82,200,110)
YELLOW=(255,205,48); SKY=(168,226,255)

# ---------- room: wallpaper with dense pattern ----------
rect(0,0,W,700,(255,214,196),(255,186,214))
for x in range(0,W,64): rect(x,0,x+30,700,(255,226,205))
dotcols=[(255,150,170),(120,210,230),(255,205,90),(170,230,160),(200,170,255)]
for gy in range(28,700,56):
    for gx in range(28,W,56):
        c=dotcols[((gx//56)+(gy//56))%len(dotcols)]
        if (gx//56+gy//56)%3==0: star(gx,gy,11,c)
        elif (gx//56+gy//56)%3==1: circle(gx,gy,8,c)
        else: heart(gx,gy,9,c)
# floor planks
rect(0,700,W,H,(196,128,78),(160,96,58))
for y in range(700,H,44):
    rect(0,y,W,y+5,(120,72,42))
    for x in range((y//44%2)*90,W,180): rect(x,y,x+5,y+44,(120,72,42))
for _ in range(260):
    x,y=rng.randrange(W),rng.randrange(710,H-6)
    rect(x,y,x+rng.randrange(14,54),y+3,shade((196,128,78),rng.uniform(.8,1.18)))

# bunting across top
cols=[RED,YELLOW,TEAL,PURPLE,GREEN,PINK,BLUE,ORANGE]
for row,(ybase,sag) in enumerate([(8,70),(58,60)]):
    prev=None
    for i in range(17):
        x=i*64; y=ybase+sag*math.sin(math.pi*i/16)
        if prev: line(prev[0],prev[1],x,y,4,INK)
        prev=(x,y)
        if i<16:
            x2=(i+1)*64; y2=ybase+sag*math.sin(math.pi*(i+1)/16)
            poly([(x+4,y+2),(x2-4,y2+2),((x+x2)//2,max(y,y2)+52)],cols[(i+row*3)%len(cols)])
            circle((x+x2)//2,max(y,y2)+22,7,CREAM)

# window left with sun, curtains
rect(36,150,300,470,(120,80,60)); rect(52,166,284,454,SKY,(210,245,255))
circle(228,228,42,YELLOW); ring(228,228,54,6,(255,170,40))
for k in range(8):
    a=k*math.pi/4; line(228+62*math.cos(a),228+62*math.sin(a),228+82*math.cos(a),228+82*math.sin(a),7,(255,170,40))
for cx,cy,s in [(110,220,34),(150,205,28),(95,330,26),(235,350,30)]:
    ellipse(cx,cy,s*1.5,s*0.62,(255,255,255)); ellipse(cx+18,cy-14,s,s*0.55,(255,255,255))
for i in range(5):  # birds
    bx,by=90+i*42,285+(i%2)*36
    arc(bx-12,by,13,math.pi*1.15,math.pi*1.95,4,INK); arc(bx+12,by,13,math.pi*1.05,math.pi*1.85,4,INK)
rect(160,166,176,454,(120,80,60)); rect(52,300,284,316,(120,80,60))
for side,x0 in [(0,36),(1,244)]:
    for i in range(4):
        rect(x0+i*14,140,x0+i*14+13,486,shade(PINK,0.82+0.12*i) if i%2 else shade(RED,1.05))
    for gy in range(175,480,42): flower(x0+28,gy,11,YELLOW,RED)
rect(28,132,308,156,PURPLE)
for x in range(48,300,36): circle(x,144,10,YELLOW)

# posters / shelves right (shapes, no text)
rect(742,150,986,360,(255,250,235)); rect(742,150,986,360,INK) if False else None
for i in range(4): rect(742+i*2,150+i*2,986-i*2,156+i*2,INK)
# fish poster
ellipse(864,240,88,46,TEAL,BLUE); poly([(946,240),(990,196),(990,284)],PURPLE)
circle(812,226,13,(255,255,255)); circle(810,228,6,INK)
for i in range(4): arc(850+i*24,240,26,-1.1,1.1,6,YELLOW)
for bx,by in [(780,180),(820,168),(930,320),(790,320)]:
    ring(bx,by,13,4,BLUE); ring(bx+22,by-16,8,3,TEAL)
flower(782,330,16,PINK,YELLOW); flower(950,182,15,ORANGE,YELLOW)
# shelf with books, plant, jars
rect(724,392,996,412,(130,82,52))
x=736
for i in range(11):
    bw=rng.choice([22,26,30]); bh=rng.choice([74,88,100])
    rect(x,392-bh,x+bw,392,cols[i%len(cols)])
    rect(x+4,392-bh+10,x+bw-4,392-bh+18,CREAM); circle(x+bw//2,392-28,6,CREAM)
    x+=bw+5
    if x>900: break
rect(918,348,972,392,(232,110,70))
for k in range(7):
    a=-math.pi/2+(k-3)*0.38
    line(945,350,945+52*math.cos(a),350+52*math.sin(a),7,GREEN)
    ellipse(945+58*math.cos(a),350+58*math.sin(a),16,9,shade(GREEN,0.85+0.07*k))
# hanging lamp + stars right top
line(660,0,660,92,6,INK); poly([(606,150),(714,150),(684,92),(636,92)],YELLOW,(255,170,40))
circle(660,158,20,(255,240,170))
for sx,sy in [(560,120),(730,90),(620,210),(400,110)]: star(sx,sy,18,YELLOW)
# picture frames centre-left wall
for (fx,fy,fw,fh,c) in [(330,170,120,96,PURPLE),(470,150,104,128,TEAL)]:
    rect(fx,fy,fx+fw,fy+fh,CREAM); rect(fx,fy,fx+fw,fy+10,c); rect(fx,fy+fh-10,fx+fw,fy+fh,c)
    rect(fx,fy,fx+10,fy+fh,c); rect(fx+fw-10,fy,fx+fw,fy+fh,c)
heart(390,208,30,RED); flower(522,205,30,PINK,YELLOW)
for i in range(6): circle(348+i*18,248,6,cols[i])

# ---------- rug: concentric patterned ----------
for i,(rx,ry,c) in enumerate([(500,150,RED),(460,132,YELLOW),(415,114,TEAL),(365,96,PURPLE),(315,78,PINK),(260,60,(255,240,200))]):
    ellipse(512,920,rx,ry,c)
for i in range(36):
    a=i*math.pi/18
    flower(512+438*math.cos(a),920+122*math.sin(a),10,cols[i%8],CREAM)
    circle(512+340*math.cos(a+0.09),920+88*math.sin(a+0.09),7,CREAM)

# ---------- bed ----------
# headboard
rect(150,380,880,650,(146,92,230),(110,64,190))
for x in range(178,880,72):
    rect(x,398,x+40,640,shade(PURPLE,1.18)); circle(x+20,420,13,YELLOW); star(x+20,560,14,PINK)
rect(138,362,892,398,(110,64,190))
for x in range(170,890,60): circle(x,380,13,cols[(x//60)%8])
# pillows
for (cx,cy,c) in [(285,520,PINK),(745,520,TEAL),(515,500,YELLOW)]:
    ellipse(cx,cy,150,78,c,shade(c,0.82))
    for dx in range(-110,121,36):
        for dy in (-34,0,34): circle(cx+dx,cy+dy,7,CREAM)
# mattress + patchwork quilt
rect(110,610,920,880,CREAM)
patch=[RED,YELLOW,TEAL,PURPLE,GREEN,PINK,BLUE,ORANGE,(255,240,200),(120,220,200)]
for row in range(5):
    for col in range(10):
        x0,y0=110+col*81,650+row*46
        c=patch[(row*3+col*7)%len(patch)]
        rect(x0,y0,x0+81,y0+46,c,shade(c,0.86))
        rect(x0,y0,x0+81,y0+4,CREAM); rect(x0,y0,x0+4,y0+46,CREAM)
        kind=(row+col)%4
        if kind==0: flower(x0+40,y0+24,12,CREAM,c if c!=CREAM else RED)
        elif kind==1: star(x0+40,y0+24,13,CREAM)
        elif kind==2: heart(x0+40,y0+18,12,CREAM)
        else:
            circle(x0+26,y0+23,8,CREAM); circle(x0+54,y0+23,8,CREAM)
rect(110,610,920,652,(255,250,238))
for x in range(130,920,44): flower(x,631,11,PINK,YELLOW)
# bed legs / skirt fringe
for x in range(120,920,40): poly([(x,880),(x+36,880),(x+18,918)],cols[(x//40)%8])

# ---------- HUGE CAT belly-up, centre ----------
# tail curling right with stripes
for i in range(26):
    t=i/25; a=-0.4+t*2.5
    tx,ty=800+95*math.cos(a),700-120*t+30*math.sin(a*2)
    circle(tx,ty,30-8*t,ORANGE if i%4 else DARKOR)
circle(742,548,30,CREAM)
# body
ellipse(505,650,300,205,ORANGE,ORANGE2)
# side stripes
for sx in range(250,790,62):
    for sy in (540,610,700,770):
        if math.hypot((sx-505)/300,(sy-650)/205)<0.92:
            arc(sx,sy,24,0.4,2.4,11,DARKOR)
# cream belly
ellipse(505,675,190,138,BELLY,(255,240,205))
for i in range(18):
    a=i*math.pi/9
    circle(505+168*math.cos(a),675+118*math.sin(a),9,PINK)
ellipse(505,700,58,40,PINK)  # belly patch
heart(505,688,22,RED)
# hind paws up (feet toward viewer)
for (cx,cy,ang) in [(275,800,-0.5),(735,800,0.5)]:
    ellipse(cx,cy,92,66,ORANGE,ORANGE2)
    ellipse(cx,cy+6,52,36,PINK)
    for k in range(-2,3):
        circle(cx+k*34,cy-38+abs(k)*7,17,PINK); ring(cx+k*34,cy-38+abs(k)*7,17,4,DARKOR)
# front legs raised
line(330,560,238,430,64,ORANGE); line(680,560,782,438,64,ORANGE)
for sx,sy in [(292,500),(262,462),(720,502),(752,466)]:
    line(sx-24,sy,sx+24,sy-14,12,DARKOR)
# left paw waving, right paw reaching to snooze (clock at right)
circle(228,412,52,ORANGE,ORANGE2); ellipse(228,418,30,24,PINK)
for k in range(-1,2): circle(228+k*32,372,16,PINK)
# head
circle(505,418,148,ORANGE,ORANGE2)
# ears
poly([(392,330),(372,196),(486,268)],ORANGE,DARKOR)
poly([(618,330),(638,196),(524,268)],ORANGE,DARKOR)
poly([(404,308),(394,232),(458,272)],PINK); poly([(606,308),(616,232),(552,272)],PINK)
for ex,ey in [(428,262),(582,262)]:
    for k in range(3): line(ex,ey,ex+(k-1)*22,ey-34,5,(255,210,220))
# forehead stripes
for dx in (-62,-30,0,30,62): line(505+dx,282,505+dx*0.8,330,13,DARKOR)
for dx in (-120,120):
    for dy in (-18,14,46): line(505+dx,418+dy,505+dx*1.12,428+dy,11,DARKOR)
# muzzle, closed happy eyes, nose, tongue
ellipse(505,486,92,58,BELLY)
arc(438,424,40,0.15*math.pi,0.9*math.pi,13,INK)   # closed eye L (curve down)
arc(572,424,40,0.1*math.pi,0.85*math.pi,13,INK)   # closed eye R
for ex in (438,572):
    for k in range(3): line(ex-30+k*28,452,ex-38+k*28,466,6,INK)
poly([(482,462),(528,462),(505,492)],RED)
arc(505,492,34,0.05*math.pi,0.95*math.pi,9,INK)
ellipse(505,532,30,20,PINK); line(505,516,505,544,5,RED)
for side in (-1,1):
    for k in range(3):
        line(505+side*70,478+k*16,505+side*196,452+k*30,5,INK)
    circle(505+side*118,486,30,(255,170,160))  # blush
    for dx in (-14,0,14): line(505+side*118+dx,472,505+side*118+dx+8,498,4,RED)
# sleep bubbles rising
for bx,by,br in [(640,300,20),(690,238,28),(752,168,38),(820,96,26)]:
    ring(bx,by,br,6,(150,220,255)); circle(bx-br//3,by-br//3,br//4,(255,255,255))
    star(bx,by,br//2,YELLOW)

# ---------- tiny panicked alarm clock, right, on bed edge ----------
CX,CY=838,600
# legs / arms first
line(CX-52,CY+92,CX-84,CY+150,16,INK); line(CX+52,CY+92,CX+92,CY+148,16,INK)
ellipse(CX-92,CY+156,30,14,RED); ellipse(CX+100,CY+154,30,14,RED)
line(CX-96,CY+30,CX-112,CY+76,17,INK)   # arm to megaphone
line(CX+96,CY+6,CX+158,CY-84,17,INK)    # arm to cymbal
# bells
ellipse(CX-92,CY-96,54,36,YELLOW,(255,170,40)); ellipse(CX+92,CY-96,54,36,YELLOW,(255,170,40))
line(CX-40,CY-78,CX-70,CY-102,13,INK); line(CX+40,CY-78,CX+70,CY-102,13,INK)
circle(CX,CY-128,17,RED)  # snooze button
rect(CX-34,CY-122,CX+34,CY-104,RED)
# body + face
circle(CX,CY,112,RED,(200,40,60)); circle(CX,CY,92,CREAM,(255,248,228))
ring(CX,CY,92,7,INK)
for k in range(12):
    a=k*math.pi/6
    circle(CX+76*math.cos(a),CY+76*math.sin(a),9 if k%3==0 else 5,cols[k%8])
# hands pointing up-ish, panicked
line(CX,CY,CX+8,CY-62,11,INK); line(CX,CY,CX+52,CY-30,9,BLUE); circle(CX,CY,12,RED)
# panicked eyes + open mouth over face centre-low
for ex in (CX-34,CX+34):
    circle(ex,CY+22,20,(255,255,255)); ring(ex,CY+22,20,5,INK)
    circle(ex+5,CY+16,8,INK); circle(ex+8,CY+12,3,(255,255,255))
    arc(ex,CY-6,24,1.15*math.pi,1.85*math.pi,7,INK)  # raised brow
ellipse(CX,CY+62,20,15,INK); ellipse(CX,CY+68,12,7,PINK)
for dx in (-58,58): circle(CX+dx,CY+48,14,(255,170,160))
# sweat drops flying
for dx,dy in [(-128,-70),(-104,-118),(128,-66),(108,-122),(-146,-8),(148,-14)]:
    poly([(CX+dx,CY+dy-24),(CX+dx-13,CY+dy+12),(CX+dx+13,CY+dy+12)],(90,200,255))
    circle(CX+dx,CY+dy+12,13,(90,200,255))
# cat paw ON snooze button (drawn over clock top)
line(782,438,CX-6,CY-128,58,ORANGE)
for sx,sy in [(806,442),(824,452)]: line(sx-20,sy,sx+20,sy-10,11,DARKOR)
circle(CX-18,CY-140,40,ORANGE,ORANGE2); ellipse(CX-18,CY-134,24,18,PINK)
for k in range(-1,2): circle(CX-18+k*28,CY-172,14,PINK)
for r in (52,74): arc(CX+34,CY-128,r,-0.9,0.5,7,RED)

# megaphone (left of clock, aimed at cat)
poly([(724,676),(640,624),(640,730)],YELLOW,(255,170,40))
ellipse(640,677,19,55,RED); ellipse(640,677,10,36,(160,30,50))
rect(716,658,744,696,TEAL)
for r in (30,52,74): arc(618,677,r,2.55,3.75,8,RED)
# cymbals
ellipse(1006,492,16,58,YELLOW,(255,170,40)); ellipse(952,470,15,52,(255,220,90))
circle(1006,492,12,DARKOR); circle(952,470,11,DARKOR)
for r in (30,52): arc(982,430,r,3.6,5.2,6,YELLOW)
# trumpet top-right
poly([(930,300),(1010,262),(1010,338)],(255,190,60))
ellipse(1010,300,13,40,YELLOW); rect(862,288,936,312,(230,160,40))
for vx in (884,904,924): rect(vx,262,vx+12,292,RED); circle(vx+6,258,10,YELLOW)
for r in (26,46): arc(1014,300,r,-0.8,0.8,6,ORANGE)
# water bucket tipping, splash toward cat
poly([(96,560),(196,560),(178,660),(114,660)],BLUE,TEAL)
rect(90,544,202,566,TEAL); arc(146,548,52,math.pi,2*math.pi,8,INK)
ellipse(146,552,48,13,(150,225,255))
for i in range(16):
    sx=205+rng.randrange(85); sy=535+rng.randrange(85)
    circle(sx,sy,rng.choice([5,8,11]),(110,210,255))
flower(146,612,20,CREAM,YELLOW)
# coffee cup + steam, bottom left
poly([(70,820),(170,820),(156,908),(84,908)],PURPLE,BLUE)
arc(176,862,30,-1.3,1.3,13,PURPLE); ellipse(120,822,50,14,(120,72,42))
heart(120,864,18,CREAM)
for sx in (96,122,148): arc(sx,782,20,0.2,2.6,7,(200,235,255))
# yarn balls + string
for (yx,yy,yc) in [(238,918,PINK),(318,950,TEAL),(760,946,PURPLE),(856,918,GREEN)]:
    circle(yx,yy,42,yc,shade(yc,0.8))
    for k in range(-2,3):
        arc(yx,yy,abs(k)*13+10,0,math.pi,5,shade(yc,0.68))
        arc(yx,yy,abs(k)*13+10,math.pi,2*math.pi,5,CREAM)
for i in range(30):
    x=280+i*16; y=968+int(22*math.sin(i*0.7)); circle(x,y,6,PINK)
# toy mice, fish, feathers, bells scattered on quilt/floor
for (mx,my,mc) in [(180,760,GREEN),(900,800,PINK),(640,858,BLUE)]:
    ellipse(mx,my,38,24,mc); circle(mx+34,my-8,17,mc)
    circle(mx+28,my-24,10,PINK); circle(mx+44,my-10,4,INK)
    arc(mx-38,my,34,2.6,4.4,6,PINK)
for (fx,fy,fc) in [(420,884,TEAL),(590,902,ORANGE)]:
    ellipse(fx,fy,44,20,fc); poly([(fx+40,fy),(fx+72,fy-22),(fx+72,fy+22)],PURPLE)
    circle(fx-26,fy-4,6,INK)
for i in range(14):  # feathers
    fx,fy=rng.randrange(60,970),rng.randrange(430,700)
    if math.hypot(fx-505,fy-560)<210: continue
    ellipse(fx,fy,26,10,cols[i%8]); line(fx-24,fy,fx+24,fy,4,CREAM)
# musical notes (shapes)
for (nx,ny,nc) in [(560,300,RED),(620,360,PURPLE),(350,330,TEAL),(920,420,BLUE),(120,420,PURPLE)]:
    ellipse(nx,ny,17,12,nc); rect(nx+13,ny-52,nx+19,ny,nc)
    poly([(nx+13,ny-52),(nx+42,ny-40),(nx+19,ny-24)],nc)
# confetti everywhere
for i in range(420):
    x,y=rng.randrange(W),rng.randrange(H)
    if math.hypot(x-505,y-418)<165 or math.hypot(x-CX,y-CY)<125: continue
    c=cols[rng.randrange(8)]
    if i%3==0: circle(x,y,rng.choice([4,6,8]),c)
    elif i%3==1: rect(x,y,x+rng.choice([12,18]),y+5,c)
    else: star(x,y,8,c)

def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y*W*3:(y+1)*W*3]
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f: f.write(png)
    return len(png)

if __name__ == "__main__":
    try:
        n = write_png("/output/entry.png")
        print("wrote /output/entry.png", n)
    except Exception:
        n = write_png(os.path.join("output", "entry.png"))
        print("wrote output/entry.png", n)
