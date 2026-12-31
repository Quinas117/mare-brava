import bpy,math,random,sys
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree
SAIDA=sys.argv[-1] if sys.argv[-1].endswith('.glb') else 'realista/arena.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
R=random.Random(4);tau=2*math.pi;ms={}
class M:   # malha acumulada por material, com uv em metros e cor por vértice
    def __init__(s,n):s.n=n;s.v=[];s.f=[];s.uv=[];s.c=[];s.liso=[]
G='fixo'
def g(n):return ms.setdefault((G,n),M(n))
def q(n,ps,uv=None,cor=(1,1,1),liso=False):
    if uv is None:uv=plano(ps)
    if len(ps)==4 and n not in INTEIRO:   # faces grandes partidas, para a sombra de contacto ter onde assentar
        P_=[V(p) for p in ps];mx=.42 if G!='fixo' else .9;a_=max((P_[1]-P_[0]).length,(P_[2]-P_[3]).length);b_=max((P_[3]-P_[0]).length,(P_[2]-P_[1]).length);na=min(14,math.ceil(a_/mx));nb=min(14,math.ceil(b_/mx))
        if na*nb>1:
            U_=[V(t) for t in uv];B=lambda L,i,j:tuple((L[0]*(1-i)+L[1]*i)*(1-j)+(L[3]*(1-i)+L[2]*i)*j)
            for i in range(na):
                for j in range(nb):
                    k=[(i/na,j/nb),((i+1)/na,j/nb),((i+1)/na,(j+1)/nb),(i/na,(j+1)/nb)];q1(n,[B(P_,*t) for t in k],[B(U_,*t) for t in k],cor,liso)
            return
    q1(n,ps,uv,cor,liso)
INTEIRO={'chao','calcada','pedra_molhada','telha_a','telha_b','telha_c'}
def plano(ps):
    a=V(ps[1])-V(ps[0]);nn=a.cross(V(ps[-1])-V(ps[0])).normalized();k=max(range(3),key=lambda t:abs(nn[t]));return[((p[1],p[2]) if k==0 else (p[0],p[2]) if k==1 else (p[0],p[1])) for p in ps]
def q1(n,ps,uv,cor=(1,1,1),liso=False):
    m=g(n);i=len(m.v);m.v+=[tuple(p) for p in ps];m.f.append(tuple(range(i,i+len(ps))));m.liso.append(liso)
    m.uv+=uv;m.c+=[cor]*len(ps)
def caixa(n,x,y,z,a,b,c,ang=0,ch=.02,cor=None,o=(0,0)):
    """caixa centrada em (x,y), base em z, com arestas chanfradas"""
    cor=cor or (R.uniform(.85,1),)*3;ca,sa=math.cos(ang),math.sin(ang);T=lambda p:V((x+p[0]*ca-p[1]*sa,y+p[0]*sa+p[1]*ca,z+p[2]))
    if min(a,b)<.05:   # varões e grades: caixa simples
        X,Y=a/2,b/2;B=[(-X,-Y),(X,-Y),(X,Y),(-X,Y)]
        for k in range(4):
            p,w=B[k],B[(k+1)%4];q(n,[T((*p,0)),T((*w,0)),T((*w,c)),T((*p,c))],None,cor)
        q(n,[T((*p,c)) for p in B],None,cor);return
    def anel(e,h):
        X,Y=a/2-e,b/2-e;k=ch if e==0 else ch*.4;return[(-X+k,-Y,h),(X-k,-Y,h),(X,-Y+k,h),(X,Y-k,h),(X-k,Y,h),(-X+k,Y,h),(-X,Y-k,h),(-X,-Y+k,h)]
    A=[anel(ch,0),anel(0,ch),anel(0,c-ch),anel(ch,c)];ou=R.random()*3
    for i in range(3):
        for k in range(8):
            p=[A[i][k],A[i][(k+1)%8],A[i+1][(k+1)%8],A[i+1][k]];lad=k%4<2 and k in(0,1,4,5);h=[(w[0]+ou,w[2]+z) if k in(0,4,7,3) else (w[1]+ou,w[2]+z) for w in p];q(n,[T(w) for w in p],h,cor)
    q(n,[T(w) for w in A[3]],[(w[0]+ou,w[1]) for w in A[3]],cor);q(n,[T(w) for w in A[0][::-1]],[(w[0],w[1]) for w in A[0]],cor)
def torno(n,x,y,perfil,seg=48,cor=(1,1,1),liso=True,a0=0,a1=tau):
    r0=max(r for r,_ in perfil);d=0
    for (r,z),(s,w) in zip(perfil,perfil[1:]):
        e=math.hypot(s-r,w-z)
        for k in range(seg):
            a,b=a0+(a1-a0)*k/seg,a0+(a1-a0)*(k+1)/seg;P=lambda R_,t,h:(x+R_*math.cos(t),y+R_*math.sin(t),h)
            ps=[P(r,a,z),P(r,b,z),P(s,b,w),P(s,a,w)];uv=[(a*r0,d),(b*r0,d),(b*r0,d+e),(a*r0,d+e)]
            if s<1e-4:ps=ps[:3];uv=uv[:3]
            q(n,ps,uv,cor,liso)
        d+=e
def telha(n,O,ao,lado,cima,L,r,cor):
    seg=3 if n=='telha_c' else 4;an=[]
    for t,rr,h in((0,r,.012),(1,r*.82,0)):
        an.append([O+ao*L*t+lado*(rr*math.cos(math.pi*k/seg))+cima*(rr*math.sin(math.pi*k/seg)*.8+h) for k in range(seg+1)])
    for k in range(seg):q(n,[an[0][k+1],an[0][k],an[1][k],an[1][k+1]],[(0,0),(.1,0),(.1,.3),(0,.3)],cor,True)
    q(n,an[0][::1],[(.1*k/seg,0) for k in range(seg+1)],tuple(c*.45 for c in cor))
CT={'a':(.045,.15,.46),'b':(.62,.24,.09),'c':(.56,.24,.12)}
def ct(t):
    b=CT[t];k=R.uniform(.72,1.18);return(b[0]*k*R.uniform(.9,1.1),b[1]*k,b[2]*k*R.uniform(.9,1.1))
def cone(t,x,y,z,r,h):
    mt='telha_'+t;L=math.hypot(r,h);ns=int(L/.17);torno(mt,x,y,[(r*.96,z-.03),(0,z+h*.97)],32,tuple(c*.4 for c in CT[t]))
    for i in range(ns):
        f=i/ns;rr=r*(1-f)
        if rr<.09:break
        n=max(6,int(tau*rr/.135))
        for k in range(n):
            a=tau*(k+(i%2)*.5)/n+R.uniform(-.01,.01);ra=V((math.cos(a),math.sin(a),0));ao=(V((0,0,h))-ra*r).normalized();cima=(ra*h+V((0,0,r))).normalized();lado=V((-math.sin(a),math.cos(a),0));telha(mt,V((x,y,z))+ra*rr,ao,lado,cima,.23,min(.075,tau*rr/n*.54),ct(t))
    torno('pedra_lisa',x,y,[(.10,z+h-.12),(.12,z+h-.05),(.05,z+h),(.09,z+h+.07),(.11,z+h+.14),(.08,z+h+.22),(0,z+h+.26)],20)
