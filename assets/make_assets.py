"""Draws every image in the profile README. Run: python make_assets.py OUT_DIR"""
import sys, numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
F='/usr/share/fonts/opentype/inter/'
FONTS={k:TTFont(F+v) for k,v in dict(d='InterDisplay-SemiBold.otf',r='Inter-Regular.otf',m='Inter-Medium.otf',s='Inter-SemiBold.otf').items()}
def text(x,y,t,size,fill,font='r',anchor='start',track=0):
    f=FONTS[font];gs=f.getGlyphSet();cm=f.getBestCmap();k=size/f['head'].unitsPerEm
    w=sum(gs[cm[ord(c)]].width*k+track for c in t)-track
    x-= {'start':0,'middle':w/2,'end':w}[anchor]
    d=''
    for c in t:
        g=gs[cm[ord(c)]];p=SVGPathPen(gs,ntos=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.'))
        g.draw(TransformPen(p,(k,0,0,-k,x,y)));d+=p.getCommands();x+=g.width*k+track
    return f'<path fill="{fill}" d="{d}"/>'
TH={'dark':dict(ink='#e6edf3',mute='#9198a1',rule='#3d444d',warm='#e3a23c',cool='#6cb6ff',bg='#0d1117'),
    'light':dict(ink='#1f2328',mute='#59636e',rule='#d1d9e0',warm='#b8730a',cool='#0a5fbd',bg='#ffffff')}
def svg(w,h,body,label):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">{body}</svg>'

# Real Gaussian process posterior: RBF kernel, observations thin out to the right.
rng=np.random.default_rng(11)
X=np.sort(np.concatenate([rng.uniform(0,.42,34),rng.uniform(.42,.66,7),[.74]]))
fn=lambda x:.55*np.sin(7.2*x)+.28*np.sin(15*x+.6)
Y=fn(X)+rng.normal(0,.09,X.size)
K=lambda a,b:.45*np.exp(-(a[:,None]-b[None])**2/(2*.085**2))
G=np.linspace(0,1,150);A=K(X,X)+.09**2*np.eye(X.size);S=np.linalg.solve(A,K(X,G))
MU=S.T@Y;SD=np.sqrt(np.maximum(.45-np.sum(K(X,G)*S,0),0))

def posterior(n):
    """The same fit after seeing only the first n points of a random order."""
    k=np.random.default_rng(3).permutation(X.size)[:n]
    if not n: return np.zeros_like(G),np.full_like(G,.45**.5)
    A=K(X[k],X[k])+.09**2*np.eye(n);S=np.linalg.solve(A,K(X[k],G))
    return S.T@Y[k],np.sqrt(np.maximum(.45-np.sum(K(X[k],G)*S,0),0))

def title(t):
    c=TH[t]
    return svg(1000,122,text(0,58,'Hridam Biswas',64,c['ink'],'d',track=-1.4)+text(2,106,'Machine learning that knows when it does not know.',32,c['mute']),'Hridam Biswas. Machine learning that knows when it does not know.')

def play(t):
    """The button to the games."""
    c=TH[t];ink='#14110a';b=f'<rect width="1000" height="150" rx="16" fill="#e3a23c"/>'
    b+=text(40,70,'Play 5 games from my research',53,ink,'d',track=-.8)+text(41,117,'Break into a room. Spot a fake scan. Beat the machine.',30,ink)
    b+=f'<g><path d="M886 75H948M922 47L950 75L922 103" fill="none" stroke="{ink}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/><animateTransform attributeName="transform" type="translate" values="0 0;12 0;0 0;0 0" keyTimes="0;.2;.45;1" dur="2.4s" repeatCount="indefinite"/></g>'
    return svg(1000,150,b,'Play 5 games from my research. Break into a room, spot a fake scan, beat the machine.')

def hero(t):
    """The model learns while you watch: points arrive and the band closes, except where there are none."""
    c=TH[t];W,H=1000,270;ym,sc=138,62;px=G*W;py=lambda v:ym-v*sc
    order=np.random.default_rng(3).permutation(X.size);N=[0,1,3,6,12,22,X.size]
    def paths(n):
        m,s=posterior(n)
        def band(k):
            up=[f'{x:.0f},{v:.1f}' for x,v in zip(px,py(m+k*s))];lo=[f'{x:.0f},{v:.1f}' for x,v in zip(px,py(m-k*s))]
            return 'M'+'L'.join(up)+'L'+'L'.join(lo[::-1])+'Z'
        return band(1.96),band(1),'M'+'L'.join(f'{x:.0f},{v:.1f}' for x,v in zip(px,py(m)))
    P=[paths(n) for n in N];T0,STEP=.6,1.05;dur=STEP*(len(N)-1)
    b=''
    spl=';'.join(['.4 0 .1 1']*(len(N)-1));kt=';'.join(f'{i/(len(N)-1):.4f}' for i in range(len(N)))
    for i,attr in enumerate((f'fill="{c["warm"]}" opacity=".16"',f'fill="{c["warm"]}" opacity=".24"',f'fill="none" stroke="{c["warm"]}" stroke-width="3" stroke-linejoin="round"')):
        b+=f'<path d="{P[-1][i]}" {attr}><animate attributeName="d" values="{";".join(p[i] for p in P)}" keyTimes="{kt}" calcMode="spline" keySplines="{spl}" begin="0s" dur="{dur}s"/></path>'
    for stage in range(1,len(N)):
        for j,k in enumerate(order[N[stage-1]:N[stage]]):
            on=(stage-1)*STEP+.05+.35*j/max(N[stage]-N[stage-1],1)
            b+=f'<circle cx="{X[k]*W:.1f}" cy="{py(Y[k]):.1f}" r="5" fill="{c["ink"]}" stroke="{c["bg"]}" stroke-width="1.4"><animate attributeName="r" values="0;0;11;5" keyTimes="0;{on/(on+.4):.3f};{(on+.12)/(on+.4):.3f};1" dur="{on+.4:.2f}s"/></circle>'
    b+=text(0,260,'plenty of evidence',22,c['mute'])+text(999,260,'almost none, so it says so',22,c['mute'],anchor='end')
    return svg(W,H,b,'A model learns a curve from points as they arrive. Its uncertainty closes where there is data and stays wide where there is none.')

def qstar(t):
    c=TH[t];W,H=480,284;b=text(0,22,'False alarms on clean 3D scans',18,c['ink'],'s')
    b+=text(0,45,'Share of clean volumes wrongly flagged. Target: 5%',14,c['mute'])
    base,top,mx=232,72,14;Yp=lambda v:base-(base-top)*v/mx
    D=[('Liver',9.8,5.1),('Spine',12.7,4.1),('Brain',11.6,4.7)]
    for i,(n,a,q) in enumerate(D):
        cx=78+i*155
        for dx,v,col in((-28,a,c['mute']),(28,q,c['warm'])):
            b+=f'<rect x="{cx+dx-24}" y="{Yp(v):.1f}" width="48" height="{base-Yp(v):.1f}" rx="2" fill="{col}"/>'
            if dx<0: b+=text(cx+dx,Yp(v)-7,f'{v}%',14,c['ink'],'s','middle')
            else: b+=text(cx+dx,base-9,f'{v}%',14,c['bg'],'s','middle')
        b+=text(cx,base+20,n,14,c['mute'],anchor='middle')
    b+=f'<path d="M0 {Yp(5):.1f}H{W}" stroke="{c["ink"]}" stroke-width="1.3" stroke-dasharray="5 4"/>'
    b+=f'<rect x="0" y="270" width="11" height="11" rx="2" fill="{c["mute"]}"/>'+text(17,280,'before',13,c['mute'])
    b+=f'<rect x="78" y="270" width="11" height="11" rx="2" fill="{c["warm"]}"/>'+text(95,280,'with Q*',13,c['mute'])
    return svg(W,H+6,b,'False cluster rate on lesion-free volumes, before and with Q*: liver 9.8 to 5.1 percent, spine 12.7 to 4.1, brain 11.6 to 4.7, against a 5 percent target.')

def sepsis(t):
    c=TH[t];W,H=480,284;b=text(0,22,'How many patients back the answer',18,c['ink'],'s')
    b+=text(0,45,'Effective patients behind each policy estimate, log scale',14,c['mute'])
    xs=lambda v:4+(W-14)*np.log10(v)/4
    for v in(1,10,100,1000,10000):
        x=xs(v);b+=f'<path d="M{x:.1f} 222v7" stroke="{c["mute"]}"/>'+text(x if v>1 else 0,247,f'{v:,}',13,c['mute'],anchor='start' if v==1 else('end' if v==10000 else 'middle'))
    b+=f'<path d="M4 222H{W-10}" stroke="{c["rule"]}"/>'
    b+=text(4,92,'16 learned policies',15,c['ink'],'m')+f'<rect x="{xs(1):.1f}" y="102" width="{xs(17)-xs(1):.1f}" height="26" rx="2" fill="{c["mute"]}"/>'+text(xs(17)+9,121,'17 at most',15,c['ink'],'s')
    a,z=xs(1360),xs(5415)
    b+=text(4,168,'Certified deferral',15,c['ink'],'m')+f'<rect x="{a:.1f}" y="178" width="{z-a:.1f}" height="26" rx="2" fill="{c["warm"]}"/>'+text(a-9,197,'1,360 to 5,415',15,c['ink'],'s','end')
    return svg(W,H+6,b,'Effective patients behind each policy estimate: at most 17 for 16 learned policies, 1,360 to 5,415 for certified deferral.')

import json
CARD=json.load(open(__file__.replace('make_assets.py','card_data.json')))

def helios(t):
    """One question moving through the six agents, including the retry loop."""
    c=TH[t];W,H=1000,250;names=['Planner','Retriever','Executor','Writer','Critic','Verifier']
    what=['splits it up','finds evidence','runs code','answers','scores it','second model']
    xs=[84+i*166.4 for i in range(6)];y=112;b=f'<path d="M{xs[0]} {y}H{xs[-1]}" stroke="{c["rule"]}" stroke-width="3"/>'
    loop=f'M{xs[4]} {y}C{xs[4]} {y-104} {xs[3]} {y-104} {xs[3]} {y}'
    b+=f'<path d="{loop}" fill="none" stroke="{c["cool"]}" stroke-width="2.5" stroke-dasharray="6 6"/>'+text((xs[3]+xs[4])/2,22,'low score, write it again',21,c['cool'],'m','middle')
    path=f'M{xs[0]} {y}L{xs[4]} {y}C{xs[4]} {y-104} {xs[3]} {y-104} {xs[3]} {y}L{xs[5]} {y}'
    L=[4*166.4,250,2*166.4];tot=sum(L);D=7.0
    hits={0:[0],1:[166.4],2:[332.8],3:[499.2,L[0]+L[1]],4:[L[0],L[0]+L[1]+166.4],5:[tot]}
    for i,(n,w) in enumerate(zip(names,what)):
        kt=[0];kv=[0]
        for h in hits[i]:
            q=h/tot*.86
            for a,v in((q-.012,0),(q+.012,1),(q+.10,0)):
                a=min(max(a,kt[-1]+.001),.999);kt.append(a);kv.append(v)
        kt.append(1);kv.append(0)
        b+=f'<circle cx="{xs[i]}" cy="{y}" r="25" fill="{c["bg"]}" stroke="{c["ink"]}" stroke-width="3"/><circle cx="{xs[i]}" cy="{y}" r="16" fill="{c["warm"]}" opacity="0"><animate attributeName="opacity" values="{";".join(map(str,kv))}" keyTimes="{";".join(f"{k:.3f}" for k in kt)}" dur="{D}s" repeatCount="indefinite"/></circle>'
        b+=text(xs[i],y+66,n,27,c['ink'],'s','middle')+text(xs[i],y+97,what[i],21,c['mute'],anchor='middle')
    b+=f'<circle r="9" fill="{c["warm"]}"><animateMotion path="{path}" keyPoints="0;1;1" keyTimes="0;.86;1" calcMode="linear" dur="{D}s" repeatCount="indefinite"/></circle>'
    return svg(W,H,b,'A question moves through six agents in Helios: planner, retriever, executor, writer, critic and verifier. If the critic gives a low score, the answer is written again.')

def xsake(t):
    """Block masks returned by XSAKE's build_hads_profile for eight made-up attention heads."""
    c=TH[t];W,H=1000,250;b='';n=len(CARD['masks'][0]);cell=6.6;w=n*cell;gap=(W-8*w)/7
    for h,(m,s) in enumerate(zip(CARD['masks'],CARD['sparsity'])):
        x=h*(w+gap);on='';off=''
        for i,row in enumerate(m):
            for j,v in enumerate(row):
                r=f'M{x+j*cell:.1f} {44+i*cell:.1f}h5.4v5.4h-5.4z'
                if v: on+=r
                else: off+=r
        b+=text(x+w/2,28,f'head {h+1}',21,c['mute'],anchor='middle')
        b+=f'<path d="{off}" fill="{c["warm"]}"><animate attributeName="opacity" values="1;1;.13;.13;1" keyTimes="0;{.08+h*.045:.3f};{.16+h*.045:.3f};.93;1" dur="7s" repeatCount="indefinite"/><set attributeName="opacity" to=".13"/></path><path d="{on}" fill="{c["warm"]}"/>'
        b+=text(x+w/2,184,f'{round(100*(1-np.mean(m)))}%',27,c['ink'],'s','middle')
    b+=text(0,232,'focused heads skip more blocks',22,c['mute'])+text(W,232,'wide ones skip fewer',22,c['mute'],anchor='end')
    return svg(W,H,b,'Eight attention masks made by XSAKE. Heads that focus on few tokens skip most blocks, heads that look everywhere skip few.')

def iron(t):
    """The z-score engine from Iron-Sentry run on simulated prices, one trade at a time."""
    c=TH[t];W,H=1000,300;z=[v for v,_ in CARD['z']];act=[a for _,a in CARD['z']];n=len(z);x=lambda i:4+i*(W-8)/(n-1);y=lambda v:136-v*31
    b=''
    for v,l in((1.5,'open a trade'),(-1.5,'open a trade')):
        b+=f'<path d="M0 {y(v)}H{W}" stroke="{c["cool"]}" stroke-width="2" stroke-dasharray="7 6"/>'
    b+=f'<rect x="0" y="{y(.5)}" width="{W}" height="{y(-.5)-y(.5)}" fill="{c["mute"]}" opacity=".16"/>'
    b+=f'<clipPath id="i"><rect width="{W}" height="{H}"><animate attributeName="width" values="{W};{W};0;{W};{W}" keyTimes="0;.18;.181;.88;1" dur="12s" repeatCount="indefinite"/></rect></clipPath><g clip-path="url(#i)">'
    b+='<path d="M'+'L'.join(f'{x(i):.1f},{y(v):.1f}' for i,v in enumerate(z))+f'" fill="none" stroke="{c["ink"]}" stroke-width="2.6" stroke-linejoin="round"/>'
    pos=False
    for i,a in enumerate(act):
        if not pos and a.startswith('ENTER'): pos=True;b+=f'<circle cx="{x(i):.1f}" cy="{y(z[i]):.1f}" r="8" fill="{c["warm"]}" stroke="{c["bg"]}" stroke-width="2"/>'
        elif pos and a in('EXIT','STOP'): pos=False;b+=f'<circle cx="{x(i):.1f}" cy="{y(z[i]):.1f}" r="7" fill="{c["bg"]}" stroke="{c["warm"]}" stroke-width="3"/>'
    b+='</g>'
    b+=f'<circle cx="10" cy="280" r="8" fill="{c["warm"]}"/>'+text(28,288,'prices drift apart, open',22,c['mute'])+f'<circle cx="330" cy="280" r="7" fill="{c["bg"]}" stroke="{c["warm"]}" stroke-width="3"/>'+text(348,288,'back together, close',22,c['mute'])+text(W,288,'simulated prices',22,c['mute'],anchor='end')
    return svg(W,H,b,'The Iron-Sentry signal on simulated prices. It opens a trade when two related prices drift apart and closes it when they come back together.')
import os
out=sys.argv[1];os.makedirs(out,exist_ok=True)
for t in TH:
    for n,f in(('title',title),('play',play),('hero',hero),('qstar',qstar),('sepsis',sepsis),('helios',helios),('xsake',xsake),('iron-sentry',iron)): open(f'{out}/{n}-{t}.svg','w').write(f(t))
