#!/usr/bin/env python3
"""Render the two labelled ClinGEO multi-agent communication animations.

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
MESSAGES = json.loads((ROOT/'source'/'clingeo-message-scenarios.json').read_text())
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
    text(d,(170,34),'MULTI-AGENT COMMUNICATION / ILLUSTRATIVE RUN',12,MUTED)
    text(d,(1552,34),'01 / AUDIT NETWORK' if kind=='audit' else '02 / CONTENT ORCHESTRATION',12,MUTED,anchor='ra')
    text(d,(46,73),'Watch the audit agents exchange work.' if kind=='audit' else 'A conversation that builds medical content.',44,WHITE,True)
    text(d,(48,141),'Tasks travel out. Evidence returns. A prioritised finding becomes the next brief.' if kind=='audit' else 'Research informs the writer. Reviewers challenge the draft. Feedback returns with context.',19,MUTED)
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
    text(d,(cx,cy+1),'AUDIT LEAD',15,WHITE,True,'mm')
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
    badge(d,(804,1026,1136,1075),'CONTENT COORDINATOR / FINDING TO BRIEF',CYAN,11)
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
        names=[['Research','agent'],['Writer','agent'],['Quality','reviewer'],['Evidence','reviewer'],['Revision','agent']][i]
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
    text(d,(898,1055),'Human editor / approval',16,GREEN,True,'lm')
    badge(d,(48,258,238,289),'ORCHESTRATOR',BLUE,12)
    badge(d,(950,822,1137,848),'COVERAGE REVIEWER',GOLD,11)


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


def topology_frame(base,kind,index,u):
    im=base.copy()
    t=index*4+u*4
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
    return im


MESSAGE_COLORS={'TASK':BLUE,'RESULT':CYAN,'FEEDBACK':GOLD,'HANDOFF':VIOLET,'HUMAN':GREEN}


def wrapped(d,p,value,width,size=16,color=MUTED,bold=False,leading=None):
    """Word wrapping by actual font width, shared by captions and event panels."""
    leading=leading or size*1.4
    lines=[]
    current=''
    for word in value.split():
        candidate=(current+' '+word).strip()
        if current and d.textlength(candidate,font=font(size,bold))/SCALE>width:
            lines.append(current);current=word
        else:current=candidate
    if current:lines.append(current)
    for i,value in enumerate(lines):text(d,(p[0],p[1]+i*leading),value,size,color,bold)
    return p[1]+len(lines)*leading


def role_point(role,kind,output=False):
    if kind=='audit':
        if role=='Audit Lead':return AUDIT_CENTER
        if role=='Content coordinator':return (970,1050)
        return AG[{'Technical agent':0,'Content agent':1,'E-E-A-T agent':2,'Local agent':3,'Competitor agent':4}[role]][0]
    if role=='Orchestrator':return (143,273)
    if role=='Human editor':return (1080,1054)
    if role=='Coverage reviewer':return (1044,835)
    if role=='Source recovery':return CG[4][2][0][0]
    i={'Research agent':0,'Writer agent':1,'Quality reviewer':2,'Evidence reviewer':3,'Revision agent':4}[role]
    return CG[i][1 if output else 0]


def exchange_panel(im,kind,n,u):
    d=ImageDraw.Draw(im)
    events=MESSAGES[kind];event=events[n];c=MESSAGE_COLORS[event['kind']]
    rect(d,(1184,209,1552,1080),'#0e1b2e','#2b3d58',15)
    text(d,(1208,232),'AGENT EXCHANGE',12,c,True)
    text(d,(1528,232),f'{n+1:02d} / {len(events):02d}',12,MUTED,anchor='ra')
    badge(d,(1208,268,1328,300),event['kind'],c,12)
    text(d,(1208,325),'FROM',11,DIM,True)
    text(d,(1208,346),event['sender'],23,WHITE,True)
    text(d,(1208,391),'TO',11,DIM,True)
    text(d,(1208,412),event['recipient'],23,WHITE,True)
    line(d,[(1208,459),(1528,459)],'#30415b')
    y=wrapped(d,(1208,481),event['payload'],320,21,c,True,29)
    y=wrapped(d,(1208,y+17),event['detail'],320,15,MUTED,False,22)
    assert y<652,(kind,n,'event text overflows',y)
    line(d,[(1208,661),(1528,661)],'#314560',2)
    line(d,[(1208,661),(1208+320*u,661)],c,3)
    text(d,(1208,684),'RECENT HANDOFFS',11,DIM,True)
    previous=events[max(0,n-2):n]
    for j,e in enumerate(previous):
        yy=709+j*46
        text(d,(1208,yy),f"{e['sender']} > {e['recipient']}",12,MUTED)
        text(d,(1208,yy+20),e['payload'],12,MESSAGE_COLORS[e['kind']])
    rect(d,(1208,820,1528,925),'#14263a','#385a72',9)
    text(d,(1225,836),'GUARDRAILS / MEDICAL CONTENT',11,CYAN,True)
    wrapped(d,(1225,863),'Structured outputs, clinic rules, source and citation checks, human approval.',285,14,MUTED,leading=21)
    rect(d,(1208,942,1528,1056),'#1b233a','#544d75',9)
    text(d,(1225,957),'EVALS / OFFLINE EXPERIMENTS',11,VIOLET,True)
    wrapped(d,(1225,983),'Versioned briefs + sources > profile comparison > critic + human labels. Acceptance, cost and latency.',285,13,MUTED,leading=19)


def communication_frame(base,kind,t):
    events=MESSAGES[kind]
    duration=len(events)*MESSAGES['seconds_per_message']
    t=t%duration
    n=int(t/MESSAGES['seconds_per_message'])
    u=(t%MESSAGES['seconds_per_message'])/MESSAGES['seconds_per_message']
    e=events[n];c=MESSAGE_COLORS[e['kind']]
    im=topology_frame(base,kind,e['family'],u)
    d=ImageDraw.Draw(im)
    source=role_point(e['sender'],kind,True)
    target=role_point(e['recipient'],kind)
    path=bezier(source,target,65 if e['kind']=='FEEDBACK' else -40)
    route(d,path,mix('#233653',c,.85),3,e['kind']=='FEEDBACK')
    travel=max(0,min(1,(u-.12)/.65))
    travel=travel*travel*(3-2*travel)
    packet(im,path,travel,c)
    for p in [source,target]:
        circle(d,*p,18+3*math.sin(u*math.tau),outline=mix('#192c44',c,.7),width=1.5)
    px,py=path[round(travel*100)]
    # The payload follows the packet, with a leader where clamping keeps it away
    # from the sidebar, input rail and footer. It remains readable at both ends.
    cx=max(308,min(888,px))
    cy=max(334,min(974,py-84))
    line(d,[(px,py),(cx,cy+70)],mix('#193047',c,.8),1.3)
    rect(d,(cx-260,cy-70,cx+260,cy+70),'#0c1a2e',c,11,1.7)
    text(d,(cx-240,cy-52),e['kind']+' / MESSAGE',14,c,True)
    text(d,(cx-240,cy-22),f"{e['sender']} > {e['recipient']}",18,WHITE,True)
    wrapped(d,(cx-240,cy+14),e['payload'],480,22,WHITE,True,29)
    exchange_panel(im,kind,n,u)
    bottom(im,kind,e['family'],u)
    # Replace the original source-map footnote with the role-playback context.
    rect(d,(35,1165,1560,1192),'#080f1d',radius=0)
    text(d,(48,1171),'ILLUSTRATIVE RUN / Role names represent orchestration stages and specialist workstreams.',12,DIM)
    text(d,(1552,1171),'Medical content / evidence / evaluation / human oversight',12,DIM,anchor='ra')
    return im.resize((W,H),Image.Resampling.LANCZOS)


def render(kind,preview=False):
    base=audit_base() if kind=='audit' else content_base()
    stem='clingeo-multi-agent-'+kind
    communication_frame(base,kind,25 if kind=='audit' else 13).save(ROOT/(stem+'.png'),optimize=True)
    if preview:return
    samples=[communication_frame(base,kind,t).resize((800,600)) for t in [1,9,21,29]]
    sheet=Image.new('RGB',(1600,1200))
    for i,s in enumerate(samples):sheet.paste(s,((i%2)*800,(i//2)*600))
    colours=sheet.quantize(colors=128,method=Image.Quantize.MEDIANCUT).getpalette()[:384]
    for accent in [CYAN,BLUE,VIOLET,GOLD,ROSE,GREEN,WHITE,MUTED]:
        for strength in np.linspace(.12,1,16):colours.extend(mix('#101d30',accent,strength))
    palette=Image.new('P',(1,1));palette.putpalette(colours)
    frames=[]
    frame_count=len(MESSAGES[kind])*MESSAGES['seconds_per_message']*10
    for i in range(frame_count):
        fr=communication_frame(base,kind,i*.1).quantize(palette=palette,dither=Image.Dither.NONE)
        frames.append(fr)
    frames[0].save(ROOT/(stem+'.gif'),save_all=True,append_images=frames[1:],duration=100,loop=0,optimize=True,disposal=1)
    print(stem,(ROOT/(stem+'.gif')).stat().st_size,'bytes',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--font',default='/System/Library/Fonts/Avenir Next.ttc')
    p.add_argument('--regular-index',type=int,default=7)
    p.add_argument('--bold-index',type=int,default=2)
    p.add_argument('--preview',action='store_true')
    args=p.parse_args()
    for kind in ['audit','content']:render(kind,args.preview)