def janela(x,y,z,a,w=.34,h=.62,madeira='madeira_escura'):
    """vão com moldura de pedra em arco; a = direção para onde olha"""
    c,s=math.cos(a),math.sin(a);T=lambda u,p,v:(x+c*p-s*u,y+s*p+c*u,z+v);N=10
    arco=[(-w/2,0),(w/2,0)]+[(w/2*math.cos(math.pi*k/N),h-w/2+w/2*math.sin(math.pi*k/N)) for k in range(N+1)];e=.085
    fora=[(-w/2-e,-e),(w/2+e,-e)]+[((w/2+e)*math.cos(math.pi*k/N),h-w/2+(w/2+e)*math.sin(math.pi*k/N)) for k in range(N+1)];n=len(arco)
    for k in range(n):
        A,B,C,D=arco[k],arco[(k+1)%n],fora[(k+1)%n],fora[k]
        q('pedra_lisa',[T(D[0],.07,D[1]),T(C[0],.07,C[1]),T(B[0],.07,B[1]),T(A[0],.07,A[1])]);q('pedra_lisa',[T(D[0],-.1,D[1]),T(C[0],-.1,C[1]),T(C[0],.07,C[1]),T(D[0],.07,D[1])]);q('pedra_lisa',[T(A[0],.07,A[1]),T(B[0],.07,B[1]),T(B[0],.012,B[1]),T(A[0],.012,A[1])])
    q(madeira,[T(u,.012,v) for u,v in arco],[(u,v) for u,v in arco])
    if G=='fixo' and madeira=='vidro':   # caixilho pintado
        b=.022;br=(.74,.72,.66)
        for l in(-w/2+b,0,w/2-b):q('pintada',[T(u,.03,v) for u,v in((l-b,0),(l+b,0),(l+b,h-(.012 if l==0 else w/2)),(l-b,h-(.012 if l==0 else w/2)))],None,br)
        for l in(b,h*.42,h-w/2):q('pintada',[T(u,.032,v) for u,v in((-w/2,l-b),(w/2,l-b),(w/2,l+b),(-w/2,l+b))],None,br)
CC={'a':(.012,.060,.30),'b':(.66,.17,.025)}
def bola(n,x,y,z,r,seg=12,cor=(1,1,1)):torno(n,x,y,[(r*math.sin(math.pi*k/8)+1e-5*(k in(0,8)),z-r*math.cos(math.pi*k/8)) for k in range(9)],seg,cor)
def cupula(t,x,y,z,r,h,n,ate=1.45,seg=6):
    """cúpula de gomos, com uma nervura dourada em cada junta"""
    m='cupula_'+t;N=n*seg;F=10;e=max(2,round(tau*r/n/.125))/seg;fe=max(5,round(h*1.35/.12))/F
    def P(k,i,mais=0):
        a=tau*k/N;f=ate*i/F;g_=abs(math.sin(math.pi*k/seg))**.7;rr=r*math.cos(f)*(1-.10*(1-g_))+mais;return(x+rr*math.cos(a),y+rr*math.sin(a),z+h*math.sin(f)+mais*.5)
    for i in range(F):
        for k in range(N):q(m,[P(k,i),P(k+1,i),P(k+1,i+1),P(k,i+1)],[(k*e,i*fe),((k+1)*e,i*fe),((k+1)*e,(i+1)*fe),(k*e,(i+1)*fe)],CC[t],True)
    for j in range(n):
        a=tau*j/n;l=V((-math.sin(a),math.cos(a),0))*(.026+.012*r)
        for i in range(F-1):
            A,B=V(P(j*seg,i,.03)),V(P(j*seg,i+1,.03));k0=1-.55*i/F;k1=1-.55*(i+1)/F;q('ouro',[A-l*k0,A+l*k0,B+l*k1,B-l*k1],None,(1,1,1),True)
def remate(x,y,z,e=1):
    torno('ouro',x,y,[(.13*e,z-.05*e),(.10*e,z+.03*e),(.04*e,z+.07*e),(.04*e,z+.12*e)],14);bola('ouro',x,y,z+.2*e,.095*e);torno('ouro',x,y,[(.035*e,z+.27*e),(0,z+.52*e)],8)
def corda(n,x,y,z,r,g_,voltas=26):
    """calabre manuelino: corda de três fios a toda a volta"""
    A=voltas*5;K=9;m=[]
    for i in range(A):
        a=tau*i/A;L=[]
        for k in range(K):
            f=tau*k/K;rr=g_*(1+.30*math.cos(3*(f-tau*i/5/3)));L.append((x+(r+rr*math.cos(f))*math.cos(a),y+(r+rr*math.cos(f))*math.sin(a),z+rr*math.sin(f)))
        m.append(L)
    for i in range(A):
        for k in range(K):q1(n,[m[i][k],m[(i+1)%A][k],m[(i+1)%A][(k+1)%K],m[i][(k+1)%K]],[(i*.05,k*.04),(i*.05+.05,k*.04),(i*.05+.05,k*.04+.04),(i*.05,k*.04+.04)],(1,1,1),True)
def aro(n,c,r,g_,eixo,seg=28,cor=(1,1,1)):
    e=V(eixo).normalized();u=e.orthogonal().normalized();v=e.cross(u);c=V(c);m=[]
    for i in range(seg):
        a=tau*i/seg;d=u*math.cos(a)+v*math.sin(a);m.append([c+d*(r+g_*math.cos(f))+e*(g_*math.sin(f)) for f in(tau*k/6 for k in range(6))])
    for i in range(seg):
        for k in range(6):q1(n,[m[i][k],m[(i+1)%seg][k],m[(i+1)%seg][(k+1)%6],m[i][(k+1)%6]],[(0,0)]*4,cor,True)
def esfera(x,y,z,r):
    """esfera armilar"""
    torno('ouro',x,y,[(.12,z-.05),(.10,z+.03),(.04,z+.07),(.035,z+.12)],14);c=(x,y,z+.1+r);inc=V((.42,0,.9))
    for e in((1,0,0),(0,1,0),(1,1,0),(0,0,1)):aro('ouro',c,r,.014,e)
    aro('ouro',c,r*1.02,.026,inc);bola('ouro',*c,r*.3,10);torno('ouro',x,y,[(.012,z+.1),(.012,z+.14+2*r),(0,z+.2+2*r)],6)
def ameia(t,x,y,z,a,l,h,g_=.2):
    caixa('cantaria',x,y,z,g_,l,h,a,.02,(1,1,1));caixa('pedra_lisa',x,y,z+h,g_+.08,l+.08,.07,a,.02);caixa('cupula_'+t,x,y,z+h+.07,g_,l,.07,a,.03,CC[t])
def guarita(t,x,y):
    torno('pedra',x,y,[(1.2,0),(1.16,.2),(1.02,.46)]);torno('pedra_lisa',x,y,[(1.0,.46),(1.05,.48),(1.05,.56),(.96,.6)])
    torno('cantaria',x,y,[(.95,.6),(.9,1.62)]);corda('pedra_lisa',x,y,.60,1.02,.055);corda('ouro',x,y,1.93,1.19,.045);torno('azulejo_'+t,x,y,[(.945,.74),(.93,1.06)]);torno('ouro',x,y,[(.93,1.08),(.965,1.1),(.965,1.14),(.925,1.16)])
    torno('pedra_lisa',x,y,[(.9,1.55),(1.02,1.66),(1.16,1.74),(1.2,1.8),(1.2,1.9),(1.0,1.92),(0,1.92)]);torno('azulejo_'+t,x,y,[(.86,1.925),(.0,1.93)],40)
    for k in range(14):a=tau*k/14;caixa('pedra_lisa',x+.99*math.cos(a),y+.99*math.sin(a),1.42,.22,.12,.26,a)
    for k in range(10):a=tau*(k+.5)/10;ameia(t,x+1.08*math.cos(a),y+1.08*math.sin(a),1.9,a,.4,.3)
    torno('cantaria',x,y,[(.5,1.92),(.48,2.42)],32);torno('pedra_lisa',x,y,[(.48,2.40),(.6,2.46),(.62,2.54),(.5,2.56)],32)
    for a in(-math.pi/2,0,math.pi/2,math.pi):janela(x+.5*math.cos(a),y+.5*math.sin(a),2.0,a,.18,.34)
    cupula(t,x,y,2.54,.6,.62,8);esfera(x,y,3.12,.19)
    for a in(-math.pi/2,0,math.pi/2,math.pi):janela(x+.925*math.cos(a),y+.925*math.sin(a),.98 if a else .98,a,.26,.46)
    for k in range(26):a=tau*k/26+R.uniform(-.05,.05);caixa('pedra',x+1.24*math.cos(a),y+1.24*math.sin(a),-.02,R.uniform(.18,.3),R.uniform(.24,.34),R.uniform(.12,.28),a,.035)
