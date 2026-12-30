"""Pinta o chão da Serra (lajes de granito com neve e uma estrela) e o do Vulcão (calçada de basalto com a cauda de uma baleia), com o relevo.
python chao_3_4.py serra|vulcao realista/tex"""
import sys,math,os
F=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,F)
from so_funcoes import carregar
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
exec(carregar(F+'/chao_pintado.py',('S','W','H','tau','rng')))
T,OUT=sys.argv[1],sys.argv[2];os.makedirs(OUT,exist_ok=True)
w,h=W//2,H//2;e=S/2
ty,tx=np.mgrid[0:h,0:w].astype(np.float32);X,Y=(tx+.5)/e,(ty+.5)/e
hexa=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)],np.float32)/255
n1=ruido(w,h,[70,30,12,5],1);n2=ruido(w,h,[420,180,70],2);n3=ruido(w,h,[9,4],3)
mx=np.minimum(np.minimum(X,15-X),np.minimum(Y,14-Y));roda=np.hypot(X-10.35,Y-7)
def celulas(c,junta,forma=3.,sem=1,ab=(.22,.78),fila=0.,cy=None):
    """pedras de c metros: face (0 na junta), número e centro de cada uma"""
    cy=cy or c;nx,ny=int(15/c)+6,int(14/cy)+6;g=np.random.default_rng(sem);jit=g.uniform(*ab,(ny,nx,2)).astype(np.float32);v=Y/cy+2;iy=v.astype(int);u=X/c+2+fila*(iy%2);ix=u.astype(int)
    m1=np.full((h,w),1e9,np.float32);m2=m1.copy();q=np.zeros((h,w),np.int32);r=1 if ab[0]>.2 else 2
    for dx in range(-r,r+1):
        for dy in range(-r,r+1):
            a,b=np.clip(ix+dx,0,nx-1),np.clip(iy+dy,0,ny-1);D=(np.abs(u-a-jit[b,a,0])**forma+np.abs(v-b-jit[b,a,1])**forma)**(1/forma);k=D<m1;m2=np.where(k,m1,np.minimum(m2,D));q=np.where(k,b*nx+a,q);m1=np.where(k,D,m1)
    f=np.clip((m2-m1)/junta,0,1);B,A=np.mgrid[0:ny,0:nx];cx=((A+jit[...,0]-2)*c).ravel();cyy=((B+jit[...,1]-2)*cy).ravel();return f*f*(3-2*f),q,cx,cyy,g.random((nx*ny,3)).astype(np.float32)
def mascara(des,borr=1.2):
    im=Image.new('L',(W,H),0);des(ImageDraw.Draw(im));return np.asarray(im.filter(ImageFilter.GaussianBlur(borr)).resize((w,h),Image.BOX),np.float32)/255
P=lambda p:[(x*S,y*S) for x,y in p]
CX,CY=10.35,7.
def estrela(d):
    for n_,R,l,rot in((8,1.35,.34,tau/16),(4,2.25,.50,0)):
        for k in range(n_):
            a=tau*k/n_+rot
            for z,cor in((-1,255),(1,150)):b=tau/(2*n_);d.polygon(P([(CX,CY),(CX+R*math.cos(a),CY+R*math.sin(a)),(CX+l*1.2*math.cos(a+z*b),CY+l*1.2*math.sin(a+z*b))]),fill=cor)
def macio(p,n=3):
    for _ in range(n):p=[q for (a,b),(c,d) in zip(p,p[1:]+p[:1]) for q in((a*.75+c*.25,b*.75+d*.25),(a*.25+c*.75,b*.25+d*.75))]
    return p
def cauda(d):
    m=[(0,-.35),(.5,-.75),(1.3,-1.15),(2.35,-1.5),(2.2,-.8),(1.6,-.15),(.9,.05),(.42,.35),(.40,.9),(.6,1.6),(0,1.75)]
    for s in(-1,1):d.polygon(P([(CX+s*u,CY+v) for u,v in [m[0]]+macio(m,2)+[m[-1]]]),fill=255)
    for s in(-1,1):d.polygon(P([(CX+s*u,CY+v) for u,v in((0,-.3),(.4,-.3),(.4,1.6),(0,1.6))]),fill=255)
