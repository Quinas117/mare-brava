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
def guarita(t,x,y):
    torno('pedra',x,y,[(1.22,0),(1.2,.25),(1.08,.62),(1.02,.70)]);torno('pedra_lisa',x,y,[(1.02,.70),(1.09,.72),(1.09,.82),(.99,.85)])
    torno('cal',x,y,[(.98,.85),(.93,2.35)]);torno('azulejo_'+t,x,y,[(.985,1.05),(.972,1.45)]);torno('pedra_lisa',x,y,[(.94,2.35),(1.06,2.42),(1.12,2.52),(1.2,2.58),(1.2,2.70),(1.05,2.72)])
    for k in range(16):a=tau*k/16;caixa('pedra_lisa',x+1.03*math.cos(a),y+1.03*math.sin(a),2.28,.2,.11,.26,a)
    torno('cal',x,y,[(1.02,2.72),(1.02,3.0)]);cone(t,x,y,2.98,1.3,1.15)
    for a in(-math.pi/2,0,math.pi/2,math.pi):janela(x+.945*math.cos(a),y+.945*math.sin(a),1.6,a,.32,.6)
    for k in range(26):a=tau*k/26+R.uniform(-.05,.05);caixa('pedra',x+1.27*math.cos(a),y+1.27*math.sin(a),-.02,R.uniform(.18,.3),R.uniform(.24,.34),R.uniform(.12,.3),a,.035)
def castelo(t,x,y,f=1):
    global G
    a=1.55
    caixa('pedra',x,y,0,2*a+.36,2*a+.36,.5,0,.06,(1,1,1));caixa('cal',x,y,.5,2*a,2*a,2.4,0,.02,(1,1,1));caixa('pedra_lisa',x,y,2.9,2*a+.22,2*a+.22,.16,0,.04,(1,1,1));caixa('azulejo_'+t,x,y,2.38,2*a+.03,2*a+.03,.42,0,.005,(1,1,1))
    for k in range(6):
        u=-a+.18+(2*a-.36)*k/5
        for s in(-1,1):caixa('cal',x+u,y+s*(a-.05),3.06,.32,.2,.42);caixa('cal',x+s*(a-.05),y+u,3.06,.2,.32,.42);caixa('pedra_lisa',x+u,y+s*(a-.05),3.48,.36,.25,.07);caixa('pedra_lisa',x+s*(a-.05),y+u,3.48,.25,.36,.07)
    caixa('cal',x,y,3.0,1.6,1.6,1.2,0,.02,(1,1,1));caixa('pedra_lisa',x,y,4.2,1.8,1.8,.12)
    for sx in(-1,1):
        for sy in(-1,1):
            X,Y=x+sx*a,y+sy*a;torno('pedra',X,Y,[(.74,0),(.72,.3),(.62,.6)],32);torno('cal',X,Y,[(.6,.6),(.56,3.0)],32);torno('azulejo_'+t,X,Y,[(.60,1.0),(.59,1.3)],32);torno('pedra_lisa',X,Y,[(.56,3.0),(.66,3.08),(.74,3.18),(.74,3.28),(.6,3.3)],32);cone(t,X,Y,3.28,.84,.95)
            for w in(-math.pi/2,0 if f>0 else math.pi):janela(X+.565*math.cos(w),Y+.565*math.sin(w),2.0,w,.2,.42)
    # telhado central em quatro águas
    H=.85;L=.98
    for k in range(4):
        w=k*math.pi/2;ra=V((math.cos(w),math.sin(w),0));lado=V((-ra.y,ra.x,0));C=V((x,y,4.3));q('telha_'+t,[C+ra*L-lado*L,C+ra*L+lado*L,C+V((0,0,H))],None,tuple(c*.4 for c in CT[t]));ao=(V((0,0,H))-ra*L).normalized();cima=(ra*H+V((0,0,L))).normalized()
        for i in range(8):
            r=L*(1-i/8);n=int(2*r/.14)
            for j in range(n):telha('telha_'+t,C+ra*r+V((0,0,H*i/8))+lado*((j-(n-1)/2)*.14),ao,lado,cima,.21,.072,ct(t))
    ang=-math.pi/2;janela(x,y-a-.005,.5,ang,.9,1.45,'madeira');janela(x+f*a+f*.005,y,.5,0 if f>0 else math.pi,.9,1.45,'madeira')
    for s in(-.75,.75):janela(x+s,y-a,1.55,ang,.26,.55)
    for k in range(3):caixa('pedra_lisa',x,y-a-.38-.22*(k),0,1.6-.1*k,.3,.42-.14*k,0,.025)
    for k in range(3):caixa('pedra_lisa',x+f*(a+.38+.22*k),y,0,.3,1.6-.1*k,.42-.14*k,0,.025)
    caixa('madeira_escura',x,y,5.1,.06,.06,1.5,0,.01);G='bandeira_'+t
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
G='fixo';Y=lambda z:-z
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
