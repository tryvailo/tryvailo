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

W, H, SCALE = 1600, 1200, 1.25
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
    if not isinstance(value, str):
        return tuple(value)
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


def glow(im, spots):
    layer=Image.new('RGB',im.size)
    d=ImageDraw.Draw(layer)
    for x,y,r,color,strength in spots:
        circle(d,x,y,r,fill=tuple(round(c*strength) for c in rgb(color)))
    layer=layer.filter(ImageFilter.GaussianBlur(16*SCALE))
    from PIL import ImageChops
    return ImageChops.add(im,layer)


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


# The hierarchy is taken from ClinGEO's implemented Agent Atlas catalog. The
# animation visualises this catalog, rather than inventing a small agent cast.
import json
DATA = json.loads((ROOT/'source'/'clingeo-workflow-map.json').read_text())
COLORS = [BLUE,VIOLET,CYAN,GOLD,ROSE]
AUDIT_CENTER = (595,645)


def polar(center,r,a):
    return (center[0]+r*math.cos(a),center[1]+r*math.sin(a))


def badge(d,box,label,color=CYAN,size=12):
    rect(d,box,'#122238',mix('#17263d',color,.42),7)
    text(d,((box[0]+box[2])/2,(box[1]+box[3])/2),label,size,color,True,'mm')


def canvas(kind):
    yy,xx=np.mgrid[0:round(H*SCALE),0:round(W*SCALE)]
    xx,yy=xx/SCALE,yy/SCALE
    a=np.exp(-((xx-610)**2/520**2+(yy-625)**2/410**2))
    b=np.exp(-((xx-1280)**2/440**2+(yy-200)**2/230**2))
    im=Image.fromarray(np.uint8(np.stack([7+8*a+4*b,13+16*a+3*b,25+29*a+13*b],axis=-1)))
    d=ImageDraw.Draw(im)
    rect(d,(1,1,W-2,H-2),None,'#2a3a53',20)
    for x in range(40,1160,24):
        for y in range(252,1050,24):
            circle(d,x,y,.65,fill='#29364c')
    text(d,(48,32),'CLINGEO',16,CYAN,True)
    text(d,(170,34),'MULTI-AGENT WORKFLOWS / IMPLEMENTATION MAP',12,MUTED)
    text(d,(1552,34),'01 / AUDIT NETWORK' if kind=='audit' else '02 / CONTENT ORCHESTRATION',12,MUTED,anchor='ra')
    text(d,(46,73),'Inside the audit network.' if kind=='audit' else 'From findings to an evidence-backed article.',46,WHITE,True)
    text(d,(48,141),'A hierarchy of specialist workstreams, check groups, tools and returning evidence.' if kind=='audit' else 'Research, generation, parallel checks, source verification and version-aware revision.',19,MUTED)
    line(d,[(48,187),(1552,187)],'#2a3b54')
    for i,label in enumerate(DATA[kind]['inputs']):
        x=48+i*277
        badge(d,(x,209,x+260,247),label,BLUE if kind=='audit' else VIOLET,14)
    return im


def bottom(im,kind,index,progress):
    d=ImageDraw.Draw(im)
    phases=DATA[kind]['catalogs']
    titles=(['TECHNICAL','CONTENT','E-E-A-T','LOCAL SIGNALS','COMPETITORS'] if kind=='audit' else
            ['RESEARCH & BRIEF','DRAFT & LINKS','MEDICAL QUALITY','EVIDENCE & CITATIONS','REVISION & REVIEW'])
    unit=1504/5
    for i,label in enumerate(titles):
        x=48+i*unit
        line(d,[(x,1116),(x+unit-12,1116)],'#2b3e59',2)
        if i==index: line(d,[(x,1116),(x+(unit-12)*progress,1116)],COLORS[i],3)
        text(d,(x,1132),f'0{i+1}  {label}',12,COLORS[i] if i==index else DIM,i==index)
    text(d,(48,1171),'CODE-DERIVED WORKFLOW MAP  /  Animated exchanges are illustrative.',12,DIM)
    text(d,(1552,1171),'Workstreams and checks are distinct from autonomous agents.',12,DIM,anchor='ra')


