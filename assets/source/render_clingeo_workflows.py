#!/usr/bin/env python3
"""Render the two illustrative ClinGEO multi-agent diagrams used in the portfolio.

Requires Python 3, Pillow and NumPy. Run from any directory. The default font is
macOS Avenir Next; pass --font PATH to another TTC/TTF (with --regular-index and
--bold-index as needed). No clinic data or live execution traces are used.
"""

import argparse
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, SCALE = 1400, 900, 1.5
CYAN = '#7de9e2'
BLUE = '#8bb9ff'
VIOLET = '#bca5ff'
GOLD = '#f4c782'
ROSE = '#ed9bbd'
GREEN = '#b2edbd'
WHITE = '#f1f5ff'
MUTED = '#a7b5cf'
DIM = '#7285a4'
ROOT = Path(__file__).resolve().parents[1]
args = None


def rgb(value):
    return tuple(bytes.fromhex(value.lstrip('#')))


def mix(a, b, t):
    return tuple(round(x * (1-t) + y * t) for x, y in zip(rgb(a), rgb(b)))


def xy(p):
    return tuple(round(v*SCALE) for v in p)


def font(size, bold=False):
    return ImageFont.truetype(args.font, round(size*SCALE),
                              index=args.bold_index if bold else args.regular_index)


def text(d, p, value, size=18, color=WHITE, bold=False, anchor='la'):
    d.text(xy(p), value, font=font(size, bold), fill=color, anchor=anchor)


def line(d, pts, color, width=1):
    d.line([xy(p) for p in pts], fill=color, width=max(1, round(width*SCALE)), joint='curve')


def circle(d, x, y, r, fill=None, outline=None, width=1):
    d.ellipse(xy((x-r,y-r,x+r,y+r)), fill=fill, outline=outline, width=max(1,round(width*SCALE)))


def rect(d, box, fill, outline=None, radius=12, width=1):
    d.rounded_rectangle(xy(box), radius=round(radius*SCALE), fill=fill,
                        outline=outline, width=max(1,round(width*SCALE)))


def bezier(a, b, bend=0):
    dx, dy = b[0]-a[0], b[1]-a[1]
    n = max(1, math.hypot(dx,dy))
    c = ((a[0]+b[0])/2-dy/n*bend, (a[1]+b[1])/2+dx/n*bend)
    return [(a[0]*(1-t)**2+2*c[0]*t*(1-t)+b[0]*t*t,
             a[1]*(1-t)**2+2*c[1]*t*(1-t)+b[1]*t*t)
            for t in np.linspace(0,1,101)]


def route(d, pts, color, width=1.2, dashed=False):
    if dashed:
        for i in range(0,len(pts)-3,7):
            line(d,pts[i:i+4],color,width)
    else:
        line(d,pts,color,width)
    p, q = pts[83], pts[86]
    angle = math.atan2(q[1]-p[1],q[0]-p[0])
    line(d,[(q[0]-7*math.cos(angle-.5),q[1]-7*math.sin(angle-.5)),q,
            (q[0]-7*math.cos(angle+.5),q[1]-7*math.sin(angle+.5))],color,width)


def icon(d, x, y, kind, color, k=1):
    def l(points):
        line(d,[(x+a*k,y+b*k) for a,b in points],color,1.7)
    if kind == 'search':
        circle(d,x-3*k,y-3*k,9*k,outline=color,width=1.7)
        l([(4,4),(13,13)])
    elif kind == 'check':
        l([(-11,0),(-3,8),(12,-9)])
    elif kind == 'code':
        l([(-5,-10),(-15,0),(-5,10)])
        l([(5,-10),(15,0),(5,10)])
    elif kind == 'pin':
        circle(d,x,y-4*k,9*k,outline=color,width=1.7)
        l([(-8,1),(0,15),(8,1)])
        circle(d,x,y-4*k,2*k,fill=color)
    elif kind == 'write':
        l([(-11,11),(-8,2),(7,-13),(14,-6),(-1,9),(-11,11)])
        l([(-7,3),(-1,9)])
    elif kind == 'human':
        circle(d,x,y-7*k,5*k,outline=color,width=1.7)
        l([(-12,12),(-11,6),(-6,2),(6,2),(11,6),(12,12)])
    elif kind == 'hub':
        for a in [-90,30,150]:
            end=(x+math.cos(math.radians(a))*17*k,y+math.sin(math.radians(a))*17*k)
            line(d,[(x,y),end],color,1.6)
            circle(d,*end,3*k,fill=color)
        circle(d,x,y,5*k,fill=color)
    else:
        for offset in [-7,0,7]:
            l([(-11,offset),(11,offset)])


