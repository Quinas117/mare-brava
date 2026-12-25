# vapor e nevoeiro: ruído em camadas, em ficheiros com transparência
import numpy as np
from PIL import Image
r=np.random.default_rng(3)
def fbm(h,w,fx,fy,o=5):
    s=np.zeros((h,w),np.float32);k=1
    for i in range(o):
        g=r.integers(0,255,(max(2,int(fy*2**i)),max(2,int(fx*2**i))),np.uint8);s+=np.asarray(Image.fromarray(g).resize((w,h),Image.BICUBIC),np.float32)/255*k;k*=.5
    return s/2
def amostra(im,x,y):h,w=im.shape;return im[y.clip(0,h-1).astype(int),x.clip(0,w-1).astype(int)]
H,W=700,700;Y,X=np.mgrid[0:H,0:W].astype(np.float32);u,v=X/W,Y/H
def grava(a,cor,n):Image.fromarray(np.dstack([np.full((H,W,3),cor,np.uint8),(a.clip(0,1)*255).astype(np.uint8)])).save(n)
for n,xs in(('vapor1',(.30,.52,.72)),('vapor2',(.36,.60))):
    q=fbm(H,W,3,3);q2=fbm(H,W,5,4);a=np.zeros((H,W),np.float32)
    for i,x0 in enumerate(xs):
        sobe=1-v;cx=x0+.085*np.sin(v*9+i*2.1)*(.3+sobe)+(q-.5)*.30*sobe;lar=.018+.065*sobe;d=(u-cx)/lar;fio=np.exp(-d*d*.9)*(.45+.55*np.sin(d*2.4+q2*9)**2);a+=fio*np.clip(sobe*1.0+.12,0,1)**.3*np.clip(v/.42,0,1)**1.4*np.clip((1-v)/.12,0,1)*(.35+1.0*q2)
    grava(a*.95,(255,252,244),n+'.png')
for n,base in(('nevoa1',.42),('nevoa2',.62)):
    q=fbm(H,W,2,4,6);w=amostra(fbm(H,W,3,6,6),X+(q-.5)*260,Y+(q-.5)*160);t=(w-w.min())/np.ptp(w);a=np.clip((v-base)/.38,0,1)**.8*np.clip(.15+1.5*(t-.25)+1.1*np.clip((v-.80)/.2,0,1),0,1)
    lado=1-.35*np.exp(-((u-.5)/.22)**2)*(n=='nevoa2');grava(a*lado,(243,250,249) if n=='nevoa2' else (150,184,188),n+'.png')
