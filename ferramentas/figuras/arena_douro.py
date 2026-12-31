"""Arena 2, o Douro: terreiro entre duas margens de socalcos, com vinha, rabelos e uma quinta.
Usa as peças de arena_jogo.py. python arena_douro.py [realista/arena_douro.glb]"""
import os,sys
AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
from so_funcoes import carregar
JOGO=os.path.join(AQUI,'arena_jogo.py')
exec(carregar(JOGO,('tau','INTEIRO','CT','CC','UM')))
exec(carregar(os.path.join(AQUI,'torres_douro.py'),('TINTA','BR','CAL','LADOS')))
SAIDA=sys.argv[-1] if sys.argv[-1].endswith('.glb') else 'realista/arena_douro.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
R=random.Random(8);ms={};G='fixo';Y=lambda z:-z
INTEIRO|={'xisto_fino','terra','lajes'}
FOLHAS=((.13,.20,.025),(.20,.24,.03),(.42,.30,.035),(.50,.20,.025),(.40,.075,.025))   # do verde ao vermelho da vindima
def bago(x,y,z,r,cor):
    """bago ou molho de bagos: poucas faces, que são aos milhares"""
    torno('uva',x,y,[(1e-5,z-r),(r*.87,z-r*.5),(r*.87,z+r*.5),(1e-5,z+r)],5,cor)
