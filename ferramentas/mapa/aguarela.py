# passa recortes do jogo a pintura: cor lisa de aguarela e traço de tinta
import cv2,numpy as np,glob,os
os.makedirs('pint',exist_ok=True)
fs=[(f'cartas/carta_{n}.png',n) for n in 'adamastor caravela sardinhas mister viriato francesinha zepovinho pastel forcados sebastiao varina queijo baleeiro'.split()]+[(f'torre_{i}.png',f'torre_{i}') for i in range(1,5)]
for f,n in fs:
    a=cv2.imread(f,cv2.IMREAD_UNCHANGED);k=760/max(a.shape[:2]);a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    k_,lb,st,_=cv2.connectedComponentsWithStats((a[...,3]>60).astype(np.uint8));pq=np.isin(lb,[i for i in range(1,k_) if st[i,4]<2500]);a[pq,3]=0
    al=a[...,3].astype(np.float32)/255;b=a[...,:3].astype(np.float32);m=al[...,None]
    bg=(b*m+np.array([190,225,238],np.float32)*(1-m)).astype(np.uint8)
    p=cv2.edgePreservingFilter(bg,flags=1,sigma_s=18,sigma_r=.28)
    h=cv2.cvtColor(p,cv2.COLOR_BGR2HSV).astype(np.float32);h[...,1]=np.clip(h[...,1]*1.18,0,255);v=h[...,2]/255;v=np.clip(v*1.12+.05,0,1);q=np.round(v*7)/7;h[...,2]=(.45*q+.55*v)*255
    p=cv2.cvtColor(h.astype(np.uint8),cv2.COLOR_HSV2BGR).astype(np.float32)
    g=cv2.GaussianBlur(cv2.cvtColor(bg,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.1);g2=cv2.GaussianBlur(g,(0,0),2.6)
    ink=np.clip((g2-g-3.5)/14,0,1)*.8
    alb=cv2.GaussianBlur(al,(0,0),1.0);ed=cv2.dilate((al>.5).astype(np.uint8),np.ones((7,7),np.uint8)).astype(np.float32);ed=cv2.GaussianBlur(ed,(0,0),1)
    inner=cv2.erode((al>.5).astype(np.uint8),np.ones((3,3),np.uint8)).astype(np.float32);inner=cv2.GaussianBlur(inner,(0,0),.9)
    c=np.array([16,34,58],np.float32);p=p*(1-ink[...,None])+c*ink[...,None];p=p*inner[...,None]+c*(1-inner[...,None])
    cv2.imwrite(f'pint/{n}.png',np.dstack([p,np.maximum(ed,0)*255]).clip(0,255).astype(np.uint8))
t=[cv2.imread(f'pint/{n}.png',-1) for _,n in fs]
S=np.full((3*330,6*330,3),(150,190,210),np.uint8)
for i,x in enumerate(t):
    x=cv2.resize(x,(330,330*x.shape[0]//x.shape[1]))[:330];y0,x0=(i//6)*330,(i%6)*330;m=x[...,3:]/255.;S[y0:y0+x.shape[0],x0:x0+330]=S[y0:y0+x.shape[0],x0:x0+330]*(1-m)+x[...,:3]*m
cv2.imwrite('v_p.png',S)