def insight(im,kind,index,progress):
    d=ImageDraw.Draw(im)
    family=DATA[kind]['catalogs'][index]
    color=COLORS[index]
    total=sum(len(g[1]) for g in family['groups'])
    rect(d,(1184,209,1552,1080),'#0e1b2e','#2b3d58',15)
    text(d,(1208,232),'ACTIVE WORKSTREAM',12,color,True)
    title=family['name']
    text(d,(1208,262),title,25,WHITE,True)
    text(d,(1208,307),f'{total:02d} checks & signals / 3 groups',14,MUTED)
    line(d,[(1208,347),(1528,347)],'#30415b')
    y=371
    for j,(group,checks) in enumerate(family['groups']):
        text(d,(1208,y),f'0{j+1}',12,color,True)
        text(d,(1241,y-2),group,16,WHITE,True)
        y+=34
        for k,check in enumerate(checks):
            circle(d,1213,y+10,2.4,fill=color)
            text(d,(1227,y),check,14,MUTED)
            y+=22
        y+=20
    rect(d,(1208,940,1528,1056),'#142339',mix('#182b42',color,.4),9)
    descriptions={
        'audit':[
            ('Inspect','Crawl directives, access,','metadata and technical signals.'),
            ('Map','Service coverage, site structure','and content-level gaps.'),
            ('Assess','Expertise, authorship and','medical credibility signals.'),
            ('Reconcile','Clinic profiles, reviews and','on-site local information.'),
            ('Compare','AI-response presence and','service-level competitors.')],
        'content':[
            ('Prepare','Clinic context, research inputs','and a constrained brief.'),
            ('Generate','Outline, body, links and','presentation metadata.'),
            ('Evaluate','Parallel LLM and computed checks;','score-gated revision and reruns.'),
            ('Verify','Claims against source passages,','then whole-article coverage.'),
            ('Revisit','Recover sources, revise claims','and retain version context.')],
    }
    title,*desc=descriptions[kind][index]
    text(d,(1226,955),title,18,color,True)
    for n,v in enumerate(desc):text(d,(1226,988+n*23),v,14,MUTED)


def audit_graph():
    center=AUDIT_CENTER
    graph=[]
    for i,family in enumerate(DATA['audit']['catalogs']):
        angle=-math.pi/2+i*math.tau/5
        hub=polar(center,145,angle)
        groups=[]
        for j,(heading,checks) in enumerate(family['groups']):
            ga=angle+(j-1)*.32
            gp=polar(center,260,ga)
            leaves=[]
            for k,check in enumerate(checks):
                la=ga+(k-(len(checks)-1)/2)*.043
                p=polar(center,315+(k%2)*24,la)
                leaves.append((p,check,bezier(gp,p,10),bezier(p,hub,-18)))
            groups.append((gp,heading,leaves,bezier(hub,gp,12)))
        graph.append((hub,angle,groups,bezier(center,hub,8)))
    return graph


AG=audit_graph()


def audit_labels(im):
    d=ImageDraw.Draw(im)
    for i,(hub,a,groups,_) in enumerate(AG):
        c=COLORS[i]
        circle(d,*hub,13,fill='#112339',outline=c,width=1.8)
        circle(d,*hub,5,fill=c)
        p=polar(AUDIT_CENTER,185,a)
        name=DATA['audit']['catalogs'][i]['name']
        w=d.textlength(name,font=font(18,True))/SCALE
        rect(d,(p[0]-w/2-7,p[1]-13,p[0]+w/2+7,p[1]+14),'#101e32',radius=5)
        text(d,p,name,18,WHITE,True,'mm')
        for gp,heading,leaves,_ in groups:
            circle(d,*gp,6,fill='#10233a',outline=c,width=1.3)
            for lp,label,_,_ in leaves:
                circle(d,*lp,3,fill=mix('#182d46',c,.8))
    cx,cy=AUDIT_CENTER
    circle(d,cx,cy,92,fill='#0d1c31',outline='#5c83b3',width=1.5)
    circle(d,cx,cy,83,outline='#2f4b6e')
    icon(d,cx,cy-36,'hub',BLUE,1.1)
    text(d,(cx,cy+1),'CLINIC CONTEXT',15,WHITE,True,'mm')
    text(d,(cx,cy+28),'Coordinate & reconcile',11,MUTED,anchor='mm')
    text(d,(cx,cy+49),'Findings to priorities',11,CYAN,anchor='mm')