def coroa(t,x,y,z,r):
    torno('ouro',x,y,[(r,z),(r+.05,z+.02),(r+.03,z+.07),(r+.03,z+.17),(r+.06,z+.21),(r+.03,z+.24),(r-.02,z+.24),(r-.03,z+.02)],40)
    torno('joia',x,y,[(r-.02,z+.16),(r*.8,z+.30),(r*.45,z+.40),(0,z+.43)],32)   # forro de veludo
    for k in range(8):
        a=tau*k/8;c,s=math.cos(a),math.sin(a);X,Y=x+(r+.03)*c,y+(r+.03)*s;bola('joia',x+(r+.045)*c,y+(r+.045)*s,z+.12,.045,8)
        torno('ouro',X,Y,[(.075,z+.22),(.03,z+.34),(.075,z+.42),(0,z+.55)],8)
        if k%2:bola('ouro',X,Y,z+.56,.055,8);continue
        p=[V((x+(r+.03)*math.cos(f)*c,y+(r+.03)*math.cos(f)*s,z+.24+.5*math.sin(f))) for f in(i*math.pi/20 for i in range(11))];l=V((-s,c,0))*.035
        for A,B in zip(p,p[1:]):
            u=V((0,0,.03));q('ouro',[A-l+u,A+l+u,B+l+u,B-l+u]);q('ouro',[A+l-u,A-l-u,B-l-u,B+l-u]);q('ouro',[A+l+u,A+l-u,B+l-u,B+l+u]);q('ouro',[A-l-u,A-l+u,B-l+u,B-l-u])
    bola('ouro',x,y,z+.84,.11);caixa('ouro',x,y,z+.92,.05,.05,.3,0,.008,(1,1,1));caixa('ouro',x,y,z+1.04,.05,.2,.05,0,.008,(1,1,1))
def castelo(t,x,y,f=1):
    """palácio real: terraço com ameias, quatro torreões e, ao centro, a torre com a grande cúpula coroada"""
    global G
    a=1.55
    caixa('pedra',x,y,0,2*a+.4,2*a+.4,.5,0,.06,(1,1,1));caixa('pedra_lisa',x,y,.5,2*a+.2,2*a+.2,.1,0,.03,(1,1,1));caixa('cantaria',x,y,.5,2*a,2*a,1.75,0,.02,(1,1,1));caixa('azulejo_'+t,x,y,1.72,2*a+.03,2*a+.03,.4,0,.005,(1,1,1));caixa('ouro',x,y,2.13,2*a+.1,2*a+.1,.06,0,.02,(1,1,1));caixa('pedra_lisa',x,y,2.19,2*a+.26,2*a+.26,.14,0,.04,(1,1,1));caixa('azulejo_'+t,x,y,2.33,2*a-.3,2*a-.3,.012,0,.004,(1,1,1))
    for k in range(4):
        u=-.84+1.68*k/3
        for w in range(4):an=w*math.pi/2;c,s=math.cos(an),math.sin(an);ameia(t,x+c*a-s*u,y+s*a+c*u,2.33,an,.32,.28)
    for sx in(-1,1):
        for sy in(-1,1):
            X,Y=x+sx*a,y+sy*a;torno('pedra',X,Y,[(.72,0),(.7,.3),(.6,.6)],32);torno('cantaria',X,Y,[(.56,.6),(.53,2.75)],32);corda('pedra_lisa',X,Y,.62,.62,.05,18);corda('ouro',X,Y,3.02,.70,.035,20);torno('azulejo_'+t,X,Y,[(.565,1.72),(.56,2.12)],32);torno('ouro',X,Y,[(.55,2.13),(.6,2.15),(.6,2.19),(.55,2.21)],32);torno('pedra_lisa',X,Y,[(.53,2.7),(.64,2.8),(.72,2.9),(.72,3.0),(.55,3.02)],32);cupula(t,X,Y,3.0,.64,.8,8);remate(X,Y,3.8,1.0)
            for w in(-math.pi/2,0 if f>0 else math.pi):janela(X+.55*math.cos(w),Y+.55*math.sin(w),1.0,w,.2,.46);janela(X+.54*math.cos(w),Y+.54*math.sin(w),2.28,w,.16,.34)
    # torre central
    torno('pedra_lisa',x,y,[(1.14,2.33),(1.14,2.45),(1.02,2.5)]);torno('cantaria',x,y,[(1.0,2.5),(.97,3.9)]);corda('pedra_lisa',x,y,2.52,1.06,.06);corda('ouro',x,y,4.13,1.2,.05);torno('azulejo_'+t,x,y,[(.995,3.5),(.985,3.74)]);torno('ouro',x,y,[(.985,3.75),(1.03,3.77),(1.03,3.82),(.98,3.84)]);torno('pedra_lisa',x,y,[(.97,3.84),(1.1,3.93),(1.24,4.0),(1.24,4.1),(1.02,4.12)])
    for k in range(8):
        an=tau*(k+.5)/8;janela(x+.985*math.cos(an),y+.985*math.sin(an),2.72,an,.3,.68,'vidro');b=tau*k/8;X,Y=x+1.13*math.cos(b),y+1.13*math.sin(b);torno('pedra_lisa',X,Y,[(.09,2.4),(.075,4.0),(.11,4.08),(.11,4.16),(.07,4.2),(.06,4.36)],10);torno('ouro',X,Y,[(.085,4.36),(.05,4.46),(0,4.72)],10)
    cupula(t,x,y,4.1,1.08,1.18,12,1.2);coroa(t,x,y,5.12,.47)
    ang=-math.pi/2;janela(x,y-a-.005,.5,ang,.8,1.12,'madeira');janela(x+f*a+f*.005,y,.5,0 if f>0 else math.pi,.8,1.12,'madeira')
    for s in(-.72,.72):janela(x+s,y-a,.85,ang,.24,.55,'vidro');janela(x+f*a,y+s,.85,0 if f>0 else math.pi,.24,.55,'vidro')
    for k in range(3):
        h=.42-.14*k;caixa('pedra_lisa',x,y-a-.38-.22*k,0,1.6-.1*k,.3,h,0,.025);caixa('pedra_lisa',x+f*(a+.38+.22*k),y,0,.3,1.6-.1*k,h,0,.025)
        for l,m,e in((.72,'ouro',.012),(.6,'tapete_'+t,.02)):caixa(m,x,y-a-.38-.22*k,h-.02,l,.31+e/2,.02+e,0,.004,(1,1,1));caixa(m,x+f*(a+.38+.22*k),y,h-.02,.31+e/2,l,.02+e,0,.004,(1,1,1))
    caixa('madeira_escura',x-a,y+a,3.7,.06,.06,2.1,0,.01);bola('ouro',x-a,y+a,5.85,.08,10);G='bandeira_'+t
    for i in range(12):
        for j in range(4):
            P=lambda i,j:(x+(.03+i*.095),y+.09*math.sin(i*.75+j*.15)*min(1,i/3),j*.17-.0035*i*i);u=[P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)];q('bandeira_'+t,u,[(i/12,j/4),((i+1)/12,j/4),((i+1)/12,(j+1)/4),(i/12,(j+1)/4)],(1,1,1),True)   # cada ponto com o seu UV: os quadrados que se tocam mexem-se juntos