def background(title, subtitle, number, topic):
    yy,xx=np.mgrid[0:round(H*SCALE),0:round(W*SCALE)]
    xx,yy=xx/SCALE,yy/SCALE
    g1=np.exp(-((xx-690)**2/440**2+(yy-450)**2/310**2))
    g2=np.exp(-((xx-1050)**2/330**2+(yy-180)**2/230**2))
    arr=np.stack([8+7*g1+6*g2,14+18*g1+2*g2,27+26*g1+14*g2],axis=-1)
    im=Image.fromarray(np.uint8(arr),'RGB')
    d=ImageDraw.Draw(im)
    rect(d,(1,1,W-2,H-2),None,'#26334b',18)
    for x in range(35,W-20,25):
        for y in range(210,700,25):
            circle(d,x,y,.65,fill='#24324a')
    text(d,(48,32),'CLINGEO',15,CYAN,True)
    text(d,(161,32),'/  MULTI-AGENT WORKFLOWS',13,MUTED)
    text(d,(W-48,32),f'{number}  /  {topic}',13,MUTED,anchor='ra')
    text(d,(46,75),title,49,WHITE,True)
    text(d,(48,146),subtitle,20,MUTED)
    line(d,[(48,197),(1352,197)],'#2a3a53')
    return im


def glow(im, spots):
    layer=Image.new('RGB',im.size)
    d=ImageDraw.Draw(layer)
    for x,y,r,color,strength in spots:
        circle(d,x,y,r,fill=tuple(round(c*strength) for c in rgb(color)))
    layer=layer.filter(ImageFilter.GaussianBlur(16*SCALE))
    from PIL import ImageChops
    return ImageChops.add(im,layer)


def node(im, x,y,label,sub,color,kind='search',radius=32,lead=False):
    d=ImageDraw.Draw(im)
    circle(d,x,y,radius+7,outline=mix('#142238',color,.18))
    circle(d,x,y,radius,fill='#101f32',outline=mix('#213047',color,.65),width=1.3)
    if lead:
        circle(d,x,y,radius-7,outline=mix('#142238',color,.25))
    icon(d,x,y,kind,color,1.1 if lead else 1)
    labely=y+radius+22
    # Opaque label backing preserves the text where an orbit passes behind it.
    tw=d.textlength(label,font=font(20,True))/SCALE
    rect(d,(x-tw/2-9,labely-9,x+tw/2+9,labely+18),'#0d192b',radius=6)
    text(d,(x,labely),label,20,WHITE,True,'mm')
    text(d,(x,labely+28),sub,15,MUTED,anchor='mm')


def artifact(im,x,y,label,sub,color,kind='layers'):
    d=ImageDraw.Draw(im)
    rect(d,(x-66,y-39,x+66,y+39),'#101d30',mix('#1d2b43',color,.45),12)
    icon(d,x,y-11,kind,color,.7)
    text(d,(x,y+17),label,15,color,True,'mm')
    text(d,(x,y+61),sub,15,MUTED,anchor='mm')


