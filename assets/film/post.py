import numpy as np,cv2,sys
from PIL import Image,ImageDraw,ImageFont
W,H=1000,540;F='/usr/share/fonts/opentype/inter/'
big=ImageFont.truetype(F+'InterDisplay-SemiBold.otf',42);sm=ImageFont.truetype(F+'Inter-Regular.otf',25)
st=open('stats.txt').read();import re
p10=round(float(re.search(r'<10cm ([\d.]+)',st)[1]))
CAP=[(0,3.1,'A robot needs a 3D map of your room.','Anyone who steals the map sees the room too.'),
 (3.3,6.6,'So hide every point inside a random line.','A camera can still find its place. The room is gone.'),
 (6.9,13.2,'Or is it?',f'Lines give their points away. {p10}% are back within 10 cm.')]
def cap(a,b):
    im=Image.new('RGBA',(W,H));d=ImageDraw.Draw(im);d.text((30,16),a,font=big,fill=(230,237,243,255));d.text((31,68),b,font=sm,fill=(172,180,190,255));return np.array(im)
L=[(a,b,cap(x,y)) for a,b,x,y in CAP]
R=np.fromfile('frames.raw',np.uint8).reshape(-1,H,W,3);out=[]
for i,f in enumerate(R):
    t=i/12.5;s=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA);s=cv2.GaussianBlur(s,(0,0),5)
    f=cv2.addWeighted(f,1,cv2.subtract(cv2.resize(s,(W,H)),(13,17,23,0)),.55,0)
    for a,b,c in L:
        k=min(max(min((t-a)/.35 if a else 1,(b-t)/.35),0),1)
        if k>0:
            al=(c[:110,:,3:].astype(np.float32)/255*k);f[:110]=(f[:110]*(1-al)+c[:110,:,:3]*al).astype(np.uint8)
    out.append(Image.fromarray(f))
sel=[10,55,72,105,150]
sh=np.vstack([np.array(out[i].resize((750,405))) for i in sel]);Image.fromarray(sh).save('sheet.png')
if len(sys.argv)>1: out[0].save(sys.argv[1],save_all=True,append_images=out[1:],duration=80,loop=0,quality=int(sys.argv[2]),method=4)
