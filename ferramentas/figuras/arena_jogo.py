import bpy,math,random
from mathutils import Vector as V,Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
R=random.Random(4);tau=2*math.pi;ms={}
class M:   # malha acumulada por material, com uv em metros e cor por vértice
    def __init__(s,n):s.n=n;s.v=[];s.f=[];s.uv=[];s.c=[];s.liso=[]
G='fixo'
def g(n):return ms.setdefault((G,n),M(n))
def q(n,ps,uv=None,cor=(1,1,1),liso=False):
    m=g(n);i=len(m.v);m.v+=[tuple(p) for p in ps];m.f.append(tuple(range(i,i+len(ps))));m.liso.append(liso)
    if uv is None:
        a=V(ps[1])-V(ps[0]);nn=a.cross(V(ps[-1])-V(ps[0])).normalized();k=max(range(3),key=lambda t:abs(nn[t]));uv=[((p[1],p[2]) if k==0 else (p[0],p[2]) if k==1 else (p[0],p[1])) for p in ps]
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
CC={'a':(.012,.055,.27),'b':(.50,.12,.03)}
def bola(n,x,y,z,r,seg=12,cor=(1,1,1)):torno(n,x,y,[(r*math.sin(math.pi*k/8)+1e-5*(k in(0,8)),z-r*math.cos(math.pi*k/8)) for k in range(9)],seg,cor)
def cupula(t,x,y,z,r,h,n,ate=1.45,seg=6):
    """cúpula de gomos, com uma nervura dourada em cada junta"""
    m='cupula_'+t;N=n*seg;F=10
    def P(k,i,mais=0):
        a=tau*k/N;f=ate*i/F;g_=abs(math.sin(math.pi*k/seg))**.7;rr=r*math.cos(f)*(1-.10*(1-g_))+mais;return(x+rr*math.cos(a),y+rr*math.sin(a),z+h*math.sin(f)+mais*.5)
    for i in range(F):
        for k in range(N):q(m,[P(k,i),P(k+1,i),P(k+1,i+1),P(k,i+1)],[(k*.1,i*.1),(k*.1+.1,i*.1),(k*.1+.1,i*.1+.1),(k*.1,i*.1+.1)],CC[t],True)
    for j in range(n):
        a=tau*j/n;l=V((-math.sin(a),math.cos(a),0))*(.026+.012*r)
        for i in range(F-1):
            A,B=V(P(j*seg,i,.03)),V(P(j*seg,i+1,.03));k0=1-.55*i/F;k1=1-.55*(i+1)/F;q('ouro',[A-l*k0,A+l*k0,B+l*k1,B-l*k1],None,(1,1,1),True)
def remate(x,y,z,e=1):
    torno('ouro',x,y,[(.13*e,z-.05*e),(.10*e,z+.03*e),(.04*e,z+.07*e),(.04*e,z+.12*e)],14);bola('ouro',x,y,z+.2*e,.095*e);torno('ouro',x,y,[(.035*e,z+.27*e),(0,z+.52*e)],8)
def ameia(t,x,y,z,a,l,h,g_=.2):
    caixa('cal',x,y,z,g_,l,h,a,.02,(1,1,1));caixa('pedra_lisa',x,y,z+h,g_+.08,l+.08,.07,a,.02);caixa('cupula_'+t,x,y,z+h+.07,g_,l,.07,a,.03,CC[t])