def footer(im, phases, active, progress, title, detail, color):
    d=ImageDraw.Draw(im)
    rect(d,(48,728,1352,808),'#101e31','#2b3b55',12)
    circle(d,72,756,4,fill=color)
    text(d,(88,742),title,20,WHITE,True)
    text(d,(88,775),detail,16,MUTED)
    unit=1304/len(phases)
    for i, label in enumerate(phases):
        x=48+i*unit
        line(d,[(x,835),(x+unit-12,835)],'#2b3b55',2)
        if i==active:
            line(d,[(x,835),(x+(unit-12)*progress,835)],color,2.5)
        text(d,(x,850),f'0{i+1}  {label}',13,color if i==active else DIM,i==active)


def packet(im, pts, p, color):
    """A luminous directional head with a short, fading comet trail."""
    d=ImageDraw.Draw(im)
    end=max(1,min(100,int(p*100)))
    for j in range(max(0,end-27),end):
        strength=(j-(end-27))/27
        line(d,pts[j:j+2],mix('#17273e',color,strength*.85),1+strength*3)
    x,y=pts[end]
    circle(d,x,y,10,outline=mix('#1b3046',color,.23))
    circle(d,x,y,7,outline=mix('#1b3046',color,.55))
    circle(d,x,y,4,fill=color)
    circle(d,x,y,1.8,fill=WHITE)


AUDIT_NODES=[
    (700,260,'Technical','Crawl & index',BLUE,'code'),
    (928,422,'Content','Coverage & quality',VIOLET,'write'),
    (842,605,'Medical trust','Expertise & evidence',CYAN,'check'),
    (558,605,'Local signals','Profiles & presence',GOLD,'pin'),
    (472,422,'AI visibility','Competitor signals',ROSE,'search'),
]
AUDIT_PHASES=['SHARED CONTEXT','PARALLEL DELEGATION','EVIDENCE RETURNS','PRIORITISED HANDOFF']
AUDIT_STATUS=[
    ('One context connects the network','Clinic profile, site signals and saved AI responses inform the audit.',BLUE),
    ('Specialists receive focused tasks','Technical, content, medical trust, local and competitor checks run in parallel.',VIOLET),
    ('Evidence travels back to the lead','Each specialist returns structured findings with supporting context.',CYAN),
    ('Findings become the next action','Priorities carry the selected content opportunity into the Content Hub.',GOLD),
]


def audit_base():
    im=background('Intelligence, in concert.',
        'One clinic context. Five specialists. An evidence-led handoff.', '01','AUDIT INTELLIGENCE')
    d=ImageDraw.Draw(im)
    for r in [128,205,246]:
        circle(d,700,460,r,outline='#253750' if r==205 else '#1d2d45')
    for a in range(0,360,6):
        r=246
        p=[(700+math.cos(math.radians(a))*v,460+math.sin(math.radians(a))*v) for v in [r,r+3]]
        line(d,p,'#30415a')
    for x,y,_,_,c,_ in AUDIT_NODES:
        route(d,bezier((700,460),(x,y)),mix('#17273d',c,.32))
    route(d,bezier((217,460),(640,460),-55),'#3a5373',dashed=True)
    route(d,bezier((760,460),(1183,460),-55),'#476264',dashed=True)
    im=glow(im,[(700,460,62,BLUE,.30)]+[(x,y,22,c,.18) for x,y,_,_,c,_ in AUDIT_NODES])
    node(im,700,460,'Audit Lead','Shared clinic context',BLUE,'hub',56,True)
    for x,y,label,sub,c,kind in AUDIT_NODES:
        node(im,x,y,label,sub,c,kind)
    artifact(im,150,460,'SITE SIGNALS','Clinic · pages · AI',BLUE)
    artifact(im,1250,460,'PRIORITIES','Finding to brief',GOLD)
    d=ImageDraw.Draw(im)
    text(d,(150,392),'CONTEXT IN',12,BLUE,True,'mm')
    text(d,(1250,392),'ACTION OUT',12,GOLD,True,'mm')
    return im