def audit_base():
    im=canvas('audit')
    d=ImageDraw.Draw(im)
    for r in [115,215,285,365]:circle(d,*AUDIT_CENTER,r,outline='#263953')
    for a in range(0,360,4):
        line(d,[polar(AUDIT_CENTER,365,math.radians(a)),polar(AUDIT_CENTER,369,math.radians(a))],'#314562')
    for i,(hub,a,groups,entry) in enumerate(AG):
        c=COLORS[i]
        route(d,entry,mix('#152a42',c,.35),1.6)
        for gp,heading,leaves,branch in groups:
            route(d,branch,mix('#14283f',c,.32),1.4)
            for lp,label,out,back in leaves:
                route(d,out,mix('#172b43',c,.35),1.1)
                route(d,back,mix('#15253c',c,.18),.8)
        # Each domain's grouped checks can be found in the rotating detail panel.
        p=polar(AUDIT_CENTER,380,a)
        name=DATA['audit']['catalogs'][i]['name']
        count=sum(len(g[1]) for g in DATA['audit']['catalogs'][i]['groups'])
        text(d,(p[0],p[1]-9),name.upper(),13,c,True,'mm')
        text(d,(p[0],p[1]+14),f'{count} CHECKS',11,MUTED,anchor='mm')
    im=glow(im,[(AUDIT_CENTER[0],AUDIT_CENTER[1],72,BLUE,.20)]+
        [(hub[0],hub[1],25,COLORS[i],.18) for i,(hub,*_) in enumerate(AG)])
    audit_labels(im)
    d=ImageDraw.Draw(im)
    text(d,(48,1013),'HIERARCHY',11,DIM,True)
    for n,(r,label) in enumerate([(10,'Workstream'),(5,'Check group'),(3,'Check / signal')]):
        x=48+n*184
        circle(d,x+7,1051,r,fill='#17283f',outline=COLORS[n],width=1.5)
        text(d,(x+25,1040),label,13,MUTED)
    badge(d,(804,1026,1136,1075),'5 WORKSTREAMS  /  15 GROUPS  /  58 CHECKS',CYAN,11)
    return im


def content_graph():
    graph=[]
    for i,family in enumerate(DATA['content']['catalogs']):
        y=320+i*142
        hub=(254,y+20)
        gather=(1122,y+20)
        groups=[]
        for j,(heading,checks) in enumerate(family['groups']):
            gp=(365+j*235,y-29)
            leaves=[]
            for k,label in enumerate(checks):
                lp=(gp[0]+12,y+1+k*18)
                leaves.append((lp,label,bezier(gp,lp,-12),bezier(lp,gather,20)))
            groups.append((gp,heading,leaves,bezier(hub,gp,-32)))
        graph.append((hub,gather,groups))
    return graph


CG=content_graph()


def content_labels(im):
    d=ImageDraw.Draw(im)
    for i,(hub,gather,groups) in enumerate(CG):
        c=COLORS[i]
        y=hub[1]
        rect(d,(48,y-34,238,y+43),'#102035',mix('#22324b',c,.4),10)
        names=[['Research','& brief'],['Draft','& links'],['Medical','quality'],['Evidence','& citations'],['Revision','& review']][i]
        text(d,(65,y-22),f'0{i+1}',12,c,True)
        for j,name in enumerate(names):text(d,(105,y-23+j*25),name,20,WHITE,True)
        circle(d,*hub,8,fill='#13253b',outline=c,width=1.6)
        circle(d,*gather,6,fill=c)
        for gp,heading,leaves,_ in groups:
            # Text is redrawn over moving wires for every frame.
            width=d.textlength(heading,font=font(13,True))/SCALE
            rect(d,(gp[0]+7,gp[1]-12,gp[0]+width+14,gp[1]+13),'#102036',radius=4)
            text(d,(gp[0]+10,gp[1]+1),heading,13,WHITE,True,'lm')
            circle(d,*gp,4,fill=c)
            for lp,label,_,_ in leaves:
                width=d.textlength(label,font=font(12))/SCALE
                rect(d,(lp[0]+7,lp[1]-8,lp[0]+width+13,lp[1]+9),'#101e31',radius=3)
                text(d,(lp[0]+10,lp[1]),label,12,MUTED,anchor='lm')
                circle(d,*lp,2.5,fill=c)
    rect(d,(849,1030,1137,1080),'#122a2c','#5d997b',9)
    icon(d,872,1054,'human',GREEN,.6)
    text(d,(898,1055),'Human editorial approval',16,GREEN,True,'lm')


def content_base():
    im=canvas('content')
    d=ImageDraw.Draw(im)
    for i,(hub,gather,groups) in enumerate(CG):
        c=COLORS[i]
        if i:
            line(d,[(48,hub[1]-62),(1138,hub[1]-62)],'#22354e')
            route(d,bezier(CG[i-1][1],hub,-28),mix('#162940',c,.28),1.5)
        for gp,heading,leaves,branch in groups:
            route(d,branch,mix('#162940',c,.4),1.4)
            for lp,label,out,back in leaves:
                route(d,out,mix('#14273e',c,.5),1.1)
                route(d,back,mix('#16263f',c,.18),.8)
    # Feedback loops are drawn as a distinct network, beyond the forward spine.
    for i,c in [(2,CYAN),(3,GOLD),(4,ROSE)]:
        route(d,bezier(CG[i][1],CG[1][0],55+i*12),mix('#172b43',c,.28),1.4,True)
    route(d,bezier(CG[-1][1],(1080,1054),-35),'#466d5b',1.5)
    content_labels(im)
    d=ImageDraw.Draw(im)
    text(d,(48,985),'EXECUTION SPINE / REVISION & RECOVERY RETURN WORK TO THE DRAFT',11,GOLD,True)
    for i,(top,lower) in enumerate([('Outline +','research'),('Body +','SEO'),('Quality','fan-out'),('Shield +','rerun'),('Source +','coverage')]):
        x=48+i*154
        rect(d,(x,1011,x+142,1077),'#122238','#324862',7)
        text(d,(x+71,1030),top,13,COLORS[min(i,4)],True,'mm')
        text(d,(x+71,1053),lower,13,MUTED,anchor='mm')
    badge(d,(716,263,1137,287),'5 WORKSTREAMS  /  15 GROUPS  /  55 MAPPED ITEMS',VIOLET,10)
    return im