def guarita(t,x,y):
    torno('pedra',x,y,[(1.2,0),(1.16,.2),(1.02,.46)]);torno('pedra_lisa',x,y,[(1.0,.46),(1.05,.48),(1.05,.56),(.96,.6)])
    torno('cal',x,y,[(.95,.6),(.9,1.62)]);torno('azulejo_'+t,x,y,[(.945,.74),(.93,1.06)]);torno('ouro',x,y,[(.93,1.08),(.965,1.1),(.965,1.14),(.925,1.16)])
    torno('pedra_lisa',x,y,[(.9,1.55),(1.02,1.66),(1.16,1.74),(1.2,1.8),(1.2,1.9),(1.0,1.92),(0,1.92)]);torno('azulejo_'+t,x,y,[(.86,1.925),(.0,1.93)],40)
    for k in range(14):a=tau*k/14;caixa('pedra_lisa',x+.99*math.cos(a),y+.99*math.sin(a),1.42,.22,.12,.26,a)
    for k in range(10):a=tau*(k+.5)/10;ameia(t,x+1.08*math.cos(a),y+1.08*math.sin(a),1.9,a,.4,.3)
    torno('cal',x,y,[(.5,1.92),(.48,2.42)],32);torno('pedra_lisa',x,y,[(.48,2.40),(.6,2.46),(.62,2.54),(.5,2.56)],32)
    for a in(-math.pi/2,0,math.pi/2,math.pi):janela(x+.5*math.cos(a),y+.5*math.sin(a),2.0,a,.18,.34)
    cupula(t,x,y,2.54,.6,.62,8);remate(x,y,3.14,.9)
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
    caixa('pedra',x,y,0,2*a+.4,2*a+.4,.5,0,.06,(1,1,1));caixa('pedra_lisa',x,y,.5,2*a+.2,2*a+.2,.1,0,.03,(1,1,1));caixa('cal',x,y,.5,2*a,2*a,1.75,0,.02,(1,1,1));caixa('azulejo_'+t,x,y,1.72,2*a+.03,2*a+.03,.4,0,.005,(1,1,1));caixa('ouro',x,y,2.13,2*a+.1,2*a+.1,.06,0,.02,(1,1,1));caixa('pedra_lisa',x,y,2.19,2*a+.26,2*a+.26,.14,0,.04,(1,1,1));caixa('azulejo_'+t,x,y,2.33,2*a-.3,2*a-.3,.012,0,.004,(1,1,1))
    for k in range(4):
        u=-.84+1.68*k/3
        for w in range(4):an=w*math.pi/2;c,s=math.cos(an),math.sin(an);ameia(t,x+c*a-s*u,y+s*a+c*u,2.33,an,.32,.28)
    for sx in(-1,1):
        for sy in(-1,1):
            X,Y=x+sx*a,y+sy*a;torno('pedra',X,Y,[(.72,0),(.7,.3),(.6,.6)],32);torno('cal',X,Y,[(.56,.6),(.53,2.75)],32);torno('azulejo_'+t,X,Y,[(.565,1.72),(.56,2.12)],32);torno('ouro',X,Y,[(.55,2.13),(.6,2.15),(.6,2.19),(.55,2.21)],32);torno('pedra_lisa',X,Y,[(.53,2.7),(.64,2.8),(.72,2.9),(.72,3.0),(.55,3.02)],32);cupula(t,X,Y,3.0,.64,.8,8);remate(X,Y,3.8,1.0)
            for w in(-math.pi/2,0 if f>0 else math.pi):janela(X+.55*math.cos(w),Y+.55*math.sin(w),1.0,w,.2,.46);janela(X+.54*math.cos(w),Y+.54*math.sin(w),2.28,w,.16,.34)
    # torre central
    torno('pedra_lisa',x,y,[(1.14,2.33),(1.14,2.45),(1.02,2.5)]);torno('cal',x,y,[(1.0,2.5),(.97,3.9)]);torno('azulejo_'+t,x,y,[(.995,3.5),(.985,3.74)]);torno('ouro',x,y,[(.985,3.75),(1.03,3.77),(1.03,3.82),(.98,3.84)]);torno('pedra_lisa',x,y,[(.97,3.84),(1.1,3.93),(1.24,4.0),(1.24,4.1),(1.02,4.12)])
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
            P=lambda i,j:(x+(.03+i*.095),y+.09*math.sin(i*.75+j*.15)*min(1,i/3),j*.17-.0035*i*i);u=[P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)];q('bandeira_'+t,u,[(i/12,j/4)]*4,(1,1,1),True)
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
    q('chao',[(x0,Y(14),0),(x1,Y(14),0),(x1,Y(0),0),(x0,Y(0),0)],[(x0/32,1),(x1/32,1),(x1/32,0),(x0/32,0)])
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
    q('calcada',[(x0,Y(-1.1),.02),(x1,Y(-1.1),.02),(x1,Y(-14),.02),(x0,Y(-14),.02)]);n=int((x1-x0)/1.1)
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
for x,k in((3,0),(9.6,1),(22,2),(29.4,0)):   # barris e caixas
    for j in range(2):
        X=x+j*.8;y=Y(-1.95)+j*.12;torno('madeira',X,y,[(.25,.02),(.31,.25),(.325,.42),(.31,.6),(.25,.82),(.24,.8),(0,.8)],24)
        for z,r in((.12,.285),(.28,.322),(.56,.322),(.72,.285)):torno('ferro',X,y,[(r,z),(r+.008,z+.005),(r+.008,z+.045),(r,z+.05)],24)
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
bpy.ops.export_scene.gltf(filepath='/home/user/amostra/figuras/arena.glb',export_yup=True,export_vertex_color='ACTIVE',export_tangents=False)