CONTENT_NODES=[
    (330,480,'Editorial Lead','Context & brief',BLUE,'hub',42,True),
    (530,313,'Site Research','Clinic context',BLUE,'search',30,False),
    (530,616,'Evidence Research','Source passages',CYAN,'search',30,False),
    (744,480,'Medical Writer','Draft & revisions',VIOLET,'write',44,True),
    (962,313,'Clinical Quality','Accuracy & attribution',CYAN,'check',30,False),
    (962,616,'Source Critic','Claims & citations',GOLD,'search',30,False),
    (1255,480,'Clinic Reviewer','Human review',GREEN,'human',38,True),
]
CONTENT_PHASES=['RESEARCH TOGETHER','BRIEF TO DRAFT','CHECK & REVISE','HUMAN REVIEW']
CONTENT_STATUS=[
    ('Research branches, context stays connected','Site and evidence agents return the material needed for a focused brief.',BLUE),
    ('A brief becomes a grounded draft','The writer receives the scope, clinic context and source requirements.',VIOLET),
    ('Feedback makes the return journey','Quality checks and source criticism return notes; the writer revises the draft.',GOLD),
    ('The handoff ends with a person','The clinic reviewer receives the revised article, citations and review notes.',GREEN),
]


def content_paths():
    return [
        (bezier((140,480),(330,480)),GOLD),
        (bezier((330,480),(530,313),-30),BLUE),
        (bezier((330,480),(530,616),30),CYAN),
        (bezier((530,313),(330,480),-25),BLUE),
        (bezier((530,616),(330,480),25),CYAN),
        (bezier((330,480),(744,480)),VIOLET),
        (bezier((744,480),(962,313),-27),CYAN),
        (bezier((744,480),(962,616),27),GOLD),
        (bezier((962,313),(744,480),-30),CYAN),
        (bezier((962,616),(744,480),30),GOLD),
        (bezier((744,480),(1255,480),-12),GREEN),
    ]


def content_base():
    im=background('Evidence moves. Quality compounds.',
        'Research, writing and critique exchange work. A person makes the final editorial decision.',
        '02','CONTENT OPERATIONS')
    d=ImageDraw.Draw(im)
    # Flow lanes and a loop explicitly distinguish parallel work from feedback.
    for x,label in [(74,'FINDING'),(275,'ORCHESTRATE'),(642,'CREATE'),(883,'REVIEW'),(1170,'HUMAN')]:
        text(d,(x,220),label,12,DIM,True)
    for pts,c in content_paths():
        route(d,pts,mix('#142137',c,.25))
    im=glow(im,[(x,y,r*.7,c,.22) for x,y,_,_,c,_,r,_ in CONTENT_NODES])
    content_foreground(im)
    d=ImageDraw.Draw(im)
    text(d,(1084,650),'REVISION LOOP',12,GOLD,True,'mm')
    line(d,[(1050,620),(1076,635)],mix('#142137',GOLD,.5))
    return im


def content_foreground(im):
    for item in CONTENT_NODES:
        node(im,*item)
    artifact(im,110,480,'AUDIT FINDING','Opportunity',GOLD)
    d=ImageDraw.Draw(im)
    rect(d,(494,457,580,502),'#17223c','#5a527b',8)
    text(d,(537,479),'BRIEF',13,VIOLET,True,'mm')
    rect(d,(1054,457,1158,502),'#142a2b','#3f6960',8)
    text(d,(1106,479),'DRAFT +',12,GREEN,True,'mm')
    text(d,(1106,494),'EVIDENCE',10,GREEN,anchor='mm')


