import numpy as np,math
from PIL import Image,ImageFilter,ImageDraw,ImageFont
A='/home/user/src/vrm-avatar-maker/web/assets/';O='/home/user/max/out/'
def normal(h,cam,f,wrap=False):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*f;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*f;n=np.stack([-gx,gy,np.ones_like(gx)],2);n/=np.linalg.norm(n,axis=2,keepdims=True);Image.fromarray(((n*.5+.5)*255).astype(np.uint8)).save(cam)
N=4096;ab=lambda n:np.asarray(Image.open(A+f'textures/skin_young_{n}_male.jpg').convert('RGB').resize((N,N),Image.LANCZOS),np.float32)/255
x=ab('caucasian')*.74+ab('african')*.26
g=x.mean(2,keepdims=True);x=g+(x-g)*1.05;x*=np.array([1.0,.965,.95],np.float32)
Image.fromarray((x.clip(0,1)*255).astype(np.uint8)).save(O+'pele.png')
c=Image.fromarray((x.mean(2).clip(0,1)*255).astype(np.uint8));f=np.asarray(c.filter(ImageFilter.GaussianBlur(1.2)),np.float32)-np.asarray(c.filter(ImageFilter.GaussianBlur(9)),np.float32);normal(f,O+'pele_n.png',.035)
Image.open(A+'masks/mask_beard.png').convert('L').resize((2048,2048)).filter(ImageFilter.GaussianBlur(6)).save(O+'barba.png')
# poros: células de Voronoi que se repetem
r=np.random.default_rng(5);T=512;n=1500;p=r.random((n,2))*T;Y,X=np.mgrid[0:T,0:T];d1=np.full((T,T),1e9);d2=d1.copy()
for q in p:
    dx=np.abs(X-q[0]);dx=np.minimum(dx,T-dx);dy=np.abs(Y-q[1]);dy=np.minimum(dy,T-dy);d=np.hypot(dx,dy);d2=np.where(d<d1,d1,np.minimum(d2,d));d1=np.minimum(d,d1)
h=np.clip((d2-d1)/5,0,1)**.6;poro=np.zeros((T,T))
for q in p[:420]:
    dx=np.abs(X-q[0]);dx=np.minimum(dx,T-dx);dy=np.abs(Y-q[1]);dy=np.minimum(dy,T-dy);poro+=np.exp(-(dx**2+dy**2)/5)
normal(h*1.0-poro*1.6,O+'poros_n.png',.5)
# malha desportiva: favos pequenos
T=256;Y,X=np.mgrid[0:T,0:T]/T*2*np.pi;h=np.cos(X*8)*np.cos(Y*8)+.5*np.cos(X*16+Y*0)*.4;normal(h,O+'malha_n.png',1.6)
Image.fromarray(((h-h.min())/(h.max()-h.min())*255).astype(np.uint8)).save(O+'malha_h.png')
# couro da bola
z=r.random((512,512)).astype(np.float32)*255;b=np.asarray(Image.fromarray(np.tile(z,(3,3)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6)),np.float32)[512:1024,512:1024];normal(b,O+'couro_n.png',.06)
# chuteiras: sem o símbolo da marca
s=Image.open(A+'textures/shoes06.jpg').convert('RGB').resize((2048,2048),Image.LANCZOS);a=np.asarray(s).copy();W=slice(1580,1720);H=slice(900,1060)
a[W,H]=a[W,slice(700,860)];s=Image.fromarray(a);
m=Image.new('L',(2048,2048),0);ImageDraw.Draw(m).rectangle((915,1595,1045,1705),fill=255);s.save(O+'chuteiras.png')
c=s.convert('L');f=np.asarray(c.filter(ImageFilter.GaussianBlur(1)),np.float32)-np.asarray(c.filter(ImageFilter.GaussianBlur(14)),np.float32);normal(f,O+'chuteiras_n.png',.05);s.resize((900,900)).save('/tmp/chut.png')
# emblema próprio
S=1024;e=Image.new('RGBA',(S,S),(0,0,0,0));d=ImageDraw.Draw(e)
def esc(k):return [(512+k*x,500+k*y) for x,y in [(-360,-400),(360,-400),(360,60)]+[(360*math.cos(t),60+400*math.sin(t)) for t in np.linspace(0,math.pi,40)]+[(-360,60)]]
d.polygon(esc(1.08),fill=(214,164,58,255));d.polygon(esc(1.0),fill=(245,246,248,255));d.polygon(esc(.93),fill=(16,44,128,255))
for k in range(3):
    y=560+k*95;pts=[(512+x,y+26*math.sin(x/62+k*1.3)) for x in range(-330,331,6)];pts=[q for q in pts if abs(q[0]-512)<334*math.sqrt(max(0,1-max(0,(y-560)/372)**2))-14];d.line(pts,fill=(245,246,248,255),width=30,joint='curve')
co=[(512+q[0],330+q[1]) for q in((-190,120),(-220,-70),(-105,20),(0,-130),(105,20),(220,-70),(190,120))];d.polygon(co,fill=(224,176,66,255));d.rectangle((322,462,702,496),fill=(224,176,66,255))
for q in((-220,-80),(0,-140),(220,-80)):d.ellipse((512+q[0]-26,330+q[1]-26,512+q[0]+26,330+q[1]+26),fill=(224,176,66,255))
e.resize((512,512),Image.LANCZOS).save(O+'emblema.png')
import glob;F=glob.glob('/usr/share/fonts/**/*Bold*.ttf',recursive=True);ft=ImageFont.truetype(sorted([q for q in F if 'Oblique' not in q and 'Italic' not in q],key=lambda q:('Condensed' not in q,'Sans' not in q))[0],440)
i=Image.new('L',(512,512),0);ImageDraw.Draw(i).text((256,256),'10',font=ft,fill=255,anchor='mm');i.save(O+'numero.png')
