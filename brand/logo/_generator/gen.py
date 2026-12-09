import math, os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
FD='/tmp/fonts/'
class F:
    def __init__(s,p):
        s.f=TTFont(p); s.gs=s.f.getGlyphSet(); s.cmap=s.f.getBestCmap()
        s.upm=s.f['head'].unitsPerEm; s.hm=s.f['hmtx']; s.xh=s.f['OS/2'].sxHeight/s.upm; s.cap=s.f['OS/2'].sCapHeight/s.upm
    def adv(s,ch,size): return s.hm[s.cmap[ord(ch)]][0]*size/s.upm
    def width(s,t,size,track=0): return sum(s.adv(c,size) for c in t)+track*(len(t)-1)
    def path(s,t,size,x=0,y=0,track=0,flip=False):
        sc=size/s.upm; pen=SVGPathPen(s.gs); cx=0
        for c in t:
            g=s.cmap[ord(c)]
            s.gs[g].draw(TransformPen(pen,(sc,0,0,(sc if flip else -sc),x+cx,y)))
            cx+=s.hm[g][0]*sc+track
        return pen.getCommands()
    def text(s,t,size,x,y,fill,anchor='start',track=0,flip=False):
        w=s.width(t,size,track)
        if anchor=='middle': x-=w/2
        elif anchor=='end': x-=w
        return f'<path fill="{fill}" d="{s.path(t,size,x,y,track,flip)}"/>'
IS=F(FD+'InstrumentSerifnormal-400.ttf'); ISI=F(FD+'InstrumentSerifitalic-400.ttf')
FR=F(FD+'Frauncesnormal-600.ttf'); SG7=F(FD+'SpaceGrotesknormal-700.ttf'); SG5=F(FD+'SpaceGrotesknormal-500.ttf')

ROAST=[('115','#DCA564'),('105','#C48248'),('95','#A5582A'),('85','#8A3E1C'),('75','#64260C'),('65','#3C1204'),('P+','#0A0A0A')]
RC=[c for _,c in ROAST]
SKY='#BFDDF1'; MILK='#F6F3EE'; INK='#1A120A'; CREAM='#F7EAD6'

def circ(x,y,r,f): return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{f}"/>'

# Each logo: fn(ink, cols) -> (inner, (vx,vy,vw,vh)); full + mark
def A_full(ink,cols):
    R=120;r=21;o=[]
    for i in range(7):
        a=math.pi-(i*math.pi/6)
        o.append(circ(R*math.cos(a),-R*math.sin(a),r,cols[i]))
    o.append(IS.text('suroast',96,0,92,ink,'middle'))
    return ''.join(o),(-170,-170,340,290)
def A_mark(ink,cols):
    R=120;r=24;o=[]
    for i in range(7):
        a=math.pi-(i*math.pi/6); o.append(circ(R*math.cos(a),-R*math.sin(a),r,cols[i]))
    return ''.join(o),(-150,-160,300,200)

def _horizon(ink,cols,R=110,uid='h'):
    band=R/7; o=[f'<clipPath id="{uid}"><circle cx="0" cy="0" r="{R}"/></clipPath><g clip-path="url(#{uid})">']
    for i in range(7):
        y=-R+i*band; o.append(f'<rect x="{-R}" y="{y:.2f}" width="{2*R}" height="{band+0.6:.2f}" fill="{cols[i]}"/>')
    o.append('</g>'); o.append(f'<rect x="{-R-40}" y="0" width="{2*R+80}" height="5" fill="{ink}"/>')
    return ''.join(o)
def B_full(ink,cols):
    return _horizon(ink,cols,uid='hb'+str(abs(hash(ink+cols[0]))%9999))+IS.text('suroast',92,0,96,ink,'middle'),(-175,-130,350,250)
def B_mark(ink,cols):
    return _horizon(ink,cols,uid='hm'+str(abs(hash(ink+cols[0]))%9999)),(-160,-130,320,150)

def C_full(ink,cols,acc=None):
    acc=acc or cols[3]; size=150; xh=FR.xh*size; o=[]; x=0
    for ch in 'suroast':
        if ch=='o':
            w=FR.adv('o',size); o.append(circ(x+w/2,-xh/2,xh/2+1.5,acc)); x+=w
        else:
            o.append(FR.text(ch,size,x,0,ink)); x+=FR.adv(ch,size)
    return ''.join(o),(-10,-130,x+20,170)
