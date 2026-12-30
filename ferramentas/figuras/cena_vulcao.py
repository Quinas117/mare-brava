"""Vulcão dos Açores: torres de basalto, lava, cone, hortênsias e fumarolas. Corre dentro de arenas_3_4.py."""
BA=(1,1,1);HO=((.10,.22,.72),(.16,.30,.80),(.34,.20,.66),(.62,.30,.58),(.70,.72,.80))
def torre_b(t,x,y,z0,h,r):
    """torre de basalto debruada a branco, com brasas nas juntas do pé"""
    torno('basalto',x,y,[(r*1.22,z0),(r*1.12,z0+.28),(r*1.0,z0+.55)],36);torno('basalto',x,y,[(r,z0+.5),(r*.93,z0+h)],36);torno('caia',x,y,[(r*1.04,z0+.50),(r*1.05,z0+.56),(r*1.04,z0+.64),(r*.98,z0+.66)],36,BR)
    torno('cupula_'+t,x,y,[(r*.985,z0+h*.66),(r*.970,z0+h*.66+.24)],36,CC[t]);torno('caia',x,y,[(r*.92,z0+h-.08),(r*1.16,z0+h+.06),(r*1.16,z0+h+.18),(r*.7,z0+h+.2)],36,BR)
def brasas(x,y,r,n,z=0.):
    """rachas de lava à volta da base"""
    for k in range(n):
        a=tau*k/n+R.uniform(-.2,.2);p=(x+r*math.cos(a),y+r*math.sin(a));l=R.uniform(.35,.65)
        for i in range(3):b=a+R.uniform(-.7,.7);w=(p[0]+l/3*math.cos(b),p[1]+l/3*math.sin(b));d=V((p[1]-w[1],w[0]-p[0],0)).normalized()*(.055-.014*i);u=V((*p,z+.014));v=V((*w,z+.014));q1('brasa',[u-d,v-d*.7,v+d*.7,u+d] if True else 0,[(0,0)]*4);p=w
def guarita_(t):
    torre_b(t,0,0,0,2.0,.96);brasas(0,0,1.15,9)
    for w in(-math.pi/2,0,math.pi/2,math.pi):janela(.95*math.cos(w),.95*math.sin(w),.82,w,.24,.44,'luzquente')
    for k in range(8):a=tau*(k+.5)/8;caixa('basalto',1.0*math.cos(a),1.0*math.sin(a),2.14,.2,.40,.28,a,.03,BA);caixa('caia',1.0*math.cos(a),1.0*math.sin(a),2.41,.25,.45,.08,a,.02,BR)
    torno('caia',0,0,[(.66,2.18),(.64,2.55)],30,BR);torno('basalto',0,0,[(.64,2.52),(.74,2.58),(.74,2.66),(.5,2.67)],30);cupula(t,0,0,2.64,.70,.78,8);remate(0,0,3.42,.9)
    for k in range(8):a=tau*k/8+.2;penedo('penedo_b',1.30*math.cos(a),1.30*math.sin(a),.0,R.uniform(.14,.26),.8,9)
def castelo_(t):
    a=1.46;quadrado('basalto',a+.24,0,.42,BA,.06);quadrado('caia',a,.4,1.65,CAL);cunhais(0,0,a,.42,2.0,'basalto_l');quadrado('cupula_'+t,a+.012,1.42,.24,CC[t],.004);quadrado('basalto_l',a+.13,2.02,.15,BA,.04);brasas(0,0,2.0,14)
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
    ruina(t);trocar('pedra','basalto');trocar('cal','caia');trocar('pedra_lisa','basalto_l');brasas(0,0,.95,14);brasas(0,0,1.5,9)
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
    ilhas('basalto',bloco('basalto_l',BA),lambda x,y,l,w,k:caixa('caia',x,y,.085,l-.02,.20,.05,w,.012,BR));ponte_pedra('basalto_l','basalto',False,BA);margem('basalto','basalto_l','areia_p',BA,-2.1)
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
        for k in range(3):penedo('penedo_b',x+R.uniform(-.6,.6),Y(z)+R.uniform(-.6,.6),-.7,e*R.uniform(.7,1.2))
    # rios de lava a descer do cone, abertos em dois; as beiras são o sombreador que as recorta
    def rio(a0,r0,n,w0,gira,fase):
        pt=[]
        for i in range(n+1):r=r0+i*.42;a=a0+gira*i/n+.13*math.sin(i*.33+fase)*min(1,i/8);pt.append((vc[0]+r*math.cos(a),vc[1]-r*math.sin(a),a))
        for i in range(n):
            w=lambda i:w0*(1-.55*i/n)*(1+.25*math.sin(i*.9+fase))
            for m in range(4):
                u=lambda i,m:(lambda x,z,a:(x-math.sin(a)*w(i)*(m/2-1),z-math.cos(a)*w(i)*(m/2-1)))(*pt[i]);c=[u(i,m),u(i,m+1),u(i+1,m+1),u(i+1,m)];f=[(x,Y(z),alt(x,z)+.16) for x,z in c];no=(V(f[1])-V(f[0])).cross(V(f[3])-V(f[0]));uv=[(m/4,i*.4),((m+1)/4,i*.4),((m+1)/4,i*.4+.4),(m/4,i*.4+.4)];q1('lava_rio',f if no.z>0 else f[::-1],uv if no.z>0 else uv[::-1],BR,True)
        return pt[n//2]
    for a0,n,w0,g_,f in((-1.95,46,1.0,.25,0.),(-1.35,40,.85,-.2,2.),(-2.5,34,.8,-.15,4.),(-.8,30,.7,.2,1.)):rio(a0,2.6,n,w0,g_,f);rio(a0+g_*.4,2.6+n*.42*.45,n//2,w0*.55,g_*2.2+.2,f+1)
