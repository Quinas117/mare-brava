"""Vulcão dos Açores: torres de basalto, lava, cone, hortênsias e fumarolas. Corre dentro de arenas_3_4.py."""
BA=(1,1,1);HO=((.10,.22,.72),(.16,.30,.80),(.34,.20,.66),(.62,.30,.58),(.70,.72,.80))
def torre_b(t,x,y,z0,h,r):
    """torre de basalto debruada a branco, com brasas nas juntas do pé"""
    torno('basalto',x,y,[(r*1.22,z0),(r*1.12,z0+.28),(r*1.0,z0+.55)],36);torno('basalto',x,y,[(r,z0+.5),(r*.93,z0+h)],36);torno('caia',x,y,[(r*1.04,z0+.50),(r*1.05,z0+.56),(r*1.04,z0+.64),(r*.98,z0+.66)],36,BR)
    torno('cupula_'+t,x,y,[(r*.985,z0+h*.66),(r*.970,z0+h*.66+.24)],36,CC[t]);torno('caia',x,y,[(r*.92,z0+h-.08),(r*1.16,z0+h+.06),(r*1.16,z0+h+.18),(r*.7,z0+h+.2)],36,BR)
import heapq,numpy as np
def juntas(passo=.0125,c=.155):
    """distância de cada ponto do chão à junta mais perto entre duas pedras: as mesmas pedras que celulas() pinta em chao_3_4.py"""
    nx,ny=int(15/c)+6,int(14/c)+6;jit=np.random.default_rng(6).uniform(.22,.78,(ny,nx,2));x,z=np.meshgrid(np.arange(0,15,passo),np.arange(0,14,passo));u,v=x/c+2,z/c+2;ix,iy=u.astype(int),v.astype(int);m1=np.full(x.shape,1e9);m2=m1.copy()
    for dx in(-1,0,1):
        for dy in(-1,0,1):a,b=np.clip(ix+dx,0,nx-1),np.clip(iy+dy,0,ny-1);D=np.cbrt(np.abs(u-a-jit[b,a,0])**3+np.abs(v-b-jit[b,a,1])**3);m2=np.minimum(m2,np.maximum(m1,D));m1=np.minimum(m1,D)
    return m2-m1
def rachas():
    """rachas de lava que saem de baixo das torres e seguem as juntas da calçada. São do chão: ficam quando a torre cai"""
    e=.0125;J=juntas(e);S=random.Random(3);H,L_=J.shape
    def junto(x,z):
        i,j=int(z/e),int(x/e);k=8;a,b=max(0,i-k),max(0,j-k);w=J[a:i+k,b:j+k];p=np.unravel_index(w.argmin(),w.shape);return a+int(p[0]),b+int(p[1])
    def caminho(A,B):
        fila=[(0.,A)];g_={A:0.};de={}
        while fila:
            d,p=heapq.heappop(fila)
            if p==B:break
            if d>g_[p]:continue
            for di,dj in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                n=(p[0]+di,p[1]+dj)
                if not(0<=n[0]<H and 0<=n[1]<L_):continue
                k=d+math.hypot(di,dj)*(.05+float(J[n]))
                if k<g_.get(n,1e9):g_[n]=k;de[n]=p;heapq.heappush(fila,(k,n))
        r=[B]
        while r[-1]!=A:r.append(de[r[-1]])
        r=[(j*e,i*e) for i,j in r[::-1]];r=r[::4]+[r[-1]];return [r[0]]+[tuple((a+2*b+c)/4 for a,b,c in zip(*t)) for t in zip(r,r[1:],r[2:])]+[r[-1]]
    def fita(pt,larg):
        n=len(pt)-1;B=[]
        for i,(x,z) in enumerate(pt):
            (a,b),(c,d)=pt[max(0,i-1)],pt[min(n,i+1)];l=math.hypot(c-a,d-b) or 1;w=larg*min(1,1.6*(1-i/n))*(1+.22*math.sin(i*1.7+x*9));B.append(((x-(d-b)/l*w,z+(c-a)/l*w),(x+(d-b)/l*w,z-(c-a)/l*w)))
        for (a,b),(c,d) in zip(B,B[1:]):
            for X in(lambda x:x,lambda x:32-x):
                p=[(X(x),Y(z),.010) for x,z in(a,c,d,b)];uv=[(0,0),(0,1),(1,1),(1,0)];up=(V(p[1])-V(p[0])).cross(V(p[2])-V(p[0])).z+(V(p[2])-V(p[0])).cross(V(p[3])-V(p[0])).z>0;q1('lava_rio',p if up else p[::-1],uv if up else uv[::-1],BR)
    def racha(cx,cz,a,r0,r1,larg):
        P=lambda r,a:(cx+r*math.cos(a),cz+r*math.sin(a));x,z=P(r1,a+S.uniform(-.16,.16))
        if not(.15<x<14.8 and .15<z<13.8):return
        p=caminho(junto(*P(r0,a)),junto(x,z));fita(p,larg)
        if len(p)>12:   # um ramo a meio
            i=len(p)*3//5;x,z=p[i];b=a+S.choice((-1,1))*S.uniform(.7,1.1);l=S.uniform(.22,.38);fita(caminho(junto(x,z),junto(x+l*math.cos(b),z+l*math.sin(b))),larg*.62)
    for z in(2.5,11.5):
        for k in range(9):racha(6,z,tau*k/9+S.uniform(-.2,.2),.95,S.uniform(1.6,2.05),.046)
    for k in range(4):   # no castelo, entre os degraus e os torreões
        for d in(-.42,.42,.785):racha(2.5,7,tau*k/4+d+S.uniform(-.05,.05),1.5,S.uniform(2.45,2.8)+.45*(d>.7),.05)