def frame(base,kind,t):
    im=base.copy()
    duration=16
    t=t%duration
    phase=int(t//4)
    u=(t%4)/4
    d=ImageDraw.Draw(im)
    if kind=='audit':
        for i,(x,y,_,_,c,_) in enumerate(AUDIT_NODES):
            a=t*.20+i*math.tau/5
            xx,yy=700+246*math.cos(a),460+246*math.sin(a)
            circle(d,xx,yy,2,fill=mix('#16253a',c,.6))
            if phase in [1,2]:
                pts=bezier((700,460),(x,y)) if phase==1 else bezier((x,y),(700,460))
                route(d,pts,mix('#142238',c,.46),1.8)
                packet(im,pts,(u*1.8+i*.19)%1,c)
                circle(d,x,y,39+4*math.sin(u*math.tau+i),outline=mix('#142238',c,.45))
        if phase==0:
            packet(im,bezier((217,460),(640,460),-55),u,BLUE)
        elif phase==3:
            packet(im,bezier((760,460),(1183,460),-55),u,GOLD)
        # Continuously breathing central halo adds motion without moving labels.
        circle(d,700,460,66+4*math.sin(t*math.pi/2),outline=mix('#182940',BLUE,.33))
        node(im,700,460,'Audit Lead','Shared clinic context',BLUE,'hub',56,True)
        for x,y,label,sub,c,kind in AUDIT_NODES:
            node(im,x,y,label,sub,c,kind)
        footer(im,AUDIT_PHASES,phase,u,*AUDIT_STATUS[phase])
    else:
        paths=content_paths()
        indices=[[0,1,2,3,4],[5],[6,7,8,9],[10]][phase]
        for j,i in enumerate(indices):
            pts,c=paths[i]
            route(d,pts,mix('#142238',c,.42),1.6)
            packet(im,pts,(u*1.3+j*.23)%1,c)
        active=[1,3,5,6][phase]
        x,y,_,_,c,_,r,_=CONTENT_NODES[active]
        circle(d,x,y,r+9+4*math.sin(t*math.pi/2),outline=mix('#142238',c,.5))
        content_foreground(im)
        footer(im,CONTENT_PHASES,phase,u,*CONTENT_STATUS[phase])
    return im.resize((W,H),Image.Resampling.LANCZOS)


def render(kind,preview=False):
    base=audit_base() if kind=='audit' else content_base()
    stem='clingeo-multi-agent-'+kind
    poster=frame(base,kind,6 if kind=='audit' else 9.6)
    poster.save(ROOT/(stem+'.png'),optimize=True)
    if preview:
        return
    # One fixed palette prevents quantisation flicker on the dark background.
    samples=[frame(base,kind,t).resize((700,450)) for t in [0,4.8,9.6,13.6]]
    sheet=Image.new('RGB',(1400,900))
    for i,s in enumerate(samples): sheet.paste(s,((i%2)*700,(i//2)*450))
    # Reserve half the palette for accent ramps. Area-weighted quantisation alone
    # spends almost every slot on the large dark gradient and erases fine colours.
    colours=sheet.quantize(colors=128,method=Image.Quantize.MEDIANCUT).getpalette()[:384]
    for accent in [CYAN,BLUE,VIOLET,GOLD,ROSE,GREEN,WHITE,MUTED]:
        for strength in np.linspace(.12,1,16):
            colours.extend(mix('#101d30',accent,strength))
    palette=Image.new('P',(1,1))
    palette.putpalette(colours)
    frames=[]
    # 12.5 fps is represented exactly by GIF's 10 ms time units.
    for i in range(200):
        fr=frame(base,kind,i*.08).quantize(palette=palette,dither=Image.Dither.NONE)
        frames.append(fr)
    frames[0].save(ROOT/(stem+'.gif'),save_all=True,append_images=frames[1:],
                   duration=80,loop=0,optimize=True,disposal=1)
    print(stem, (ROOT/(stem+'.gif')).stat().st_size, 'bytes',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--font',default='/System/Library/Fonts/Avenir Next.ttc')
    p.add_argument('--regular-index',type=int,default=7)
    p.add_argument('--bold-index',type=int,default=2)
    p.add_argument('--preview',action='store_true')
    args=p.parse_args()
    for kind in ['audit','content']:
        render(kind,args.preview)
