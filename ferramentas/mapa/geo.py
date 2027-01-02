import json,math,io,urllib.request,subprocess,concurrent.futures as cf
import numpy as np
from PIL import Image
Z=8;N=2**Z
L0,L1,B0,B1=-10.3,-5.9,36.4,42.6
def tx(l):return (l+180)/360*N
def ty(b):return (1-math.asinh(math.tan(math.radians(b)))/math.pi)/2*N
x0,x1,y0,y1=int(tx(L0)),int(tx(L1)),int(ty(B1)),int(ty(B0))
def get(a):
    x,y=a
    d=subprocess.run(['curl','-sS','--retry','3',f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png'],capture_output=True).stdout
    p=np.asarray(Image.open(io.BytesIO(d)).convert('RGB')).astype(np.float32)
    return a,p[...,0]*256+p[...,1]+p[...,2]/256-32768
big=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
with cf.ThreadPoolExecutor(8) as e:
    for (x,y),p in e.map(get,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]): big[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=p
# grelha regular em lon/lat: 250 px por grau de latitude, x encolhido por cos(39.5)
K=math.cos(math.radians(39.5));S=250
W,H=int((L1-L0)*K*S),int((B1-B0)*S)
lon=L0+(np.arange(W)+.5)/(K*S);lat=B1-(np.arange(H)+.5)/S
px=((lon+180)/360*N-x0)*256;py=np.array([(ty(b)-y0)*256 for b in lat])
ix,iy=px.astype(int),py.astype(int)
h=big[np.clip(iy,0,big.shape[0]-1)][:,np.clip(ix,0,big.shape[1]-1)]
v=np.clip(h+100,0,2600)/2600*65535
Image.fromarray(v.astype(np.uint16)).save('alt16.png')
e8=np.clip(h,0,2040)/8
Image.fromarray(e8.astype(np.uint8)).save('alt8.png')
# sombra do relevo, luz de noroeste
gy,gx=np.gradient(h/450*2.2);n=np.sqrt(gx*gx+gy*gy+1)
s=(gx*.6+gy*.6+.53)/n
Image.fromarray((np.clip(s/1.0,0,1)*255).astype(np.uint8)).save('sombra.png')
print(W,H,h.max())
json.dump(dict(L0=L0,L1=L1,B0=B0,B1=B1,K=K,S=S,W=W,H=H),open('grelha.json','w'))