def C_mark(ink,cols,acc=None):
    acc=acc or cols[3]; size=150; xh=FR.xh*size; w=FR.adv('s',size)
    return FR.text('s',size,0,0,ink)+circ(w+xh/2+4,-xh/2,xh/2+1.5,acc),(-14,-115,w+xh+36,130)

def D_mark(ink,cols,fill=SKY,txt=None):
    txt=txt or ink; o=[circ(0,0,110,fill)]
    for i in range(7):
        a=math.radians(-165+i*25); o.append(circ(138*math.cos(a),138*math.sin(a),10,cols[i]))
    o.append(ISI.text('sur',128,-4,30,txt,'middle'))
    return ''.join(o),(-160,-160,320,280)
def D_full(ink,cols,fill=SKY,txt=None):
    m,_=D_mark(ink,cols,fill,txt)
    return m+SG5.text('SUROAST · PRAHA',22,0,152,ink,'middle',track=4),(-160,-160,320,330)

def E_full(ink,cols):
    size=170; w=IS.width('sur',size); o=[IS.text('sur',size,-w/2,0,ink)]
    o.append(f'<rect x="{-w/2-20}" y="6" width="{w+40}" height="3" fill="{ink}"/>')
    # reflection: flipped, cut into ripples, roast colours
    for i in range(7):
        y0=14+i*13; h=13-1.5-i*1.2
        cid='e%d%d'%(i,abs(hash(ink+cols[0]))%9999)
        o.append(f'<clipPath id="{cid}"><rect x="{-w}" y="{y0}" width="{2*w}" height="{max(h,1.5):.1f}"/></clipPath>')
        o.append(f'<g clip-path="url(#{cid})">'+IS.text('sur',size,-w/2+(i%2)*2-1,12,cols[i],flip=True)+'</g>')
    o.append(SG5.text('sur · real',20,0,128,ink,'middle',track=3))
    return ''.join(o),(-w/2-30,-140,w+60,280)
def E_mark(ink,cols):
    inner,vb=E_full(ink,cols); inner=inner.rsplit('<path',1)[0]
    return inner,(vb[0],-140,vb[2],245)

def _eclipse(cols,r=80,sun=None):
    sun=sun or cols[0]
    return circ(0,0,r,sun)+circ(r*0.42,-r*0.12,r*0.94,cols[6])
def F_full(ink,cols):
    t=SG5.text('suroast',84,138,28,ink,track=1)
    return _eclipse(cols)+t,(-95,-95,138+SG5.width('suroast',84,1)+110,190)
def F_mark(ink,cols): return _eclipse(cols),(-95,-95,190,190)

def G_mark(ink,cols,box=SKY,txt=None):
    txt=txt or ink; o=[f'<rect x="0" y="0" width="240" height="240" fill="{box}"/>']
    o.append(SG7.text('SUR',104,120,128,txt,'middle',track=-2))
    for i in range(7): o.append(circ(36+i*28,180,10.5,cols[i]))
    return ''.join(o),(0,0,240,240)
def G_full(ink,cols,box=SKY,txt=None):
    m,_=G_mark(ink,cols,box,txt)
    t=SG5.text('suroast',30,268,96,ink,track=2)+SG5.text('coffee roasters',30,268,138,ink,track=2)+SG5.text('praha',30,268,180,ink,track=2)
    return m+t,(0,0,268+SG5.width('coffee roasters',30,2)+6,240)

def _flower(cols,R=74,r=31,rc=36):
    order=[0,1,2,4,5,6]; o=[circ(0,0,rc,cols[3])]
    for k,i in enumerate(order):
        a=math.radians(-90+k*60); o.append(circ(R*math.cos(a),R*math.sin(a),r,cols[i]))
    return ''.join(o)
def H_full(ink,cols):
    return _flower(cols)+IS.text('suroast',104,128,32,ink),(-112,-112,128+IS.width('suroast',104)+124,224)
def H_mark(ink,cols): return _flower(cols),(-112,-112,224,224)