def guarita_(t):
    torre_b(t,0,0,0,2.0,.96)
    for w in(-math.pi/2,0,math.pi/2,math.pi):janela(.95*math.cos(w),.95*math.sin(w),.82,w,.24,.44,'luzquente')
    for k in range(8):a=tau*(k+.5)/8;caixa('basalto',1.0*math.cos(a),1.0*math.sin(a),2.14,.2,.40,.28,a,.03,BA);caixa('caia',1.0*math.cos(a),1.0*math.sin(a),2.41,.25,.45,.08,a,.02,BR)
    torno('caia',0,0,[(.66,2.18),(.64,2.55)],30,BR);torno('basalto',0,0,[(.64,2.52),(.74,2.58),(.74,2.66),(.5,2.67)],30);cupula(t,0,0,2.64,.70,.78,8);remate(0,0,3.42,.9)
    for k in range(8):a=tau*k/8+.2;penedo('penedo_b',1.30*math.cos(a),1.30*math.sin(a),.0,R.uniform(.14,.26),.8,9)
def castelo_(t):
    a=1.46;quadrado('basalto',a+.24,0,.42,BA,.06);quadrado('caia',a,.4,1.65,CAL);cunhais(0,0,a,.42,2.0,'basalto_l');quadrado('cupula_'+t,a+.012,1.42,.24,CC[t],.004);quadrado('basalto_l',a+.13,2.02,.15,BA,.04)
    for w,P in faces(0,0,a):
        for u in(-.62,0,.62):caixa('basalto_l',*P(u),2.15,.2,.34,.30,w,.02,BA);caixa('caia',*P(u),2.44,.24,.38,.07,w,.02,BR)
        for r,h,m in((.62,1.12,'basalto_l'),):caixa(m,*P(0,.02),.42,.10,1.0,1.02,w,.02,BA)
        janela(*P(0,.075),.44,w,.58,.86,'porta_a')
        for s in(-1,1):X_,Y_=P(s*.80);caixa('basalto_l',*P(s*.80,.01),.68,.05,.46,.66,w,.01,BA);janela(*P(s*.80,.04),.78,w,.22,.44,'luzquente')
    degraus(a,'basalto_l',.95,.62,BA)
    for sx in(-1,1):
        for sy in(-1,1):
            x,y=sx*1.45,sy*1.45;torre_b(t,x,y,0,2.55,.48)
            if (sx,sy)!=(-1,1):cupula(t,x,y,2.74,.52,.66,8);remate(x,y,3.4,.8)
    torno('caia',0,0,[(1.0,2.15),(.96,3.75)],8,CAL,False);torno('basalto_l',0,0,[(.96,3.7),(1.18,3.88),(1.18,4.0),(.7,4.02)],40)
    for k in range(8):w=tau*(k+.5)/8;caixa('basalto_l',.93*math.cos(w),.93*math.sin(w),2.45,.05,.44,.95,w,.01,BA);janela(.96*math.cos(w),.96*math.sin(w),2.62,w,.24,.6,'luzquente');b=tau*k/8;fio('basalto_l',(.98*math.cos(b),.98*math.sin(b),2.2),(.97*math.cos(b),.97*math.sin(b),3.8),.07)
    torno('cupula_'+t,0,0,[(1.09,3.52),(1.08,3.70)],40,CC[t]);cupula(t,0,0,4.0,1.04,1.05,12,1.2);coroa(t,0,0,4.92,.46)