def dense_frame(base,kind,t):
    im=base.copy()
    t=t%20
    index=min(4,int(t/4))
    u=(t%4)/4
    d=ImageDraw.Draw(im)
    c=COLORS[index]
    if kind=='audit':
        hub,a,groups,entry=AG[index]
        # All visible subchecks retain their edges; the active family lights up.
        route(d,entry,mix('#16273e',c,.8),2)
        packet(im,entry,min(1,u*3),c)
        for j,(gp,heading,leaves,branch) in enumerate(groups):
            route(d,branch,mix('#14283f',c,.8),2)
            packet(im,branch,(u*1.8+j*.25)%1,c)
            for k,(lp,label,out,back) in enumerate(leaves):
                path=out if u<.6 else back
                route(d,path,mix('#152a42',c,.45),1.3)
                packet(im,path,(u*2.4+k*.17+j*.09)%1,c)
                circle(d,*lp,5,outline=mix('#15283f',c,.6))
        # Colour-coded traffic from the other domains makes simultaneous work clear.
        for i,(_,_,_,path) in enumerate(AG):
            if i!=index:packet(im,path,(t*.23+i*.21)%1,mix('#34445a',COLORS[i],.45))
        audit_labels(im)
        circle(d,*hub,20+3*math.sin(u*math.tau),outline=mix('#102238',c,.65))
    else:
        hub,gather,groups=CG[index]
        for j,(gp,heading,leaves,branch) in enumerate(groups):
            route(d,branch,mix('#14283f',c,.7),1.8)
            packet(im,branch,(u*1.8+j*.25)%1,c)
            for k,(lp,label,out,back) in enumerate(leaves):
                path=out if u<.45 else back
                route(d,path,mix('#14283f',c,.45),1.2)
                packet(im,path,(u*2+k*.19+j*.11)%1,c)
        if index:
            packet(im,bezier(CG[index-1][1],hub,-28),u,c)
        if index>=2:
            feedback=bezier(gather,CG[1][0],55+index*12)
            route(d,feedback,mix('#14283f',c,.65),2,True)
            packet(im,feedback,(u*1.5)%1,c)
        if index==4:packet(im,bezier(gather,(1080,1054),-35),u,GREEN)
        content_labels(im)
    insight(im,kind,index,u)
    bottom(im,kind,index,u)
    return im.resize((W,H),Image.Resampling.LANCZOS)


def render(kind,preview=False):
    base=audit_base() if kind=='audit' else content_base()
    stem='clingeo-multi-agent-'+kind
    dense_frame(base,kind,2 if kind=='audit' else 14).save(ROOT/(stem+'.png'),optimize=True)
    if preview:return
    samples=[dense_frame(base,kind,t).resize((800,600)) for t in [2,6,10,14]]
    sheet=Image.new('RGB',(1600,1200))
    for i,s in enumerate(samples):sheet.paste(s,((i%2)*800,(i//2)*600))
    colours=sheet.quantize(colors=128,method=Image.Quantize.MEDIANCUT).getpalette()[:384]
    for accent in [CYAN,BLUE,VIOLET,GOLD,ROSE,GREEN,WHITE,MUTED]:
        for strength in np.linspace(.12,1,16):colours.extend(mix('#101d30',accent,strength))
    palette=Image.new('P',(1,1));palette.putpalette(colours)
    frames=[]
    for i in range(250):
        fr=dense_frame(base,kind,i*.08).quantize(palette=palette,dither=Image.Dither.NONE)
        frames.append(fr)
    frames[0].save(ROOT/(stem+'.gif'),save_all=True,append_images=frames[1:],duration=80,loop=0,optimize=True,disposal=1)
    print(stem,(ROOT/(stem+'.gif')).stat().st_size,'bytes',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--font',default='/System/Library/Fonts/Avenir Next.ttc')
    p.add_argument('--regular-index',type=int,default=7)
    p.add_argument('--bold-index',type=int,default=2)
    p.add_argument('--preview',action='store_true')
    args=p.parse_args()
    for kind in ['audit','content']:render(kind,args.preview)