LOGOS=[
 ('A','Семь солнц','7 кругов-обжарок встают дугой, как солнце от рассвета до заката. Прямой потомок нынешнего знака из 7 точек.',A_full,A_mark,'0'),
 ('B','Горизонт','Солнце садится за линию горизонта (или в чашку) и по полосам темнеет от 115 до Process+. Шкала читается как код, как у Сэвилла.',B_full,B_mark,'1'),
 ('C','Цветная «o»','Буква o в слове — это круг обжарки. На каждой пачке он своего цвета: логотип сам говорит, какая это обжарка.',C_full,C_mark,'2'),
 ('D','Солнце-печать','Голубое солнце с «sur» внутри и 7 лучами-обжарками. Работает как штамп, наклейка, значок на стакане.',D_full,D_mark,'3'),
 ('E','Сюр / реал','«sur» отражается в кофе вверх ногами и рябит цветами обжарки. Тихая пасхалка про surreal и перевёрнутую пачку.',E_full,E_mark,'4'),
 ('F','Затмение','Process+ закрывает солнце, остаётся тонкий светлый серп. Можно менять серп под каждую обжарку, связь с линией Eclipse.',F_full,F_mark,'5'),
 ('G','Голубой квадрат','Плотный голубой блок «SUR» как у Uniqlo, под ним 7 точек-шкала. Самый «фабричный» и читаемый с полки и в 16 px.',G_full,G_mark,'6'),
 ('H','Цветок из семи','Центр 85 и шесть обжарок вокруг: солнце или цветок из 7 кругов. Знак собран, а не рассыпан, и хорошо держит маленький размер.',H_full,H_mark,'3'),
]

def svgdoc(inner,vb,bg=None,pad=0.08,w=None):
    x,y,W,H=vb; px=W*pad; py=H*pad
    x-=px;y-=py;W+=2*px;H+=2*py
    b=f'<rect x="{x}" y="{y}" width="{W}" height="{H}" fill="{bg}"/>' if bg else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:.1f} {y:.1f} {W:.1f} {H:.1f}" width="{W*4:.0f}" height="{H*4:.0f}">{b}{inner}</svg>'

def nest(inner,vb,x,y,w,h):
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{vb[0]:.1f} {vb[1]:.1f} {vb[2]:.1f} {vb[3]:.1f}" preserveAspectRatio="xMidYMid meet" overflow="visible">{inner}</svg>'

OUT='/mnt/project-files/brand/logo/'
os.makedirs(OUT+'svg',exist_ok=True)
files=[]
for k,name,desc,full,mark,_ in LOGOS:
    for tag,fn in (('full',full),('mark',mark)):
        inner,vb=fn(INK,RC)
        p=f'{OUT}svg/{k}_{tag}.svg'; open(p,'w').write(svgdoc(inner,vb)); files.append(p)
    inner,vb=full(INK,RC); open(f'{OUT}svg/{k}_full_on_sky.svg','w').write(svgdoc(inner,vb,SKY))

# ---------- board ----------
W=2000; RH=430; TOP=230
o=[f'<rect width="{W}" height="{TOP+RH*len(LOGOS)+80}" fill="#FBFAF7"/>']
o.append(f'<text x="60" y="100" font-family="Inter" font-weight="600" font-size="52" fill="{INK}">SUR — варианты логотипа</text>')
o.append(f'<text x="60" y="150" font-family="Inter" font-size="24" fill="#6b625a">8 направлений · на молочном и голубом фоне, на пачке 200 г, на стакане, в малом размере</text>')
for i,c in enumerate(RC):
    o.append(circ(1460+i*68,118,24,c)); o.append(f'<text x="{1460+i*68}" y="172" text-anchor="middle" font-family="Inter" font-size="16" fill="#6b625a">{ROAST[i][0]}</text>')