def ruina_(t):
    ruina(t);trocar('pedra','basalto');trocar('cal','caia');trocar('pedra_lisa','basalto_l')
    n=20;q1('lava_rio',[(.74*math.cos(tau*k/n),.74*math.sin(tau*k/n),.13) for k in range(n)],[(.5,.1*k) for k in range(n)],BR)
    for k in range(14):a=R.uniform(0,tau);r=R.uniform(1.2,1.8);penedo('penedo_b',r*math.cos(a),r*math.sin(a),.02,R.uniform(.12,.26),.8,9)
def hortensia(x,z,h,r=.42,cor=None):
    """moita de hortênsias: folhas largas e cabeças de flores"""
    y=Y(z);copa(x,y,h+r*.55,r,60,(.05,.15,.035),.09,.16,.75);cor=cor or R.choice(HO[:4])
    for k in range(13):
        a=k*2.4;f=((k+.5)/13)**.5;p=V((x+r*.92*f*math.cos(a),y+r*.92*f*math.sin(a),h+r*(.62+.62*(1-f*f))));c=tuple(v*R.uniform(.85,1.2) for v in cor);e=R.uniform(.10,.15)
        for _ in range(16):
            d=V((R.gauss(0,1),R.gauss(0,1),R.gauss(.4,.8))).normalized();o=p+d*e;l=d.orthogonal().normalized()*.055;m=d.cross(l);k_=R.uniform(.75,1.3);q1('folha',[o-l,o-m,o+l,o+m],[(0,0)]*4,tuple(v*k_ for v in c))
def muro_b(x0,x1,z,h,alto=.62):
    n=round((x1-x0)/.42)
    for k in range(n):
        for j in range(2):caixa('basalto',x0+(x1-x0)*(k+.5*(j%2)+.25)/n,Y(z),h+j*alto/2,.41,.36,alto/2+R.uniform(-.03,.04),R.uniform(-.06,.06),.05,BA)
def vaca(x,z,h,a):
    y=Y(z);c,s=math.cos(a),math.sin(a);T=lambda u,v,w:(x+u*c-v*s,y+u*s+v*c,h+w);corpo('pena',T(0,0,.62),(.50 if abs(c)>.7 else .27,.27 if abs(c)>.7 else .50,.27),(.82,.80,.74),12,7)
    for u,v,w,r in((.1,.12,.74,.17),(-.25,-.08,.76,.16),(.3,-.1,.70,.14)):corpo('pena',T(u,v,w),(r*1.1,r*1.1,r),(.03,.03,.03),9,5)
    corpo('pena',T(.62,0,.78),(.17,.13,.13),(.80,.78,.72),9,5);corpo('pena',T(.76,0,.73),(.07,.07,.07),(.62,.35,.30),7,5)
    for u in(-.32,.32):
        for v in(-.14,.14):fio('pena',T(u,v,0),T(u,v,.5),.05,(.75,.73,.68))