Y=lambda z:-z   # z do jogo (para a frente) -> y do Blender
def ruina(t):
    n=40;H=[.5+.55*abs(math.sin(k*.37+1))+.35*R.random() for k in range(n+1)];H[n]=H[0]
    for rr,s in((1.04,1),(.80,-1)):
        for k in range(n):
            A,B=tau*k/n,tau*(k+1)/n;ps=[(rr*math.cos(A),rr*math.sin(A),0),(rr*math.cos(B),rr*math.sin(B),0),(rr*math.cos(B),rr*math.sin(B),H[k+1]),(rr*math.cos(A),rr*math.sin(A),H[k])];q('pedra',ps[::s],[(A*rr,0),(B*rr,0),(B*rr,H[k+1]),(A*rr,H[k])][::s])
    for k in range(n):
        A,B=tau*k/n,tau*(k+1)/n;q('pedra',[(1.04*math.cos(A),1.04*math.sin(A),H[k]),(1.04*math.cos(B),1.04*math.sin(B),H[k+1]),(.8*math.cos(B),.8*math.sin(B),H[k+1]),(.8*math.cos(A),.8*math.sin(A),H[k])])
    for k in range(70):
        A=R.uniform(0,tau);rr=R.uniform(0,.75) if k<34 else R.uniform(1.1,1.8);z=R.uniform(0,.45)*(1-rr) if rr<1 else 0;e=R.uniform(.14,.34);caixa(R.choice(['pedra_lisa','pedra','cal']),rr*math.cos(A),rr*math.sin(A),z-.03,e,e*R.uniform(.6,1),e*R.uniform(.5,.9),R.uniform(0,3),.03)
    for k in range(60):
        A=R.uniform(0,tau);rr=R.uniform(.1,1.7);w=R.uniform(0,tau);ao=V((math.cos(w),math.sin(w),R.uniform(-.2,.4))).normalized();lado=V((-math.sin(w),math.cos(w),0));telha('telha_'+t,V((rr*math.cos(A),rr*math.sin(A),.05+(.35*(1-rr) if rr<1 else 0))),ao,lado,ao.cross(lado)*-1 if ao.cross(lado).z<0 else ao.cross(lado),.23,.075,ct(t))
for t in'ab':
    G='guarita_'+t;guarita(t,0,0);G='castelo_'+t;castelo(t,0,0);G='ruina_'+t;ruina(t)
G='fixo';Y=lambda z:-z;R.seed(4)
# chão: duas placas com lancil de pedra
for x0,x1,t in((0,15,'a'),(17,32,'b')):
    for i in range(60):
        for j in range(56):
            a,b,c,d=x0+i*.25,x0+i*.25+.25,Y(14)+j*.25,Y(14)+j*.25+.25;q1('chao',[(a,c,0),(b,c,0),(b,d,0),(a,d,0)],[(a/32,-c/14),(b/32,-c/14),(b/32,-d/14),(a/32,-d/14)])
    def lancil(ax,ay,bx,by):
        n=max(1,round(math.hypot(bx-ax,by-ay)/.95));w=math.atan2(by-ay,bx-ax);L=math.hypot(bx-ax,by-ay)/n
        for k in range(n):f=(k+.5)/n;caixa('pedra_lisa',ax+(bx-ax)*f,ay+(by-ay)*f,-.42,L-.012,.42,.42+.10+R.uniform(-.008,.008),w,.03)
    e=.2;lancil(x0-e,Y(14)-e,x1+e,Y(14)-e);lancil(x0-e,Y(0)+e,x1+e,Y(0)+e);lancil(x0-e,Y(14),x0-e,Y(0));lancil(x1+e,Y(14),x1+e,Y(0))
    for ax,ay,bx,by in((x0-.36,Y(14)-.36,x1+.36,Y(14)-.36),(x1+.36,Y(14)-.36,x1+.36,Y(0)+.36),(x1+.36,Y(0)+.36,x0-.36,Y(0)+.36),(x0-.36,Y(0)+.36,x0-.36,Y(14)-.36)):
        L=math.hypot(bx-ax,by-ay);q('pedra_molhada',[(ax,ay,-3),(bx,by,-3),(bx,by,-.3),(ax,ay,-.3)],[(0,-3),(L,-3),(L,-.3),(0,-.3)])
# pontes de madeira com guardas de pedra
for z in(2.5,11.5):
    n=15
    for k in range(n):caixa('madeira',14.55+2.9*(k+.5)/n,Y(z)+R.uniform(-.02,.02),.10+R.uniform(-.006,.008),2.9/n-.018,2.0,.075,R.uniform(-.006,.006),.012)
    for s in(-1,1):
        caixa('madeira_escura',16,Y(z)+s*.86,-.08,3.0,.18,.18)
        for x in(14.7,16,17.3):caixa('pedra_lisa',x,Y(z)+s*1.06,-.35,.3,.3,1.15,0,.04);torno('pedra_lisa',x,Y(z)+s*1.06,[(.13,.8),(.13,.83),(.08,.85),(.08,.87)]+[(.15*math.sin(math.pi*(1-k/12)*.94),.99+.15*math.cos(math.pi*(1-k/12)*.94)) for k in range(13)],28)
        for x in(15.35,16.65):caixa('pedra_lisa',x,Y(z)+s*1.06,.55,1.02,.17,.15,0,.03)
# cais e casario
for x0,x1 in((-9,14.1),(17.9,41)):
    
    for i in range(int((x1-x0)/.5)+1):
        for j in range(12):
            a,b,c,d=x0+i*.5,min(x1,x0+i*.5+.5),1.1+j*.5,1.6+j*.5;q1('calcada',[(a,c,.02),(b,c,.02),(b,d,.02),(a,d,.02)],[(a,c),(b,c),(b,d),(a,d)])
    q('pedra_molhada',[(x0,7.1,.02),(x1,7.1,.02),(x1,14,.02),(x0,14,.02)])
    n=int((x1-x0)/1.1)
    for k in range(n):caixa('pedra_lisa',x0+(x1-x0)*(k+.5)/n,Y(-1.0),-.5,(x1-x0)/n-.012,.5,.6,0,.03)
    for w in((x0,x1,Y(-.8)),):q('pedra_molhada',[(x0,w[2],-3),(x1,w[2],-3),(x1,w[2],-.4),(x0,w[2],-.4)])
    q('pedra_molhada',[(x1,Y(-1),-3),(x1,Y(-14),-3),(x1,Y(-14),.02),(x1,Y(-1),.02)]) if x0<0 else q('pedra_molhada',[(x0,Y(-14),-3),(x0,Y(-1),-3),(x0,Y(-1),.02),(x0,Y(-14),.02)])