def mist(f,k,c):k=np.clip(k,0,1)[...,None];return f*(1-k)+np.asarray(c)*k
faixa=lambda d,a,b:np.clip(np.minimum(d-a,b-d)*e,0,1)
def fazer(eq):
    ec=hexa(eq)
    def riscas(f,gasto=.25,claro='e8dfc8'):
        for a,b,c in((.24,.29,hexa(claro)),(.51,.56,hexa(claro)),(.30,.50,ec)):f=mist(f,faixa(mx,a,b)*(1-gasto*(1-n1)),c*(.85+.3*n1[...,None]))
        return mist(f,faixa(roda,2.62,2.76)*.95,ec)
    if T=='serra':
        g,q,_,_,r=celulas(.95,.06,4.,31,(.2,.8));t=np.array([[.50,.51,.53],[.56,.56,.57],[.44,.46,.49],[.60,.58,.56]],np.float32);f=t[(r[:,0]*4).astype(int)][q]*(.85+.25*r[:,1][q])[...,None]*(.74+.5*n1)[...,None];f=mist(f,1-g,(.30,.32,.35));f=mist(f,np.clip((n3-.62)*5,0,.5),(.25,.27,.29));f=riscas(f,.2);f=mist(f,mascara(estrela)*.82,(.93,.96,1.))
        s=n2*.75+n1*.25+.30*np.clip(1-mx/1.6,0,1)+.05*(1-g)-.10*np.clip(1-abs(roda-1.5)/1.8,0,1);k=np.clip((s-.575)*9,0,1);k=k*(1-.85*faixa(mx,.24,.56))*(1-.7*faixa(roda,2.6,2.78));f=mist(f,k*.93,np.stack([.86+.08*n1,.90+.07*n1,.96+.04*n1],-1));alt=g*.5*(1-k)+n1*.35+k*.9;return f,alt,3.
    if T=='vulcao':
        g,q,cx,cy,r=celulas(.155,.17,3.,6);em=mascara(cauda);i=np.clip((cx*e).astype(int),0,w-1);j=np.clip((cy*e).astype(int),0,h-1);M=np.minimum(np.minimum(cx,15-cx),np.minimum(cy,14-cy));lado=(np.abs(cy-7)*15>np.abs(cx-7.5)*14);s=np.where(lado,cx,cy);z=np.abs(((s/1.0)%1)-.5)*.62;br=(em[j,i]>.5)|((np.abs(M-.92-z)<.085))|(np.abs(np.hypot(cx-CX,cy-CY)-2.93)<.07)
        c=np.where(br[:,None],np.array([.80,.78,.72])*(.82+.25*r[:,1:2]),np.array([.38,.385,.40])*(.70+.75*r[:,:1]));f=c.astype(np.float32)[q]*(.78+.42*n1)[...,None];f=mist(f,1-g,(.10,.10,.105));mu=np.clip((n2-.60)*5,0,.6)*(1-g*.75);f=mist(f,mu,(.20,.30,.09));f=riscas(f,.12);return f,g*(.8+.3*r[:,2][q])+n1*.4,2.6
for lado,eq in(('a','1f4f9e'),('b','cf5a18')):
    f,alt,fo=fazer(eq);im=Image.fromarray((np.clip(f,0,1)*255).astype(np.uint8));im=im.transpose(Image.FLIP_LEFT_RIGHT) if lado=='b' else im;im.save(f'{OUT}/chao_{T}_{lado}.jpg',quality=92)
gx=np.roll(alt,-1,1)-np.roll(alt,1,1);gy=np.roll(alt,-1,0)-np.roll(alt,1,0);n=np.dstack([-gx*fo,gy*fo,np.ones_like(alt)]);n/=np.linalg.norm(n,axis=2,keepdims=True);Image.fromarray(((n*.5+.5)*255).astype(np.uint8)).save(f'{OUT}/chao_{T}_nor.jpg',quality=93)