o.append(f'<rect x="1440" y="190" width="460" height="10" fill="{SKY}"/>')
def light(c): return c in ('#DCA564','#C48248')
for n,(k,name,desc,full,mark,ri) in enumerate(LOGOS):
    y=TOP+n*RH
    o.append(f'<rect x="40" y="{y}" width="{W-80}" height="1" fill="#e4dfd6"/>')
    o.append(f'<text x="60" y="{y+48}" font-family="Inter" font-weight="700" font-size="30" fill="{INK}">{k}. {name}</text>')
    o.append(f'<text x="{60+len(name)*17+90}" y="{y+48}" font-family="Inter" font-size="20" fill="#6b625a">{desc}</text>')
    cy=y+75; ch=320
    # col1 milk
    o.append(f'<rect x="60" y="{cy}" width="560" height="{ch}" rx="14" fill="{MILK}"/>')
    inner,vb=full(INK,RC); o.append(nest(inner,vb,110,cy+50,460,ch-100))
    # col2 sky
    o.append(f'<rect x="640" y="{cy}" width="420" height="{ch}" rx="14" fill="{SKY}"/>')
    if k=='D': inner,vb=full(INK,RC,fill=MILK)
    elif k=='G': inner,vb=full(INK,RC,box=INK,txt=SKY)
    else: inner,vb=full(INK,RC)
    o.append(nest(inner,vb,680,cy+60,340,ch-120))
    # col3 pack
    rn,rc=ROAST[int(ri)] if k!='H' else ROAST[6]
    if k=='G': rn,rc=ROAST[6]
    ink=INK if light(rc) else CREAM
    px,pw,ph=1090,170,ch; o.append(f'<rect x="{px}" y="{cy}" width="{pw}" height="{ph}" rx="8" fill="{rc}"/>')
    o.append(f'<rect x="{px+12}" y="{cy+22}" width="{pw-24}" height="2" fill="{ink}" opacity=".35"/>')
    mono=[ink]*7
    if k=='C': inner,vb=full(ink,RC,acc=SKY)
    elif k=='D': inner,vb=mark(ink,mono,fill=SKY,txt=INK)
    elif k=='G': inner,vb=mark(ink,RC,box=SKY,txt=INK)
    elif k=='F': inner,vb=full(ink,[SKY]+RC[1:6]+['#1f1f1f'])
    else: inner,vb=full(ink,mono if k!='E' else [SKY]*7)
    o.append(nest(inner,vb,px+22,cy+40,pw-44,80 if k not in 'DG' else 90))
    o.append(f'<text x="{px+14}" y="{cy+ph-22}" font-family="Space Grotesk" font-weight="700" font-size="{84 if rn!="P+" else 78}" fill="{ink}" letter-spacing="-3">{rn}</text>')
    o.append(f'<text x="{px+16}" y="{cy+ph-118}" font-family="Inter" font-size="12" fill="{ink}" opacity=".8">200 g · espresso &amp; filter</text>')
    # col4 cup
    cx0=1290; top=cy+40
    o.append(f'<path d="M{cx0} {top+40} L{cx0+170} {top+40} L{cx0+152} {top+270} L{cx0+18} {top+270} Z" fill="{SKY}"/>')
    o.append(f'<rect x="{cx0-8}" y="{top+18}" width="186" height="24" rx="6" fill="#fff" stroke="#d9d3c9"/>')
    o.append(f'<rect x="{cx0+10}" y="{top+6}" width="150" height="14" rx="5" fill="#fff" stroke="#d9d3c9"/>')
    if k=='D': inner,vb=mark(INK,RC,fill=MILK)
    elif k=='G': inner,vb=mark(INK,RC,box=INK,txt=SKY)
    else: inner,vb=mark(INK,RC)
    o.append(nest(inner,vb,cx0+40,top+105,90,90))
    # col5 small sizes
    sx=1510
    o.append(f'<rect x="{sx}" y="{cy}" width="430" height="{ch}" rx="14" fill="#fff" stroke="#e4dfd6"/>')
    if k=='G': inner,vb=mark(INK,RC)
    elif k=='D': inner,vb=mark(INK,RC)
    else: inner,vb=mark(INK,RC)
    o.append(f'<rect x="{sx+30}" y="{cy+40}" width="150" height="150" rx="34" fill="{MILK if k!="G" else SKY}"/>')
    o.append(nest(inner,vb,sx+52,cy+62,106,106) if k!='G' else nest(inner,vb,sx+30,cy+40,150,150))
    for j,s in enumerate((64,32,16)):
        xx=sx+215+j*80; o.append(nest(inner,vb,xx,cy+115-s/2,s,s))
        o.append(f'<text x="{xx+s/2}" y="{cy+200}" text-anchor="middle" font-family="Inter" font-size="14" fill="#8a8178">{s}px</text>')
    o.append(f'<text x="{sx+105}" y="{cy+222}" text-anchor="middle" font-family="Inter" font-size="14" fill="#8a8178">иконка</text>')
    # one-line wordmark tiny
    inner,vb=full(INK,RC); o.append(nest(inner,vb,sx+30,cy+250,200,48))
    o.append(f'<text x="{sx+250}" y="{cy+280}" font-family="Inter" font-size="14" fill="#8a8178">подпись в 48 px</text>')
H=TOP+RH*len(LOGOS)+60
board=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'+''.join(o)+'</svg>'
open(OUT+'SUR_logo_board.svg','w').write(board)
print('ok',len(files))