cores=['cal','cal_ocre','azulejo_a','cal','cal_rosa','cal','azulejo_c','cal_ocre'];xs=[-6.6,-2.6,1.1,4.9,8.6,12.0,20.2,23.9,27.6,31.4,35.2,39]
for i,x in enumerate(xs):
    w=R.uniform(3.3,3.7) if i not in(5,6) else 3.3;h=[3.1,3.9,4.6,3.4,4.3,3.6,4.4,3.5,4.7,3.8,3.3,4.2][i];d=4.;yf=Y(-3.6);c=cores[i%8];caixa(c,x,yf+d/2,0,w,d,h,0,.01,(1,1,1));caixa('pedra_lisa',x,yf+d/2,0,w+.06,d+.06,.45,0,.02,(1,1,1));caixa('pedra_lisa',x,yf+d/2,h-.02,w+.22,d+.22,.12,0,.03,(1,1,1))
    for s in(-1,1):caixa('pedra_lisa',x+s*(w/2-.07),yf-.005,.45,.16,.04,h-.47,0,.01,(1,1,1))
    for j,u in enumerate((-w*.3,0,w*.3)):
        janela(x+u,yf-.003,.02 if j==1 else 1.0,-math.pi/2,.62 if j==1 else .5,1.75 if j==1 else .85,'porta_'+'abc'[i%3] if j==1 else 'vidro')
        if h>3.7:
            janela(x+u,yf-.003,h-1.65,-math.pi/2,.5,1.0,'vidro');caixa('pedra_lisa',x+u,yf-.2,h-1.76,.75,.4,.07)
            for b in range(9):caixa('ferro',x+u-.33+.0825*b,yf-.37,h-1.69,.014,.014,.42,0,.002)
            caixa('ferro',x+u,yf-.37,h-1.28,.7,.03,.025,0,.003)
    H=1.0;L=d/2+.2
    for s in(-1,1):
        O=V((x,yf+d/2,h+.1));ra=V((0,s,0));ao=V((0,-s*L,H)).normalized();cima=V((0,s*H,L)).normalized();lado=V((1,0,0));W=w/2+.14
        q('telha_c',[O+ra*L-lado*W,O+ra*L+lado*W,O+lado*W+V((0,0,H)),O-lado*W+V((0,0,H))][::(1 if s<0 else -1)],None,tuple(c*.4 for c in CT['c']));nn=int(2*W/.17)
        if s>0:continue
        for a in range(11):
            for b in range(nn):telha('telha_c',O+ra*L*(1-a/11)+V((0,0,H*a/11))+lado*((b-(nn-1)/2)*.17),ao,lado,cima,.27,.09,ct('c'))
    for b in range(int(2*W/.26)):telha('telha_c',V((x-W+.26*b,yf+d/2,h+.1+H)),V((1,0,0)),V((0,1,0)),V((0,0,1)),.3,.1,ct('c'))
    for s in(-1,1):q(c,[(x+s*w/2,yf,h+.1),(x+s*w/2,yf+d,h+.1),(x+s*w/2,yf+d/2,h+.1+H)][::s])
    if i%2==0:caixa('cal',x+w*.25,yf+d*.62,h+.6,.5,.4,1.1);caixa('pedra_lisa',x+w*.25,yf+d*.62,h+1.7,.6,.5,.08)
for x in(-1,5,11.5,20.4,26,32):   # candeeiros
    y=Y(-1.9);torno('ferro',x,y,[(.16,.0),(.16,.12),(.09,.2),(.06,.5),(.045,2.3),(.08,2.36),(.05,2.42)],14);torno('candeeiro',x,y,[(.09,2.44),(.16,2.82)],6,liso=False);torno('ferro',x,y,[(.2,2.82),(.13,2.93),(.05,3.0),(0,3.1)],6,liso=False)
def barril(x,y,z=0,e=1):
    torno('madeira',x,y,[(.25*e,z+.02),(.31*e,z+.25*e),(.325*e,z+.42*e),(.31*e,z+.6*e),(.25*e,z+.82*e),(.24*e,z+.8*e),(0,z+.8*e)],24)
    for h,r in((.12,.285),(.28,.322),(.56,.322),(.72,.285)):torno('ferro',x,y,[(r*e,z+h*e),(r*e+.008,z+h*e+.005),(r*e+.008,z+h*e+.045),(r*e,z+h*e+.05)],24)
def caixote(x,y,a,peixe=False,z=.02):
    """caixa de peixe, com sardinhas sobre gelo"""
    c,s=math.cos(a),math.sin(a);W,D,H=.62,.42,.2;k=(R.uniform(.8,1),)*3;caixa('madeira',x,y,z,W,D,.03,a,.006,k)
    for u,v,l,w in((0,D/2,W,.03),(0,-D/2,W,.03)):
        for h in(.03,.12):caixa('madeira',x+c*u-s*v,y+s*u+c*v,z+h,W,.026,.075,a,.004,k)
    for u in(-W/2,W/2):caixa('madeira',x+c*u,y+s*u,z+.03,.026,D,.165,a,.004,k)
    if not peixe:return
    caixa('gelo',x,y,z+.03,W-.05,D-.05,.1,a,.02,(1,1,1))
    for i in range(9):
        for j in range(2):
            u=-W/2+.07+i*.06;v=(j-.5)*.19+R.uniform(-.015,.015);X,Y_=x+c*u-s*v,y+s*u+c*v;d=a+math.pi/2+R.uniform(-.18,.18);C,S=math.cos(d),math.sin(d);m=[]
            for t,l in((-.10,.004),(-.05,.022),(.02,.026),(.07,.012),(.075,.003),(.11,.028)):m.append([V((X+C*t-S*l*math.cos(f),Y_+S*t+C*l*math.cos(f),z+.14+l*.8*math.sin(f)*(t<.1))) for f in(math.pi*k/4 for k in range(5))])
            for A,B in zip(m,m[1:]):
                for k in range(4):q1('peixe',[A[k],B[k],B[k+1],A[k+1]],[(0,0)]*4,((.10,.16,.24),(.34,.42,.48),(.34,.42,.48),(.10,.16,.24))[k] if k in(1,2) else (.62,.68,.70),True)
def rolo(x,y,r=.26,z=.02):
    """cabo enrolado no chão"""
    for k in range(3):corda('corda',x,y,z+.035+.06*k,r-.015*k,.036,int(r*70));
    corda('corda',x,y,z+.035,r-.09,.036,int(r*50))
def vaso(x,y,e=1,flor=None):
    torno('barro',x,y,[(.17*e,.02),(.25*e,.34*e),(.28*e,.35*e),(.28*e,.42*e),(.235*e,.42*e),(.22*e,.36*e),(0,.36*e)],20,(R.uniform(.85,1.1),)*3);folhagem(x,y,.42*e+.3*e,.36*e,int(150*e),flor)