def cena():
    vc=(34,-50)
    def alt(x,z):
        d=math.hypot(x-vc[0],(z-vc[1])*1.05);return .05+max(0,-z-3.4)*.11+.35*math.sin(x*.3+z*.22)*min(1,max(0,-z-4)/5)+(max(0,1-d/24)**1.7*25-(max(0,1-d/3.4)*3.5)+(1.3*NO.noise(V((x*.22,z*.22,1)))+.6*NO.noise(V((x*.6,z*.6,5))))*min(1,max(0,1-d/20)*2.2))*(1 if z<-14 else 0)
    def cor(x,z):
        h=alt(x,z);k=R.uniform(.85,1.12);r=min(1,max(0,(h-7+1.6*math.sin(x*.9)+1.2*math.sin(z*.7))/4));return tuple((a*(1-r)+b*r)*k for a,b in zip((.42,.80,.22),(.30,.24,.24)))
    rachas();ilhas('basalto',bloco('basalto_l',BA),lambda x,y,l,w,k:caixa('caia',x,y,.085,l-.02,.20,.05,w,.012,BR));ponte_pedra('basalto_l','basalto',False,BA);margem('basalto','basalto_l','areia_p',BA,-2.1)
    for x0,x1 in((-9,14.1),(17.9,41)):manta('monte',x0,x1,-2.1,-8,alt,cor,.45);manta('monte',x0-26*(x0<0),x1+38*(x0>0),-8,-24,alt,cor,1.);muro_b(x0+.2,x1-.2,-2.25,.03)
    manta('monte',-35,79,-24,-78,alt,cor,1.)
    for k in range(42):z=-2.4-k*.52;[penedo('penedo_b',x+R.uniform(-.12,.12),Y(z),.0,R.uniform(.26,.46),.8,12) for x in(14.0,18.0)]
    for k in range(16):penedo('penedo_b',R.uniform(14.2,17.8),Y(-24.2)+R.uniform(-.5,.5),.2,R.uniform(.5,1.))
    for x0,x1 in((-8.7,13.8),(18.2,40.7)):
        n=int((x1-x0)/.62)
        for k in range(n):hortensia(x0+(x1-x0)*(k+.5)/n,-2.85+R.uniform(-.1,.1),alt(0,-2.8),R.uniform(.38,.50),HO[int((k//5)*7)%4])
    for X,f in((14.1,1),(17.9,-1)):   # terra que se vê por baixo da beira, do lado do canal
        for k in range(24):a,b=-1.-k,-2.-k;p=[(X,Y(a),-3),(X,Y(b),-3),(X,Y(b),alt(X,b)+.02),(X,Y(a),alt(X,a)+.02)];q('basalto',p if f>0 else p[::-1],None,(.8,.8,.8))
    for lado in(-1,1):
        canto(lado,'monte','basalto',(.42,.80,.22));X=lambda x:x if lado<0 else 32-x;a,b=sorted((X(-6.8),X(2.6)));muro_b(a,b,16.75,.25,.4)
        for k in range(9):hortensia(X(2.0-.75*k),17.5+.25*(k%2),.25,.45,HO[k//3%4]);hortensia(X(1.7-.8*k),18.7,.25,.45,HO[(k//3+1)%4])
    for x,z,a in((3.4,-4.6,.1),(6.4,-5.6,2.9),(22.4,-4.9,.2),(33.2,-5.0,3.0),(-3.4,-5.2,.1),(35.8,-6.2,.2),(9.4,-9,.1),(31,-10,3.0)):vaca(x,z,alt(x,z),a)
    for z,h0 in((-7.2,0),(-11.6,0)):
        for x0,x1 in((-9,13.9),(18.1,41)):
            for i in range(int((x1-x0)/2)):x=x0+i*2;muro_b(x,x+2,z,alt(x+1,z)-.05,.55);[hortensia(x+.5+k,z-.5,alt(x+.5+k,z-.5),.5,HO[(i//2+k)%4]) for k in range(2)]
    # império do Espírito Santo, a capelinha de cores dos Açores
    for x,z,c in((26.3,-8.6,(.60,.06,.05)),(7.2,-9.0,(.04,.16,.50))):
        h=alt(x,z)-.1;y=Y(z);caixa('caia',x,y+1.2,h,2.6,2.4,2.1,0,.02,CAL)
        for s in(-1,1):caixa('pintada',x+s*1.24,y-.02,h,.22,.08,2.1,0,.01,c)
        caixa('pintada',x,y-.02,h+2.0,2.8,.12,.18,0,.01,c);q('caia',[(x-1.4,y,h+2.18),(x+1.4,y,h+2.18),(x,y,h+3.35)],None,CAL)
        for s in(-1,1):p=[(x+s*1.5,y-.12,h+2.10),(x,y-.12,h+3.40),(x,y+2.5,h+3.40),(x+s*1.5,y+2.5,h+2.10)];q('telha_c',p if s<0 else p[::-1],None,(.50,.20,.10));fio('pintada',(x+s*1.45,y-.06,h+2.16),(x,y-.06,h+3.38),.07,c)
        janela(x,y-.01,h+.05,-math.pi/2,.7,1.5,'porta_b' if c[0]>.3 else 'porta_c');[janela(x+s*.78,y-.01,h+.7,-math.pi/2,.34,.8,'vidro') for s in(-1,1)];torno('ouro',x,y+.1,[(.20,h+3.4),(.24,h+3.55),(.10,h+3.75),(.0,h+3.8)],12);bola('ouro',x,y+.1,h+3.88,.08)
    for k in range(40):x,z=R.choice([R.uniform(-22,12),R.uniform(20,50)]),R.uniform(-24,-13);x and copa(x,Y(z),alt(x,z)+.5,1.1,110,(.035,.11,.035),.16,.28,1.0)
    for x,z,e in((-1.2,11.6,.55),(33.3,11.6,.6),(-1.9,4,.45),(34,3.4,.5),(4.6,15.6,.4),(28.4,15.7,.45),(10.5,16.2,.5),(21.5,16.4,.5)):
        for k in range(3):penedo('basalto',x+R.uniform(-.6,.6),Y(z)+R.uniform(-.6,.6),-.42,e*R.uniform(.7,1.2),1.05,14)   # rocha nua: na lava não há musgo
    # rios de lava a descer do cone: cada um no seu setor, sem se cruzarem; os braços saem de dentro do rio e as pontas afinam até desaparecer
    def solo(x,z):
        """altura da encosta tal como a manta a desenha, de metro a metro; das duas diagonais possíveis, a mais alta"""
        i,j=math.floor(x),math.floor(z);u,v=x-i,z-j;a,b,c,d=alt(i,j),alt(i+1,j),alt(i,j+1),alt(i+1,j+1)
        return max(a+(b-a)*u+(d-b)*v if u>v else a+(d-c)*u+(c-a)*v,a+(b-a)*u+(c-a)*v if u+v<1 else d+(c-d)*(1-u)+(b-d)*(1-v))
    def rio(ang,r0,r1,larg,alto=.13):
        """fita de lava de r0 a r1; ang(r) é a direção a que vai a cada distância da cratera"""
        n=round((r1-r0)/.3);C=[(vc[0]+r*math.cos(ang(r)),vc[1]-r*math.sin(ang(r))) for r in(r0+(r1-r0)*i/n for i in range(n+1))];L=[]
        for i,(x,z) in enumerate(C):
            (a,b),(c,d)=C[max(0,i-1)],C[min(n,i+1)];l=math.hypot(c-a,d-b);f=i/n;w=larg*(1+.22*math.sin(i*.55+r0+larg*9))*(1-max(0,(f-.55)/.45)**1.6);L.append([(x-(d-b)/l*w*m,z+(c-a)/l*w*m) for m in(-1,-.5,0,.5,1)])
        for A,B in zip(L,L[1:]):
            for m in range(4):
                p=[(x,Y(z),solo(x,z)+alto) for x,z in(A[m],B[m],B[m+1],A[m+1])];uv=[(m/4,0),(m/4,1),((m+1)/4,1),((m+1)/4,0)];cima=(V(p[2])-V(p[0])).cross(V(p[3])-V(p[1])).z>0;q1('lava_rio',p if cima else p[::-1],uv if cima else uv[::-1],BR,True)
    def curso(a0,fase,amp):return lambda r:a0+amp*min(1,(r-2.6)/5)*(math.sin(r*.62+fase)*.75+math.sin(r*1.35+fase*2)*.25)/max(4,r)
    for a0,r1,w,fase,amp,braco in((-2.62,14.5,.62,4.,.75,None),(-2.12,18.5,.88,0.,1.0,(8.0,15.5,-.21)),(-1.50,20.5,1.0,2.2,1.1,(9.5,17.5,.20)),(-.92,15.5,.70,1.,.8,None)):
        c=curso(a0,fase,amp);rio(c,2.4,r1,w)
        if braco:   # sai do meio do rio e afasta-se devagar
            s0,s1,g_=braco;rio(lambda r:c(r)+g_*(lambda t:t*t*(3-2*t))(min(1,(r-s0)/5)),s0,s1,w*.55,.10)
