import numpy as np
r=np.random.default_rng(4); P=[];C=[]
def add(p,c): P.append(p); C.append(np.full(len(p),c))
def box(c,s,n,col,faces='xXyYzZ'):
    c=np.array(c,float);s=np.array(s,float);A=dict(x=s[1]*s[2],y=s[0]*s[2],z=s[0]*s[1])
    F=list(faces);w=np.array([A[f.lower()] for f in F]);k=r.choice(len(F),n,p=w/w.sum())
    u=r.uniform(-.5,.5,(n,3))
    for i,f in enumerate(F):
        a='xyz'.index(f.lower());u[k==i,a]=.5 if f.isupper() else -.5
    # pull 45% of samples to edges, where real feature points sit
    e=r.random(n)<.45;ax=r.integers(0,3,n);u[e,ax[e]]=np.sign(u[e,ax[e]])*.5
    add(c+u*s,col)
def cyl(c,rad,h,n,col,top=None):
    t=r.uniform(0,6.283,n);z=r.uniform(0,1,n);R=rad+(0 if top is None else (top-rad)*z)
    add(np.c_[c[0]+R*np.cos(t),c[1]+R*np.sin(t),c[2]+h*z],col)
# room 5 x 4 x 2.6 m, z up. colours: 0 structure 1 bed 2 desk 3 shelf 4 lamp 5 plant 6 window
g=.5
for x in np.arange(0,5.01,g): add(np.c_[np.full(34,x),r.uniform(0,4,34),np.zeros(34)],0)
for y in np.arange(0,4.01,g): add(np.c_[r.uniform(0,5,42),np.full(42,y),np.zeros(42)],0)
for a,b in(((0,4,0),(0,4,2.6)),((5,4,0),(5,4,2.6)),((0,4,2.6),(5,4,2.6)),((0,0,0),(0,0,2.6)),((0,0,2.6),(0,4,2.6))):
    t=r.random((90,1));add(np.array(a)*(1-t)+np.array(b)*t,0)
# window on back wall with cross
x0,x1,z0,z1=2.0,3.4,1.15,2.2
for a,b in(((x0,z0),(x1,z0)),((x0,z1),(x1,z1)),((x0,z0),(x0,z1)),((x1,z0),(x1,z1)),(((x0+x1)/2,z0),((x0+x1)/2,z1)),((x0,(z0+z1)/2),(x1,(z0+z1)/2))):
    t=r.random((75,1));q=np.array(a)*(1-t)+np.array(b)*t;add(np.c_[q[:,0],np.full(75,3.98),q[:,1]],6)
box((1.05,2.75,.32),(1.5,2.1,.34),720,1);box((1.05,3.72,.65),(1.5,.12,1.0),330,1);box((.7,3.3,.57),(.55,.4,.14),170,1);box((1.42,3.3,.57),(.55,.4,.14),170,1)
box((4.35,2.6,.74),(.8,1.6,.05),420,2)
for x in(4.0,4.7):
    for y in(1.86,3.34): box((x,y,.36),(.05,.05,.72),55,2)
box((4.55,2.6,1.08),(.04,.8,.46),300,6);box((4.55,2.6,.81),(.1,.1,.1),30,2);box((4.18,2.6,.775),(.18,.5,.02),110,6)
box((3.5,2.6,.45),(.46,.46,.06),170,2);box((3.29,2.6,.78),(.05,.46,.56),190,2)
for x in(3.32,3.68):
    for y in(2.42,2.78): box((x,y,.21),(.04,.04,.42),32,2)
for z in(.05,.5,.95,1.4,1.85): box((.17,.95,z),(.34,1.1,.04),105,3)
for y in(.4,1.5): box((.17,y,.95),(.34,.04,1.84),120,3)
for z in(.07,.52,.97,1.42):
    y=.45
    while y<1.42:
        w=r.uniform(.04,.09);h=r.uniform(.24,.36);box((.17,y+w/2,z+h/2),(.22,w*.9,h),17,int(r.choice([1,3,5,6])));y+=w
cyl((4.4,.65,0),.17,.03,60,4);cyl((4.4,.65,0),.02,1.45,90,4);cyl((4.4,.65,1.4),.27,.34,230,4,.15)
cyl((2.7,3.6,0),.15,.32,130,3,.19)
for k in range(17):
    a=k*2.4;L=r.uniform(.35,.6);t=r.random(26);add(np.c_[2.7+np.cos(a)*L*t*.75,3.6+np.sin(a)*L*t*.55,.32+L*1.25*t-.55*t*t*L],5)
P=np.concatenate(P)+r.normal(0,.006,(sum(map(len,P)),3));C=np.concatenate(C)
P=np.clip(P,[0,0,0],[5,4,2.7]);i=r.permutation(len(P));P=P[i];C=C[i]
D=r.normal(size=P.shape);D/=np.linalg.norm(D,axis=1,keepdims=True)
np.c_[P,D,C].astype(np.float32).tofile('room.bin');print(len(P))