def folhagem(x,y,z,r,n,flor=None,achat=1.,flores=.33):
    for k in range(n):
        d=V((R.gauss(0,1),R.gauss(0,1),R.gauss(.25,.9)*achat)).normalized();p=V((x,y,z))+d*r*R.uniform(.55,1);l=V((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).cross(d).normalized();c=(d+l.cross(d)*R.uniform(-.9,.9)).normalized();s=R.uniform(.06,.11);f=flor and R.random()<flores;k_=R.uniform(.55,1.25)*(.55+.45*max(0,d.z+.4))
        cor=tuple(v*k_ for v in(flor if f else (.055,.145,.03)));s*=.62 if f else 1
        q1('folha',[p-l*s*.1,p+c*s*.6-l*s*.42,p+c*s*1.25,p+c*s*.6+l*s*.42][::1],[(0,0)]*4,cor)
def toldo(x,y,z,w,d,cor):
    """banca de peixe com toldo às riscas"""
    n=int(w/.2)
    for sx in(-1,1):
        for sy,h in((-1,z-.32),(1,z)):caixa('madeira_escura',x+sx*(w/2-.05),y+sy*(d/2-.05),0,.06,.06,h,0,.008)
    for i in range(n):
        a,b=x-w/2+w*i/n,x-w/2+w*(i+1)/n;co=cor if i%2 else (.72,.69,.61);P=[(y-d/2-.12,z-.36),(y-d/6,z-.17),(y+d/2,z)]
        for (u,h),(v,k) in zip(P,P[1:]):q1('pano',[(a,u,h),(b,u,h),(b,v,k),(a,v,k)],[(a,u),(b,u),(b,v),(a,v)],co)
        u,h=P[0];q1('pano',[(a,u,h),((a+b)/2,u-.02,h-.16),(b,u,h)],[(a,0),(b,0),(b,.1)],co)
    caixa('madeira',x,y-.02,.55,w-.2,d-.25,.05,0,.008)
def barco(x,y,ang,cor,faixa,z=-.62,L=4.6,B=.86):
    """barco de pesca de proa levantada, pintado às faixas"""
    ca,sa=math.cos(ang),math.sin(ang);T=lambda p:(x+p[0]*ca-p[1]*sa,y+p[0]*sa+p[1]*ca,z+p[2]);N=22;K=8;am=(.80,.77,.68)
    def sec(t,e=0):
        u=2*t-1;w=(B-e)*max(0,1-abs(u)**2.6)**.62+.012;top=.52+.30*max(0,u)**2.4*2.4+.22*max(0,-u)**2.6;f=-.28+.42*abs(u)**3+(e and .09);return[(u*L/2*(1+.05*s),w*(s**.55),f+(top-f)*s) for s in(k/K for k in range(K+1))]
    for lado in(1,-1):
        for e in(0,.07):
            for i in range(N):
                A,C=sec(i/N,e),sec((i+1)/N,e)
                for k in range(K):
                    co=(cor if k<5 else am if k==5 else faixa if k==6 else am) if e==0 else (.30,.19,.10)
                    p=[(A[k][0],lado*A[k][1],A[k][2]),(C[k][0],lado*C[k][1],C[k][2]),(C[k+1][0],lado*C[k+1][1],C[k+1][2]),(A[k+1][0],lado*A[k+1][1],A[k+1][2])]
                    if (lado>0)==(e==0):p=p[::-1]
                    q1('pintada',[T(v) for v in p],[(v[0],v[2]) for v in p],co,True)
        for i in range(N):   # verdugo
            A,C=sec(i/N)[-1],sec((i+1)/N)[-1];a,b=sec(i/N,.07)[-1],sec((i+1)/N,.07)[-1];p=[(A[0],lado*(A[1]+.03),A[2]+.03),(C[0],lado*(C[1]+.03),C[2]+.03),(b[0],lado*b[1],b[2]+.03),(a[0],lado*a[1],a[2]+.03)];p=p if lado<0 else p[::-1];q1('pintada',[T(v) for v in p],[(v[0],v[1]) for v in p],faixa)
            p=[(A[0],lado*(A[1]+.03),A[2]-.05),(C[0],lado*(C[1]+.03),C[2]-.05),(C[0],lado*(C[1]+.03),C[2]+.03),(A[0],lado*(A[1]+.03),A[2]+.03)];p=p if lado<0 else p[::-1];q1('pintada',[T(v) for v in p],[(v[0],v[2]) for v in p],faixa)
    for i in range(N):   # estrado, acima da linha de água
        lar=lambda t:(sec(t,.07)[4][0],sec(t,.07)[4][1]);(a,b),(c,d)=lar(i/N),lar((i+1)/N);k_=.75+.25*(i%2);q1('madeira',[T((a,-b,.27)),T((c,-d,.27)),T((c,d,.27)),T((a,b,.27))],[(a,-b),(c,-d),(c,d),(a,b)],(k_,)*3)
    for u in(-1.35,-.35,.75):X,Y_,_=T((u,0,0));caixa('madeira',X,Y_,z+.40,.24,1.5 if abs(u)<1 else 1.36,.05,ang,.008)
    for u in(-.9,.2,1.25):
        X,Y_,_=T((u,0,0));caixa('madeira_escura',X,Y_,z+.27,.05,1.0 if u<1 else .8,.04,ang,.006)
    for l in(-1,1):   # remos
        a,b=V(T((-1.7,l*.30,.52))),V(T((1.2,l*.52,.54)));d=(b-a).normalized();s=V((-d.y,d.x,0))
        for w,A,C in((.024,a,b),(.075,a,a+d*.75)):
            for h,o in((.03,1),(-.0,-1)):q('madeira',[A-s*w+V((0,0,h)),C-s*w+V((0,0,h)),C+s*w+V((0,0,h)),A+s*w+V((0,0,h))][::o])
    X,Y_,_=T((-1.75,0,0));rede_(X,Y_,z+.28,.42);X,Y_,_=T((1.6,0,0));rolo(X,Y_,.2,z+.28)
def rede_(x,y,z,r):
    """monte de rede de pesca com boias"""
    n=16
    P=lambda i,j:(x+r*(1-j/5)*(1+.18*math.sin(i*2.1+j))*math.cos(tau*i/n),y+r*(1-j/5)*(1+.18*math.cos(i*1.7+j))*math.sin(tau*i/n),z+r*.55*math.sin(math.pi/2*j/5)*(1+.14*math.sin(i*3.3+j*2)))
    for i in range(n):
        for j in range(5):q1('rede',[P(i,j),P((i+1)%n,j),P((i+1)%n,j+1),P(i,j+1)],[(i*.12,j*.1),(i*.12+.12,j*.1),(i*.12+.12,j*.1+.1),(i*.12,j*.1+.1)],(1,1,1),True)
    for k in range(7):a=R.uniform(0,tau);f=R.uniform(.4,.95);bola('pintada',x+r*f*math.cos(a),y+r*f*math.sin(a),z+r*.6*math.cos(f*1.4)+.02,.055,8,(.62,.13,.03) if k%3 else (.75,.7,.6))
def cabeco(x,y):
    torno('ferro',x,y,[(.2,.02),(.2,.07),(.11,.12),(.095,.34),(.17,.42),(.18,.48),(.12,.53),(0,.54)],18);corda('corda',x,y,.2,.125,.03,12);corda('corda',x,y,.26,.125,.03,12)
def pedras(x,y,n,r,z=-.62):
    """rochas à flor da água, com limo"""
    for k in range(n):
        a=R.uniform(0,tau);d=r*R.random()**.6;e=R.uniform(.22,.62)*(1.15-d/r*.5);cx,cy=x+d*math.cos(a),y+d*math.sin(a)*.7;fs=[R.uniform(0,9) for _ in range(4)];N,F=14,8
        def P(i,j):
            t=tau*i/N;f=math.pi*j/F;v=V((math.sin(f)*math.cos(t),math.sin(f)*math.sin(t),math.cos(f)));k_=1+.20*math.sin(v.x*3+fs[0])+.16*math.sin(v.y*4+fs[1])+.12*math.sin(v.z*5+fs[2]+v.x*4);return(cx+v.x*e*k_,cy+v.y*e*k_,z+v.z*e*.8*k_)
        for i in range(N):
            for j in range(F):
                p=[P(i,j+1),P(i+1,j+1),P(i+1,j),P(i,j)];h=p[2][2];co=(.20,.25,.15) if h<-.42 else (.44,.47,.48);q1('pedra',p,[(i*e*.4,j*e*.4),(i*e*.4+e*.4,j*e*.4),(i*e*.4+e*.4,j*e*.4+e*.4),(i*e*.4,j*e*.4+e*.4)],co,True)
B=1.95
for x in(2.6,9.2,21.6,30.2):barril(x,B);barril(x+.72,B+.14);barril(x+.3,B+.62,0,.92)
toldo(6.9,2.75,1.75,2.1,1.0,(.05,.13,.34));toldo(24.2,2.75,1.75,2.1,1.0,(.60,.17,.03));toldo(-2.9,2.75,1.75,1.9,1.0,(.45,.05,.05));toldo(34.4,2.75,1.75,1.9,1.0,(.05,.24,.16))
for cx in(6.9,24.2,-2.9,34.4):
    for k in(-.62,.04,.7):caixote(cx+k,2.62,R.uniform(-.06,.06),True,.6)
    caixote(cx-1.5,2.0,R.uniform(-.4,.4),True);caixote(cx-1.47,2.0,R.uniform(-.4,.4),True,.23);caixote(cx+1.45,1.85,R.uniform(-.5,.5),True)
for x in(.6,13.2,19.0,27.6):rede_(x,1.85,.02,.46);rolo(x+.85,1.7)
for x in(-6,-2,2,6,10,13.4,18.6,22,26,30,34,38):cabeco(x,1.38)
for i,x in enumerate(xs):   # vasos à porta
    f=((.62,.05,.10),(.70,.22,.02),(.55,.06,.34),(.75,.62,.50))[i%4]
    for s in(-1,1):vaso(x+s*.62*(1 if i%2 else 1.45),3.32,.78+.2*(i%3==0),f)
def fio(n,a,b,g_,cor=(1,1,1)):
    """varão fino entre dois pontos"""
    a,b=V(a),V(b);d=(b-a).normalized();u=d.orthogonal().normalized();v=d.cross(u);c=[u*g_*math.cos(tau*k/5)+v*g_*math.sin(tau*k/5) for k in range(5)]
    for k in range(5):q1(n,[a+c[k],a+c[(k+1)%5],b+c[(k+1)%5],b+c[k]],[(0,0)]*4,cor,True)
def vela(cor):
    """mastro com vela latina, para um barco virado para +x"""
    fio('madeira_escura',(.35,0,.1),(.25,0,3.3),.045);A,B,C=V((1.75,.10,1.0)),V((-1.1,-.10,3.9)),V((-1.55,.30,.85));fio('madeira_escura',A-(B-A)*.03,B+(B-A)*.03,.032);N=10
    P=lambda i,j:A.lerp(B,i/N).lerp(C,j/N)+V((0,1,0))*.42*math.sin(math.pi*min(1,j/N*1.05))*math.sin(math.pi*(i+.5)/(N+1))
    for i in range(N):
        for j in range(N):
            co=cor if i in(4,5) else (.80,.75,.63);m_=[P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)];q1('vela',m_ if j<N-1 else m_[:3],[(j/N*.5,0),(j/N*.5,0),((j+1)/N*.5,0),((j+1)/N*.5,0)][:4 if j<N-1 else 3],co,True)
    fio('corda',C,(-2.0,.2,.5),.014);fio('corda',(.25,0,3.25),(2.05,0,.75),.012);fio('corda',(.25,0,3.25),(-.4,.75,.45),.012);fio('corda',(.25,0,3.25),(-.4,-.75,.45),.012)
