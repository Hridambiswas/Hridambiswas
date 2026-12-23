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

def hero(t):
    c=TH[t];W,H=1000,330;x0,x1,ym,sc=0,1000,226,52
    px=x0+G*(x1-x0);py=lambda v:ym-v*sc
    def band(m):
        up=[f'{a:.1f},{b:.1f}' for a,b in zip(px,py(MU+m*SD))];lo=[f'{a:.1f},{b:.1f}' for a,b in zip(px,py(MU-m*SD))]
        return 'M'+'L'.join(up)+'L'+'L'.join(lo[::-1])+'Z'
    b=text(0,52,'Hridam Biswas',50,c['ink'],'d',track=-1)
    b+=text(1,88,'Machine learning that knows when it does not know.',21,c['mute'])
    b+=f'<clipPath id="r"><rect x="0" y="0" height="{H}" width="{W}"><animate attributeName="width" from="0" to="{W}" dur="2.2s" calcMode="spline" keyTimes="0;1" keySplines=".3 0 .2 1" fill="freeze"/></rect></clipPath><g clip-path="url(#r)">'
    b+=f'<path d="{band(1.96)}" fill="{c["warm"]}" opacity=".16"/><path d="{band(1)}" fill="{c["warm"]}" opacity=".24"/>'
    b+='<path d="M'+'L'.join(f'{a:.1f},{v:.1f}' for a,v in zip(px,py(MU)))+f'" fill="none" stroke="{c["warm"]}" stroke-width="2.6" stroke-linejoin="round"/>'
    for a,v in zip(X,Y): b+=f'<circle cx="{x0+a*(x1-x0):.1f}" cy="{py(v):.1f}" r="4" fill="{c["ink"]}" stroke="{c["bg"]}" stroke-width="1.2"/>'
    b+='</g>'
    b+=text(1,322,'plenty of evidence',15,c['mute'])+text(999,322,'almost none, so the band opens up',15,c['mute'],anchor='end')
    return svg(W,H,b,'Hridam Biswas. Machine learning that knows when it does not know. A Gaussian process fit whose uncertainty band widens where data runs out.')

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
import os
out=sys.argv[1];os.makedirs(out,exist_ok=True)
for t in TH:
    for n,f in(('hero',hero),('qstar',qstar),('sepsis',sepsis)): open(f'{out}/{n}-{t}.svg','w').write(f(t))