def folhas(x,y,z,cx,cy,cz,n,tom,t0,t1):
    """n folhas numa caixa; tom entre 0 (verde) e 4 (vermelho)"""
    for _ in range(n):
        d=V((R.gauss(0,1),R.gauss(0,1),R.gauss(.5,.8))).normalized();p=V((x+R.uniform(-cx,cx),y+R.uniform(-1,1)*cy,z+R.uniform(-cz,cz)));l=V((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).cross(d).normalized();c=l.cross(d);s=R.uniform(t0,t1)
        k=FOLHAS[max(0,min(4,round(tom+R.gauss(0,.75))))];e=R.uniform(.6,1.25)*(.62+.38*(p.z-z+cz)/(2*cz+.001));cor=tuple(v*e for v in k)
        if n<90:q1('folha',[p-c*s*.5,p+l*s*.5+c*s*.1,p+c*s*.75,p-l*s*.5+c*s*.1],[(0,0)]*4,cor);continue
        F=((0,-.42),(.52,-.30),(.34,-.02),(.62,.24),(.24,.26),(0,.74),(-.24,.26),(-.62,.24),(-.34,-.02),(-.52,-.30))   # folha recortada, ao perto
        q1('folha',[p+(l*a+c*b)*s for a,b in F],[(0,0)]*10,cor)
def vinha(x0,x1,z,h,dens,tom,uvas=0):
    """um bardo: esteios de pedra, arame, folhas e cachos"""
    L=x1-x0;n=max(1,round(L/2.1));y=Y(z)
    for k in range(n+1):caixa('xisto',x0+L*k/n,y,h-.05,.09,.09,1.18,0,.012,(.9,.9,.9))
    if uvas:
        for u in(.5,.85):fio('ferro',(x0,y,h+u),(x1,y,h+u),.007)
        for k in range(round(L/1.05)):X=x0+(k+.5)*1.05+R.uniform(-.08,.08);fio('madeira_escura',(X,y,h),(X+R.uniform(-.1,.1),y+R.uniform(-.04,.04),h+.6),.03)
    for k in range(round(L)):   # um metro de cada vez, para a cor ir mudando ao longo do bardo
        X=x0+L*(k+.5)/round(L);folhas(X,y,h+.80,.55,.21,.34,dens,tom+.9*math.sin(X*.55+z*1.7),.13,.22)
    for _ in range(int(L*uvas)):
        X,s=R.uniform(x0+.1,x1-.1),R.choice((-1,-1,1));cz_=h+R.uniform(.42,.62)
        for dz,r in((.0,.062),(-.075,.05),(-.135,.03)):bago(X,y+s*.2,cz_+dz,r*1.1,(R.uniform(.8,1.2),)*3)
def muro(x0,x1,z,base,topo,fino=False):
    """muro de xisto com capeado"""
    y=Y(z);q('xisto',[(x0,y,base),(x1,y,base),(x1,y,topo),(x0,y,topo)],[(x0,base),(x1,base),(x1,topo),(x0,topo)])
    if fino:q('xisto_fino',[(x0,y,topo),(x1,y,topo),(x1,y+.3,topo+.02),(x0,y+.3,topo+.02)]);return
    n=max(1,round((x1-x0)/.62))
    for k in range(n):caixa('xisto_fino',x0+(x1-x0)*(k+.5)/n,y+.12,topo-.05+R.uniform(-.012,.012),(x1-x0)/n-.015,.36,.10,R.uniform(-.02,.02),.025,(R.uniform(.7,1.05),)*3)
def terra(x0,x1,z0,z1,h):
    nx=max(1,round((x1-x0)/1.0));nz=max(1,round((z0-z1)/.8))
    for i in range(nx):
        for j in range(nz):
            a,b=x0+(x1-x0)*i/nx,x0+(x1-x0)*(i+1)/nx;c,d=Y(z0+(z1-z0)*j/nz),Y(z0+(z1-z0)*(j+1)/nz);q1('terra',[(a,c,h),(b,c,h),(b,d,h),(a,d,h)],[(a,c),(b,c),(b,d),(a,d)])
def cipreste(x,z,h,alt):
    y=Y(z);torno('madeira_escura',x,y,[(.09,h),(.07,h+.5)],8)
    for k in range(int(alt*150)):
        t=R.random()**.8;r=.42*alt/4*math.sin(math.pi*min(1,.12+t*.88))**.7*(1-t*.35);a=R.uniform(0,tau);p=V((x+r*math.cos(a),y+r*math.sin(a),h+.35+t*alt));u=V((-math.sin(a),math.cos(a),0));c=V((math.cos(a)*.35,math.sin(a)*.35,1)).normalized();s=R.uniform(.14,.24);e=R.uniform(.5,1.1)
        q1('folha',[p-u*s*.4,p+u*s*.4,p+c*s*1.5],[(0,0)]*3,(.035*e,.085*e,.028*e))
def oliveira(x,z,h,e=1):
    y=Y(z);torno('madeira_escura',x,y,[(.16*e,h),(.10*e,h+.35*e),(.13*e,h+.8*e),(.03,h+1.1*e)],9)
    for dx,dy,dz in((0,0,1.35),(.42,.1,1.15),(-.38,.18,1.2),(.05,-.38,1.1),(.1,.4,1.2)):
        for _ in range(110):
            d=V((R.gauss(0,1),R.gauss(0,1),R.gauss(.2,.9))).normalized();p=V((x+dx*e,y+dy*e,h+dz*e))+d*.42*e*R.uniform(.6,1);l=d.orthogonal().normalized();c=d.cross(l);s=R.uniform(.07,.13);k=R.uniform(.6,1.25);q1('folha',[p-c*s,p+l*s*.35,p+c*s,p-l*s*.35],[(0,0)]*4,(.17*k,.21*k,.12*k))
def pipa(x,y,z,ang,e=1.,T=None):
    """pipa de vinho deitada; z é o chão"""
    c,s=math.cos(ang),math.sin(ang);pf=((-.44,.25),(-.30,.305),(-.12,.33),(.12,.33),(.30,.305),(.44,.25));N=16;b=R.uniform(.8,1.1)
    P=lambda u,r,k:(x+e*(u*c-r*math.cos(tau*k/N)*s),y+e*(u*s+r*math.cos(tau*k/N)*c),z+e*(.33+r*math.sin(tau*k/N)))
    if T:P0=P;P=lambda u,r,k:T(P0(u,r,k))
    for (u,r),(v,w) in zip(pf,pf[1:]):
        for k in range(N):i=.78+.3*((k*7)%5)/5;q1('pintada',[P(u,r,k),P(u,r,k+1),P(v,w,k+1),P(v,w,k)],[(u,k*.12),(u,k*.12+.12),(v,k*.12+.12),(v,k*.12)],(.42*b*i,.19*b*i,.085*b*i),True)
    for u,r in((-.38,.286),(-.2,.33),(.2,.33),(.38,.286)):
        for k in range(N):q1('pintada',[P(u-.022,r,k),P(u-.022,r,k+1),P(u+.022,r+.008,k+1),P(u+.022,r+.008,k)],[(0,0)]*4,(.05,.05,.055),True)
    for sx in(-1,1):p=[P(sx*.425,.255,k) for k in range(N)];p=p if sx>0 else p[::-1];q1('pintada',p,[(v[0]*.7,v[2]*.7) for v in p],(.42*b,.25*b,.12*b))
def cesto(x,y,z,e=1.):
    """cesto da vindima cheio de uvas"""
    torno('verga',x,y,[(.17*e,z)]+[((.18+.075*k/8+.012*(k%2))*e,z+.30*e*(k+.5)/9) for k in range(9)]+[(.28*e,z+.31*e),(.28*e,z+.35*e),(.23*e,z+.35*e),(.21*e,z+.28*e)],14,(1,1,1),False)
    for k in range(26):a=R.uniform(0,tau);r=.19*e*R.random()**.5;bago(x+r*math.cos(a),y+r*math.sin(a),z+.30*e+.07*e*(1-r/.2/e)+R.uniform(0,.03),.06*e,(R.uniform(.7,1.3),)*3)
def rabelo(cor,vela_,gira=0.):
    """barco rabelo: fundo chato, proa e ré levantadas, apegadas, espadela e pipas. A linha de água fica em z=0 e a proa para +x.
    gira: ângulo da vela em volta do mastro, para não passar por cima do cais"""
    L,B,N,K=6.4,.92,26,6
    def sec(t,e=0):
        u=2*t-1;w=(B-e)*max(0,1-abs(u)**2.8)**.7+.02;alto=.40+1.05*abs(u)**4.2*(1.15 if u>0 else .8);f=-.16+.62*abs(u)**3.4+(.07 if e else 0);return[(u*L/2*(1+.05*s*s),w*(.62+.38*s),f+(alto-f)*s) for s in(k/K for k in range(K+1))]
    tab=lambda k:(.27,.145,.065) if k%2 else (.32,.175,.08)
    for l in(1,-1):
        for e in(0,.07):
            for i in range(N):
                A,C=sec(i/N,e),sec((i+1)/N,e)
                for k in range(K):
                    p=[(A[k][0],l*A[k][1],A[k][2]),(C[k][0],l*C[k][1],C[k][2]),(C[k+1][0],l*C[k+1][1],C[k+1][2]),(A[k+1][0],l*A[k+1][1],A[k+1][2])];p=p[::-1] if (l>0)==(e==0) else p;q1('pintada',p,[(v[0],v[2]) for v in p],cor if k==K-1 and e==0 else tab(k),True)
        for i in range(N):
            A,C=sec(i/N)[-1],sec((i+1)/N)[-1];a,b=sec(i/N,.07)[-1],sec((i+1)/N,.07)[-1];p=[(A[0],l*(A[1]+.03),A[2]+.03),(C[0],l*(C[1]+.03),C[2]+.03),(b[0],l*b[1],b[2]+.03),(a[0],l*a[1],a[2]+.03)];p=p if l<0 else p[::-1];q1('pintada',p,[(v[0],v[1]) for v in p],(.50,.33,.16))
    for i in range(N):   # fundo do barco
        a,b=sec(i/N,.07)[1],sec((i+1)/N,.07)[1];q1('pintada',[(a[0],-a[1],a[2]),(b[0],-b[1],b[2]),(b[0],b[1],b[2]),(a[0],a[1],a[2])],[(a[0],-a[1]),(b[0],-b[1]),(b[0],b[1]),(a[0],a[1])],tuple(c*(.8+.25*(i%2)) for c in(.40,.25,.12)))
    for i in range(4):   # pipas em duas filas e duas por cima
        for s in(-1,1):pipa(-.75+.92*i,s*.34,.02,0,.96)
    for i in range(2):pipa(-.29+.92*i,0,.50,0,.96)
    for x in(-2.35,-1.45):   # apegadas: o estrado de onde se governa
        for s in(-1,1):caixa('madeira_escura',x,s*.52,.1,.07,.07,1.25,0,.01)
    for k in range(6):caixa('madeira',-2.42+.2*k,0,1.33,.185,1.25,.05,0,.008)
    for s in(-1,1):fio('madeira_escura',(-2.35,s*.58,1.75),(-1.45,s*.58,1.75),.022);[fio('madeira_escura',(x,s*.58,1.36),(x,s*.58,1.75),.02) for x in(-2.35,-1.45)]
    fio('madeira',(-1.2,.05,1.95),(-5.3,-.05,-.06),.05);q('pintada',[(-4.2,-.02,.28),(-4.2,-.02,.62),(-5.5,-.05,.10),(-5.5,-.05,-.20)],None,(.42,.27,.13));q('pintada',[(-5.5,-.03,-.20),(-5.5,-.03,.10),(-4.2,0,.62),(-4.2,0,.28)],None,(.42,.27,.13))
    if not vela_:return
    X=.75;fio('madeira_escura',(X,0,0),(X,0,4.3),.06);W=1.55;cg,sg=math.cos(gira),math.sin(gira);T=lambda x,y,z:(X+(x-X)*cg-y*sg,(x-X)*sg+y*cg,z);fio('madeira_escura',T(X+.08,-W-.12,3.95),T(X+.08,W+.12,3.95),.045);n=12
    P=lambda i,j:T(X+.12+.55*math.sin(math.pi*min(1,j/n*.96))*math.sin(math.pi*(.12+.76*i/n)),-W*(1-.10*j/n)+2*W*(1-.10*j/n)*i/n,3.93-2.45*j/n)
    for i in range(n):
        for j in range(n):q1('vela',[P(i,j),P(i,j+1),P(i+1,j+1),P(i+1,j)],[(j/n*.4,0),((j+1)/n*.4,0),((j+1)/n*.4,0),(j/n*.4,0)],cor if j in(4,5) else (.80,.75,.63),True)
    for s in(-1,1):fio('corda',T(X+.1,s*W*.9,1.48),(-1.6,s*.6,.9),.013);fio('corda',(X,0,4.25),(X+(.5 if s*gira>0 else -.5),s*.85,.45),.013)
    fio('corda',(X,0,4.25),(3.1,0,1.2),.013)
def casa(x,z,h0,w,d,h,cor='cal',portas=1,varanda=False):
    """casa da quinta, de fachada virada para o rio"""
    yf=Y(z);caixa(cor,x,yf+d/2,h0,w,d,h,0,.01,(1,1,1));caixa('pedra_lisa',x,yf+d/2,h0,w+.06,d+.06,.4,0,.02,(1,1,1));caixa('pedra_lisa',x,yf+d/2,h0+h-.02,w+.22,d+.22,.12,0,.03,(1,1,1))
    for s in(-1,1):caixa('pedra_lisa',x+s*(w/2-.09),yf-.005,h0+.4,.2,.04,h-.42,0,.01,(1,1,1))
    n=max(3,round(w/1.25))
    for j in range(n):
        u=-w/2+w*(j+.5)/n;meio=j==n//2 and portas;janela(x+u,yf-.003,h0+(.02 if meio else .95),-math.pi/2,.7 if meio else .5,1.75 if meio else .85,'porta_a' if meio else 'vidro')
        if h>3.3:janela(x+u,yf-.003,h0+h-1.55,-math.pi/2,.5,1.0,'vidro')
    if varanda:
        caixa('pedra_lisa',x,yf-.35,h0+h-1.68,w*.5,.7,.1)
        for b in range(round(w*.5/.11)):caixa('ferro',x-w*.25+.05+.11*b,yf-.66,h0+h-1.58,.016,.016,.45,0,.002)
        caixa('ferro',x,yf-.66,h0+h-1.14,w*.5,.035,.03,0,.003)
    H=.95;L=d/2+.2;W_=w/2+.14
    for s in(-1,1):
        O=V((x,yf+d/2,h0+h+.1));ra=V((0,s,0));ao=V((0,-s*L,H)).normalized();cima=V((0,s*H,L)).normalized();lado=V((1,0,0));q('telha_c',[O+ra*L-lado*W_,O+ra*L+lado*W_,O+lado*W_+V((0,0,H)),O-lado*W_+V((0,0,H))][::(1 if s<0 else -1)],None,tuple(c*.4 for c in CT['c']))
        if s>0:continue
        for a in range(11):
            for b in range(int(2*W_/.17)):telha('telha_c',O+ra*L*(1-a/11)+V((0,0,H*a/11))+lado*((b-(int(2*W_/.17)-1)/2)*.17),ao,lado,cima,.27,.09,ct('c'))
    for b in range(int(2*W_/.26)):telha('telha_c',V((x-W_+.26*b,yf+d/2,h0+h+.1+H)),V((1,0,0)),V((0,1,0)),V((0,0,1)),.3,.1,ct('c'))
    for s in(-1,1):q(cor,[(x+s*w/2,yf,h0+h+.1),(x+s*w/2,yf+d,h0+h+.1),(x+s*w/2,yf+d/2,h0+h+.1+H)][::s])
    caixa('cal',x+w*.28,yf+d*.62,h0+h+.5,.55,.45,1.15);caixa('pedra_lisa',x+w*.28,yf+d*.62,h0+h+1.65,.68,.56,.09)

# torres próprias desta arena; a bandeira é a do cais
for t in'ab':
    R.seed(5)
    for nome,faz in(('guarita_',guarita_adega),('castelo_',castelo_adega),('ruina_',ruina_adega)):G=nome+t;faz(t)
G='fixo';R.seed(8)
# terreiro: duas placas de lajes com rebordo de granito sobre muro de xisto
for x0,x1 in((0,15),(17,32)):
    for i in range(60):
        for j in range(56):a,b,c,d=x0+i*.25,x0+i*.25+.25,Y(14)+j*.25,Y(14)+j*.25+.25;q1('chao_douro',[(a,c,0),(b,c,0),(b,d,0),(a,d,0)],[(a/32,-c/14),(b/32,-c/14),(b/32,-d/14),(a/32,-d/14)])
    e=.2
    for ax,ay,bx,by in((x0-e,Y(14)-e,x1+e,Y(14)-e),(x0-e,Y(0)+e,x1+e,Y(0)+e),(x0-e,Y(14),x0-e,Y(0)),(x1+e,Y(14),x1+e,Y(0))):
        L=math.hypot(bx-ax,by-ay);n=round(L/.8);w=math.atan2(by-ay,bx-ax)
        for k in range(n):f=(k+.5)/n;caixa('granito',ax+(bx-ax)*f,ay+(by-ay)*f,-.42,L/n-.014,.44,.52+R.uniform(-.012,.012),w+R.uniform(-.008,.008),.035)
    for ax,ay,bx,by in((x0-.36,Y(14)-.36,x1+.36,Y(14)-.36),(x1+.36,Y(14)-.36,x1+.36,Y(0)+.36),(x1+.36,Y(0)+.36,x0-.36,Y(0)+.36),(x0-.36,Y(0)+.36,x0-.36,Y(14)-.36)):L=math.hypot(bx-ax,by-ay);q('xisto',[(ax,ay,-3),(bx,by,-3),(bx,by,-.2),(ax,ay,-.2)],[(0,-3),(L,-3),(L,-.2),(0,-.2)],(.75,.78,.72))
    for x in(x0-.2,x1+.2):
        for z in(-.2,14.2):pilar(x,Y(z))
# pontes de granito, com guardas de xisto
for z in(2.5,11.5):
    for k in range(5):
        for j in range(3):caixa('granito',14.55+2.9*(k+.5)/5,Y(z)+(j-1)*.62,.0,.565,.605,.16+R.uniform(-.006,.006),0,.02,(R.uniform(.82,1),)*3)
    for s in(-1,1):
        n=10
        for k in range(n):   # arco por baixo da guarda
            f0,f1=math.pi*k/n,math.pi*(k+1)/n;P=lambda f:(16-1.1*math.cos(f),-.72+.62*math.sin(f));(a,b),(c,d)=P(f0),P(f1);y=Y(z)+s*1.02;p=[(a,y,b),(c,y,d),(c,y,.16),(a,y,.16)];q('xisto',p if s<0 else p[::-1],[(v[0],v[2]) for v in(p if s<0 else p[::-1])])
        caixa('xisto',16,Y(z)+s*1.06,.02,2.9,.2,.42,0,.01,(1,1,1))
        for k in range(4):caixa('granito',14.55+2.9*(k+.5)/4,Y(z)+s*1.06,.43,.715,.30,.10,0,.025)
        for x in(14.6,17.4):caixa('granito',x,Y(z)+s*1.06,-.35,.36,.36,1.05,0,.04);caixa('granito',x,Y(z)+s*1.06,.70,.44,.44,.08,0,.03);bola('granito',x,Y(z)+s*1.06,.90,.15,16)
# margens: caminho à beira do rio e socalcos por aí acima
NIV=[(-2.0,.62),(-4.9,1.55),(-7.8,2.6),(-10.9,3.8),(-14.2,5.1)]   # z do muro e altura do socalco
for x0,x1,lado in((-9,14.1,-1),(17.9,41,1)):
    n=int((x1-x0)/1.0)
    for k in range(n):caixa('granito',x0+(x1-x0)*(k+.5)/n,Y(-1.0),-.5,(x1-x0)/n-.014,.5,.6,0,.03)
    q('xisto',[(x0,Y(-.8),-3),(x1,Y(-.8),-3),(x1,Y(-.8),-.4),(x0,Y(-.8),-.4)],None,(.7,.74,.68))
    for i in range(int((x1-x0)/.5)+1):
        a,b=x0+i*.5,min(x1,x0+i*.5+.5)
        for j in range(2):c,d=1.1+j*.45,1.55+j*.45;q1('lajes',[(a,c,.02),(b,c,.02),(b,d,.02),(a,d,.02)],[(a,c),(b,c),(b,d),(a,d)])
    for i,(z,h) in enumerate(NIV):
        base=0 if i==0 else NIV[i-1][1];zf=NIV[i+1][0] if i+1<len(NIV) else -17.;muro(x0,x1,z,base,h,i>1);terra(x0,x1,z-.1,zf,h)
        X=x1 if lado<0 else x0;p=[(X,Y(z),-3),(X,Y(zf),-3),(X,Y(zf),h),(X,Y(z),h)];q('xisto',p if lado<0 else p[::-1],[(v[1]*.5,v[2]) for v in(p if lado<0 else p[::-1])])   # topo virado ao canal; visto muito de lado, por isso com as pedras mais compridas
        for b,dz in enumerate((.62,1.42,2.2) if i==0 else (.8,1.75)):
            if lado>0 and i in(2,3):fx=((x0+.4,22.0),(33.8,x1-.3))   # o meio é da quinta
            else:fx=((x0+.4,x1-.4),)
            for a,c in fx:
                corte=a+(c-a)*(.36+.1*((i+b)%3))   # passagem entre bardos
                for u,v in((a,corte-.45),(corte+.45,c)):vinha(u,v,z-dz,h,(125,105,60)[b] if i==0 else (52 if i<3 else 34),(1.1,1.9,2.7)[(b+i)%3]-.3*(lado>0),(3.2 if b<2 else 1) if i==0 else 0)
    for X in((3.2,10.6) if lado<0 else (21.6,29.3)):   # escadas de xisto no primeiro muro
        for k in range(4):caixa('granito',X,Y(-1.95)-.12-.13*(3-k),.02+.0,.95,.16+.0,.155*(k+1),0,.02)
# quinta, no patamar do lado direito
h=2.6;casa(27.3,-9.3,h,6.6,3.6,4.1,'cal',1,True);casa(32.0,-9.7,h,2.7,3.2,2.7,'cal_ocre',1)
caixa('cal',23.35,Y(-9.7)+.9,h,1.5,1.9,2.5,0,.01,(1,1,1));janela(23.35,Y(-9.7)-.053,h+.02,-math.pi/2,.6,1.5,'porta_a')   # capela
q('cal',[(22.6,Y(-9.7)-.05,h+2.5),(24.1,Y(-9.7)-.05,h+2.5),(23.35,Y(-9.7)-.05,h+3.4)]);bola('ouro',23.35,Y(-9.72),h+3.45,.05,8);caixa('ferro',23.35,Y(-9.72),h+3.45,.04,.04,.5,0,.004);caixa('ferro',23.35,Y(-9.72),h+3.75,.26,.04,.04,0,.004)
for s in(-1,1):p=[(23.35+s*.9,Y(-9.7)-.12,h+2.42),(23.35,Y(-9.7)-.12,h+3.46),(23.35,Y(-9.7)+1.95,h+3.46),(23.35+s*.9,Y(-9.7)+1.95,h+2.42)];q('telha_c',p if s<0 else p[::-1],None,ct('c'))
for x,z,a in((22.1,-10.4,4.6),(30.4,-10.9,5.2),(24.6,-10.6,4.2),(33.9,-10.4,4.4),(2.0,-10.2,4.2),(8.4,-13.4,4.6),(12.6,-10.4,3.8)):cipreste(x,z,2.6 if z>-10.9 else 3.8,a)
for x,z,h_ in((13.2,-6.2,1.55),(19.0,-6.0,1.55),(20.4,-9.2,2.6),(36.2,-9.6,2.6),(-4,-9.4,2.6),(6.2,-9.6,2.6)):oliveira(x,z,h_,1.15)
for x in(25.0,29.6):vaso(x,Y(-8.6),1.1,(.62,.05,.34));
# caminho da margem: pipas, cestos da vindima, cabos
for x in(-1.2,6.6,13.0,19.2,25.4,33.0):
    for k in range(3):pipa(x+(k-1)*.70,1.62,.02,math.pi/2+R.uniform(-.05,.05),.92)
    for k in range(2):pipa(x+(k-.5)*.70,1.62,.54,math.pi/2,.92)
for x in(1.2,4.9,8.6,11.7,17.9+.7,23.2,27.5,31.2,35.2):cesto(x,1.5,.02);cesto(x+.55,1.66,.02,.9)
for x in(-4,.2,5.6,10,14-.5,18.4,22.2,26.7,30.2,34.4):cabeco(x,1.12)
for x in(-3,9.6,20.6,28.6):rolo(x+.4,1.55)
# bardos plantados nos cantos da frente, em socalco baixo
for lado in(-1,1):
    X=lambda x:x if lado<0 else 32-x;a,b=sorted((X(-7),X(2.7)));muro_=lambda p,f,uv:q('xisto',p if f else p[::-1],uv if f else uv[::-1])
    for z,h_,rec in((16.5,.18,0),(17.95,.62,.0)):
        q('xisto',[(b,Y(z),-3),(a,Y(z),-3),(a,Y(z),h_),(b,Y(z),h_)],[(b,-3),(a,-3),(a,h_),(b,h_)]);terra(a,b,24.,z,h_) if z>17 else terra(a,b,17.95,z,h_)
        n=round((b-a)/.62)
        for k in range(n):caixa('xisto_fino',a+(b-a)*(k+.5)/n,Y(z)-.12,h_-.05,(b-a)/n-.015,.36,.10,R.uniform(-.02,.02),.025,(R.uniform(.7,1.05),)*3)
        e=b if lado<0 else a;p=[(e,Y(24),-3),(e,Y(z),-3),(e,Y(z),h_),(e,Y(24),h_)];q('xisto',p if lado<0 else p[::-1],[(v[1],v[2]) for v in(p if lado<0 else p[::-1])])
    vinha(a+.3,b-.75,17.2,.18,125,1.6,3);vinha(a+.3,b-.35,18.6,.62,100,2.6,3);vinha(a+.3,b-.35,19.8,.62,60,1.2);cesto(X(2.35),Y(17.0),.18)
# cais de madeira dos rabelos e flores no rebordo
FL=((.36,.16,.62),(.72,.24,.03),(.42,.20,.66),(.78,.68,.60))
for i,x in enumerate((1.9,9.6,22.4,30.1)):floreira(x,Y(-.2),1.7,FL[i%4])
for i,(x,z) in enumerate(((-.2,10.6),(32.2,10.6),(-.2,12.6),(32.2,12.6))):floreira(x,Y(z),1.3,FL[(i+1)%4],math.pi/2)
for s,X in((1,lambda x:x),(-1,lambda x:32-x)):pontao(X(-.42),X(-1.15),Y(3.4),1.3);cesto(X(-.8),Y(3.1),-.02,.85)
R.seed(23);pedras(-2.0,-13.2,8,.7);pedras(34.0,-13.2,8,.7)
# encostas ao longe: degraus com muro, terra e sebes de vinha
def encosta(x0,x1,z0,h0,n,passo,sobe,curva):
    for i in range(n):
        z=z0-passo*i;h=h0+sobe*i;a=x0(z);b=x1(z)
        if b-a<1:continue
        q('xisto',[(a,Y(z),h-sobe-(4 if i==0 else 0)),(b,Y(z),h-sobe-(4 if i==0 else 0)),(b,Y(z),h),(a,Y(z),h)],None,(.95,.92,.88));terra(a,b,z,z-passo,h)
        for e,f in((a,-1),(b,1)):p=[(e,Y(z),h-6),(e,Y(z-passo),h-6),(e,Y(z-passo),h),(e,Y(z),h)];q('xisto',p if f>0 else p[::-1],[(v[1]*.5,v[2]) for v in(p if f>0 else p[::-1])])
        for b_ in range(2):
            zz=z-passo*(.3+.42*b_);n_=int((b-a)/.9)
            for k in range(n_):
                X=a+(b-a)*(k+.5)/n_
                if (k+i*5+b_*3)%17==0:continue
                folhas(X,Y(zz),h+.5,.52,.24,.36,9,1.7+1.5*math.sin(X*.16+i*1.3),.34,.52)
encosta(lambda z:-30,lambda z:14.1+(0 if z>-22 else (z+22)*.35),-17.,6.3,9,3.0,1.35,0)
encosta(lambda z:17.9+(0 if z>-19 else min(5,(-19-z)*.6)),lambda z:62,-17.,6.3,9,3.0,1.35,0)
encosta(lambda z:-30,lambda z:62,-46.,2.0,8,3.2,1.7,0)
def contrafortes():
    """pilares de xisto e capeado no muro do canal: quebram a parede lisa e, virados ao sol, mostram a mesma pedra dos muros ao lado"""
    antes=R.getstate()
    def topo(z):
        n=[h for z0,h in NIV if z<=z0];return 6.3+1.35*int((-17-z)/3) if z<=-17 else n[-1]
    for X,s,fim_ in((14.1,1,-21.4),(17.9,-1,-18.6)):
        z=-2.35
        while z>fim_:h=topo(z-.25);caixa('xisto',X+s*.16,Y(z),-1.3,.44,.5,h+1.3-.02,0,.02,(1,1,1));caixa('xisto_fino',X+s*.17,Y(z),h-.03,.56,.62,.11,0,.025,(R.uniform(.7,1.05),)*3);z-=1.62
        z=-2.0
        while z>fim_:
            h=topo(z-.3)
            if topo(z)==topo(z-.6):caixa('xisto_fino',X-s*.11,Y(z-.3),h-.05,.34,.585,.10,0,.025,(R.uniform(.7,1.05),)*3)
            z-=.6
    R.setstate(antes)
contrafortes()
G='rabelo_0';rabelo((.05,.16,.42),True,.87);G='rabelo_1';rabelo((.60,.20,.03),True,-.87);G='fixo'
# daqui para a frente é igual a arena_jogo.py: sombra de contacto e exportação
fim=open(JOGO,encoding='utf-8').read();fim=fim[fim.index('for m in ms.values():m.o='):]
def separar():
    """o que fica para lá do segundo socalco só se vê nos menus: vai numa peça à parte, que o jogo esconde nas partidas"""
    for (gr,n),m in list(ms.items()):
        if gr!='fixo':continue
        a,b=M(n),M(n);i=0
        for f,l in zip(m.f,m.liso):
            k=len(f);d=b if sum(m.v[t][1] for t in f)/k>6.5 else a;j=len(d.v);d.v+=[m.v[t] for t in f];d.f.append(tuple(range(j,j+k)));d.uv+=m.uv[i:i+k];d.c+=m.c[i:i+k];d.liso.append(l);i+=k
        del ms[gr,n]
        if a.f:ms[gr,n]=a
        if b.f:ms['longe',n]=b
fim=fim.replace("pais={}","separar()\npais={}",1).replace("('barco','veleiro')","('barco','rabelo')")
exec(compile(fim,'fim de arena_jogo.py','exec'))