def ave(n,P,asas):
    """gaivota: corpo afuselado, bico, cauda e asas. asas='abertas' leva em UV.x a distância ao corpo, para o sombreador as bater"""
    F=8;g_=1.0 if asas=='abertas' else 1.28;perfil=((-.30,.012,.0),(-.22,.045*g_,.0),(-.08,.075*g_,.0),(.06,.072*g_,.01),(.15,.050*g_,.04),(.20,.056*g_,.07),(.25,.046*g_,.07),(.285,.016,.06));br=(.86,.87,.86);cz=(.42,.47,.52);pt=(.05,.05,.06)
    an=[[P(x,r*math.cos(tau*k/F),z+r*math.sin(tau*k/F)) for k in range(F)] for x,r,z in perfil]
    for a,b in zip(an,an[1:]):
        for k in range(F):q1(n,[a[k],b[k],b[(k+1)%F],a[(k+1)%F]],[(0,0)]*4,br,True)
    q1(n,[P(-.24,-.03,.02),P(-.24,.03,.02),P(-.40,.075,.0),P(-.40,-.075,.0)],[(0,0)]*4,br)
    for k in range(4):q1(n,[P(.275,.016*math.cos(tau*k/4),.06+.016*math.sin(tau*k/4)),P(.275,.016*math.cos(tau*(k+1)/4),.06+.016*math.sin(tau*(k+1)/4)),P(.38,0,.045)],[(0,0)]*3,(.75,.36,.03))
    for l in(1,-1):
        if asas=='abertas':
            S=((.04,.10,-.10),(.22,.14,-.07),(.42,.10,-.06),(.60,.0,-.10),(.72,-.10,-.14))
            for (y0,a0,b0),(y1,a1,b1) in zip(S,S[1:]):
                p=[P(b0,l*y0,.04),P(a0,l*y0,.05),P(a1,l*y1,.05),P(b1,l*y1,.04)];q1(n,p[::l],[(l*y0/.72,0),(l*y0/.72,0),(l*y1/.72,0),(l*y1/.72,0)][::l],pt if y1>.7 else cz,True)
        else:   # asas dobradas sobre as costas, com as pontas pretas a passar a cauda
            q1(n,[P(.09,l*.075,.055),P(.0,l*.108,.0),P(-.24,l*.055,.005),P(-.22,l*.004,.07),P(.02,l*.004,.104)][::l],[(0,0)]*5,cz,True)
            q1(n,[P(-.22,l*.004,.07),P(-.24,l*.055,.005),P(-.44,l*.012,.03)][::l],[(0,0)]*3,pt)
    if asas!='abertas':
        for l in(1,-1):fio(n,P(.0,l*.03,-.06),P(.01,l*.03,-.17),.007,(.75,.36,.03))
def gaivota(x,y,z,a,e=1.25):
    c,s=math.cos(a)*e,math.sin(a)*e;ave('pena',lambda u,v,w:V((x+u*c-v*s,y+u*s+v*c,z+(w+.17)*e)),'fechadas')
def pontao(x0,x1,y,larg=1.05):
    """pontão de madeira sobre estacas"""
    n=round(abs(x1-x0)/.19);a,b=min(x0,x1),max(x0,x1)
    for k in range(n):caixa('madeira',a+(b-a)*(k+.5)/n,y+R.uniform(-.03,.03),-.08+R.uniform(-.006,.008),(b-a)/n-.016,larg,.06,R.uniform(-.01,.01),.01)
    for s in(-1,1):
        caixa('madeira_escura',(a+b)/2,y+s*(larg/2-.12),-.2,b-a,.1,.12)
        for k in range(3):X=a+.14+(b-a-.5)*k/2;torno('madeira_escura',X,y+s*(larg/2+.02),[(.09,-2.2),(.085,.30+.05*(k%2)),(.05,.36+.05*(k%2)),(0,.36+.05*(k%2))],10);corda('corda',X,y+s*(larg/2+.02),.14,.10,.022,9)
def pilar(x,y):
    """pilar de canto com lanterna"""
    caixa('pedra_lisa',x,y,.08,.34,.34,.52,0,.03);caixa('pedra_lisa',x,y,.60,.42,.42,.08,0,.025);torno('ferro',x,y,[(.13,.68),(.06,.72),(.05,.78),(.10,.80)],8);torno('candeeiro',x,y,[(.085,.80),(.115,1.04)],6,liso=False);torno('ferro',x,y,[(.16,1.04),(.09,1.13),(.03,1.17),(0,1.24)],6,liso=False)
def floreira(x,y,L,flor,ang=0):
    """floreira de pedra encostada ao rebordo, com flores a cair"""
    c,s=math.cos(ang),math.sin(ang);caixa('pedra_lisa',x,y,.09,L,.32,.22,ang,.03);n=round(L/.26)
    for k in range(n):u=(k+.5)/n*L-L/2;folhagem(x+c*u,y+s*u,.36,.24,70,flor,1.,.62)
def grinalda(a,b,desce,n=15):
    """fio de bandeirolas de arraial"""
    a,b=V(a),V(b);co=((.62,.04,.04),(.80,.62,.10),(.04,.22,.52),(.80,.77,.68),(.05,.34,.14));P=lambda t:a.lerp(b,t)-V((0,0,1))*desce*4*t*(1-t);l=(b-a).normalized()
    for k in range(n):
        p,w=P(k/n),P((k+1)/n);fio('corda',p,w,.009);m_=(p+w)/2;q1('festa',[m_-l*.11,m_+l*.11,m_-V((0,0,.27))],[(0,0),(0,0),(1,0)],co[k%5])
def boia(x,y,cor):bola('pintada',x,y,-.40,.17,14,cor);torno('pintada',x,y,[(.05,-.26),(.03,-.02),(0,0)],8,(.75,.7,.6))
# rebordo das ilhas: pilares com lanterna, floreiras e pontões
R.seed(11)
for x0,x1 in((0,15),(17,32)):
    for x in(x0-.2,x1+.2):
        for z in(-.2,14.2):pilar(x,Y(z))
FL=((.66,.05,.22),(.72,.24,.03),(.60,.05,.42),(.78,.68,.60))
for i,x in enumerate((1.9,9.6,22.4,30.1)):floreira(x,Y(-.2),1.7,FL[i%4])
for i,(x,z) in enumerate(((-.2,10.3),(32.2,10.3),(-.2,12.2),(32.2,12.2))):floreira(x,Y(z),1.3,FL[(i+1)%4],math.pi/2)
for s,X in((1,lambda x:x),(-1,lambda x:32-x)):
    pontao(X(-.42),X(-2.9),Y(3.5));barril(X(-1.0),Y(3.3),-.02,.72);caixote(X(-1.75),Y(3.72),.2*s,True,-.02);rolo(X(-2.35),Y(3.35),.2,-.02);gaivota(X(-2.72),Y(3.72),-.02,2.2 if s>0 else .7)
    gaivota(X(-1.5),Y(11.2),-.18,-.6 if s>0 else -2.4);gaivota(X(8.2),Y(-.95),.10,-1.2*s);gaivota(X(3.4),Y(14.25),.10,-.9*s);gaivota(X(5.1),Y(14.2),.10,-2.0*s)
    boia(X(2.2),Y(16.2),(.62,.13,.03));boia(X(-2.3),Y(7.3),(.62,.13,.03));fio('corda',(X(-1.35),Y(2.95),.2),(X(-1.0),Y(2.25),.0),.014)
# arraial entre os candeeiros e as fachadas
po=(-7,-1,5,11.5,20.4,26,32,38)
for a,b in zip(po,po[1:]):grinalda((a,Y(-1.9),2.62),(b,Y(-1.9),2.62),.42,round((b-a)/.42))
for a,b in((-1,-2.6),(5,4.9),(11.5,12),(20.4,20.2),(26,27.6),(32,31.4)):grinalda((a,Y(-1.9),2.62),(b,Y(-3.58),3.05),.12,5)
R.seed(23);pedras(-1.2,-11.4,11,.9);pedras(33.3,-11.4,11,.9);pedras(-1.8,-8.6,6,.6);pedras(33.8,-8.6,6,.6);pedras(3.6,-15.7,7,.75,-.5);pedras(29.5,-15.6,7,.75,-.5)
# barcos à parte, porque balançam: a linha de água fica em z=0
for k,(c,f) in enumerate((((.035,.13,.33),(.68,.36,.04)),((.42,.045,.035),(.70,.42,.05)))):G='barco_%d'%k;barco(0,0,0,c,f,-.2)
for k,(c,f,v) in enumerate((((.03,.12,.36),(.75,.70,.58),(.03,.10,.38)),((.55,.17,.03),(.75,.70,.58),(.62,.20,.03)))):G='veleiro_%d'%k;barco(0,0,0,c,f,-.2);vela(v)
G='voo';ave('gaivota',lambda u,v,w:V((u,v,w)),'abertas')
G='fixo'
def ocluir():
    """luz tapada pela geometria vizinha, calculada aqui e guardada na cor dos vértices: não custa nada ao jogo"""
    raios=[]
    for k in range(40):f=(k+.5)/40;a=k*2.399963;r=math.sqrt(f);raios.append((r*math.cos(a),r*math.sin(a),math.sqrt(1-f)))
    grupos={}
    for (gr,_),m in ms.items():grupos.setdefault(gr,[]).append(m)
    def arvore(l,des=None):
        v=[];f=[]
        for gr,(dx,dy),rot in l:
            for m in grupos[gr]:
                if m.n in('folha','vidro','candeeiro','festa','vela','gaivota'):continue
                i=len(v);v+=[(rot*p[0]+dx,rot*p[1]+dy,p[2]) for p in m.v];f+=[tuple(k+i for k in t) for t in m.f]
        if des:i=len(v);v+=des;f.append(tuple(range(i,i+len(des))))
        return BVHTree.FromPolygons(v,f)
    base=[(-6,-6,0),(6,-6,0),(6,6,0),(-6,6,0)]
    for gr,l in grupos.items():
        if gr.startswith('bandeira'):continue
        if gr=='fixo':t=arvore([('fixo',(0,0),1)]+[(p+'_'+c,(x if c=='a' else 32-x,-z),1 if c=='a' else -1) for c in 'ab' for p,x,z in(('guarita',6,2.5),('guarita',6,11.5),('castelo',2.5,7))])
        elif gr.startswith(('barco','veleiro','rabelo','voo')):t=arvore([(gr,(0,0),1)])
        else:t=arvore([(gr,(0,0),1)],base)
        alc=2.2 if gr=='fixo' else 1.5
        for m in l:
            if m.n in('folha','vidro','candeeiro','pedra_molhada','gelo','festa','vela','gaivota'):continue
            feito={};c=0;so=2 if m.n.startswith('telha') else 1
            for fa,ps in enumerate(m.f):
                P_=[V(m.v[i]) for i in ps];n=(P_[1]-P_[0]).cross(P_[-1]-P_[0])
                if n.length<1e-9:n=(P_[2]-P_[1]).cross(P_[0]-P_[1])
                n=n.normalized() if n.length>1e-12 else V((0,0,1));u=n.orthogonal().normalized();w=n.cross(u);meio=sum(P_,V())/len(P_)
                for i in ps if so==1 else ps[:1]:
                    p=V(m.v[i]);ch=(round(p.x,2),round(p.y,2),round(p.z,2),round(n.x,1),round(n.y,1),round(n.z,1));k=feito.get(ch)
                    if k is None:
                        o=p.lerp(meio,.08)+n*.012;s=0
                        for a,b,z in raios:
                            h=t.ray_cast(o,u*a+w*b+n*z,alc)
                            if h[0] is None:s+=1
                            else:s+=.55*(h[3]/alc)**1.2
                        k=feito[ch]=s/len(raios)
                    if so==1:m.o[i]=k
                    else:
                        for i2 in ps:m.o[i2]=k
def escurecer(c,o):
    o=min(1,.20+.92*o);return(c[0]*o**1.0,c[1]*o**1.10,c[2]*o**1.22)   # a sombra de contacto é quente
for m in ms.values():m.o=[1.]*len(m.v)
UM={'madeira':(.34,.20,.11),'madeira_escura':(.13,.085,.055),'corda':(.50,.37,.21),'rede':(.09,.20,.17)}
for (gr,n),m in list(ms.items()):   # nos barcos, tudo menos a vela vai num só material: cada barco são dois desenhos
    if gr.startswith(('barco','veleiro')) and n in UM:
        d=ms.setdefault((gr,'pintada'),M('pintada'));i=len(d.v);d.v+=m.v;d.f+=[tuple(k+i for k in t) for t in m.f];d.uv+=m.uv;d.liso+=m.liso;d.c+=[tuple(a*b for a,b in zip(c,UM[n])) for c in m.c];d.o+=m.o;del ms[gr,n]
import time;t0=time.time();ocluir();print('oclusão %.0f s'%(time.time()-t0))
for m in ms.values():m.c=[escurecer(c,o) for c,o in zip(m.c,m.o)]
pais={}
for (gr,_),m in ms.items():
    if gr not in pais:
        e=bpy.data.objects.new(gr,None);bpy.context.collection.objects.link(e);pais[gr]=e
    me=bpy.data.meshes.new(m.n);me.from_pydata(m.v,[],m.f);ul=me.uv_layers.new(name='UV');ul.data.foreach_set('uv',[c for u in m.uv for c in u]);ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER');ca.data.foreach_set('color',[c for k in m.c for c in(*k,1)]);me.polygons.foreach_set('use_smooth',m.liso)
    ob=bpy.data.objects.new(gr+'__'+m.n,me);ob.parent=pais[gr];bpy.context.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    if any(m.liso):
        bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0004,use_sharp_edge_from_normals=False);bpy.ops.object.mode_set(mode='OBJECT')
        me.set_sharp_from_angle(angle=.7)
    mt=bpy.data.materials.get(m.n) or bpy.data.materials.new(m.n);me.materials.append(mt)
print({k:len(m.f) for k,m in ms.items()})
bpy.ops.export_scene.gltf(filepath=SAIDA,export_yup=True,export_vertex_color='ACTIVE',export_tangents=False)
