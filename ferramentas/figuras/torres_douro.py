"""Torres do Douro: tonéis de vinho do Porto sobre xisto. São funções para arena_douro.py, que as põe no mesmo ficheiro da arena.
Usam as peças de arena_jogo.py e as folhas de arena_douro.py. A figura olha para -y e +x, e t é a equipa ('a' ou 'b')."""
import math
TINTA={'a':(.014,.070,.36),'b':(.80,.155,.012)}   # tinta dos aros e das tampas
BR=(1,1,1);CAL=(1.22,1.24,1.28);LADOS=[k*math.pi/2 for k in range(4)]
def cunhais(x,y,a,z0,z1,m='granito',fora=.03):
    """pedras de canto, à vez para um lado e para o outro"""
    n=max(2,round((z1-z0)/.24));h=(z1-z0)/n
    for sx in(-1,1):
        for sy in(-1,1):
            for i in range(n):
                l,g_=(.30,.17) if i%2 else (.17,.30);caixa(m,x+sx*(a+fora-l/2),y+sy*(a+fora-g_/2),z0+i*h,l,g_,h-.012,0,.02)
def faces(x,y,a):
    """cada face de um quadrado: direção e função que dá o ponto a u do meio e d para fora"""
    for w in LADOS:c,s=math.cos(w),math.sin(w);yield w,(lambda u,d=0.,c=c,s=s:(x+c*(a+d)-s*u,y+s*(a+d)+c*u))
def bago_ouro(x,y,z,r):
    """bago redondo, com as faces à justa para a luz não mostrar arestas"""
    torno('ouro',x,y,[(r*math.sin(math.pi*k/6)+1e-5*(k in(0,6)),z-r*math.cos(math.pi*k/6)) for k in range(7)],10)
def aduelas(x,y,z,alto,r,bojo,N,K,ate=None):
    """aduelas de um tonel de pé; ate dá a altura a que cada uma está partida (0 a 1)"""
    rr=lambda f:r+bojo*math.sin(math.pi*f);cs=[R.uniform(.75,1.15) for _ in range(N)];e=.012/r
    for k in range(N):
        a,b=tau*k/N,tau*(k+1)/N;cor=(.27*cs[k],.135*cs[k],.055*cs[k]);topo=ate[k] if ate else 1.
        P=lambda w,f,o=0.:(x+(rr(f)-o)*math.cos(w),y+(rr(f)-o)*math.sin(w),z+alto*f)
        for i in range(K):
            f,g_=topo*i/K,topo*(i+1)/K
            q1('pintada',[P(a+e,f),P(b-e,f),P(b-e,g_),P(a+e,g_)],[(a*r,f*alto),(b*r,f*alto),(b*r,g_*alto),(a*r,g_*alto)],cor);q1('pintada',[P(b-e,f),P(b+e,f),P(b+e,g_),P(b-e,g_)],[(0,0)]*4,(.05,.025,.012))
            if ate:q1('pintada',[P(b-e,f,.06),P(a+e,f,.06),P(a+e,g_,.06),P(b-e,g_,.06)],[(b*r,f*alto),(a*r,f*alto),(a*r,g_*alto),(b*r,g_*alto)],(.10,.02,.025))   # por dentro, manchadas de vinho
        if ate:
            q1('pintada',[P(a+e,topo),P(b-e,topo),P(b-e,topo,.06),P(a+e,topo,.06)],[(0,0)]*4,(.42,.24,.11))
            for w,s in((a+e,1),(b-e,-1)):q1('pintada',[P(w,0,.06),P(w,0),P(w,topo),P(w,topo,.06)][::s],[(0,0)]*4,tuple(.6*c for c in cor))
def tonel(t,x,y,z,alto,r,bojo=.13,aros=(.07,.26,.74,.93)):
    """tonel de pé, de aduelas, com aros pintados na cor da equipa"""
    aduelas(x,y,z,alto,r,bojo,max(16,round(tau*r/.17)),8);rr=lambda f:r+bojo*math.sin(math.pi*f)
    for f in aros:
        d=.055*(1+.35*(f in(.26,.74)));A,B=max(0,f-d/alto),min(1,f+d/alto);torno('pintada',x,y,[(rr(A),z+alto*A),(rr(A)+.045,z+alto*A+.006),(rr(B)+.045,z+alto*B-.006),(rr(B)-.01,z+alto*B)],32,TINTA[t])
def tampa(t,x,y,z,r):
    torno('pintada',x,y,[(r,z-.02),(r,z+.05),(r-.09,z+.05),(r-.10,z-.02)],36,(.32,.16,.065));torno('pintada',x,y,[(r-.1,z),(r*.52,z+.015)],36,TINTA[t]);torno('ouro',x,y,[(r*.54,z+.01),(r*.53,z+.04),(r*.46,z+.04),(r*.45,z+.01)],32);torno('pintada',x,y,[(r*.46,z+.015),(1e-5,z+.02)],32,TINTA[t])
def cacho(x,y,z,e=1.):
    """cacho de uvas dourado, de pé, com o bico para baixo"""
    for i,(r,n) in enumerate(((0,1),(.10,5),(.17,8),(.19,9),(.12,6),(0,1))):
        for k in range(n):a=tau*(k+.5*(i%2))/n;bago_ouro(x+r*e*math.cos(a),y+r*e*math.sin(a),z+(.02+.105*i)*e,.078*e)
def ramada(x,y,z,r,n,uvas,tom=.8):
    """grinalda de videira a toda a volta, com cachos pendurados"""
    k_=max(8,round(tau*r/.32))
    for k in range(k_):a=tau*k/k_;folhas(x+r*math.cos(a),y+r*math.sin(a),z,.17,.17,.10,n,tom+1.1*math.sin(a*2+1),.12,.20)
    for k in range(uvas):
        a=tau*(k+.5)/uvas;X,Y_=x+(r+.12)*math.cos(a),y+(r+.12)*math.sin(a)
        for dz,d in((0,.075),(-.10,.065),(-.19,.05),(-.26,.03)):bago(X,Y_,z-.10+dz,d*1.1,BR);bago(X+.06*math.sin(a),Y_-.06*math.cos(a),z-.12+dz,d*.9,BR)
def torneira(P,w,z):
    a,b=V((*P(.02),z)),V((*P(.30),z-.03));fio('ouro',a,b,.045);c=V((*P(.25),z));fio('ouro',c,c-V((0,0,.16)),.03);fio('ouro',c,c+V((0,0,.14)),.022);caixa('ouro',c.x,c.y,c.z+.12,.05,.17,.035,w,.008)
def guarita_adega(t):
    torno('granito',0,0,[(1.24,0),(1.22,.14),(1.12,.17)],36);torno('xisto_torre',0,0,[(1.12,.15),(1.06,.62)],36);torno('granito',0,0,[(1.06,.6),(1.14,.63),(1.14,.72),(.8,.74)],36);tonel(t,0,0,.72,1.62,.80,.15);tampa(t,0,0,2.33,.80)
    ramada(0,0,2.30,.88,9,9);cacho(0,0,2.36,1.35)
    for w in LADOS:torneira(lambda d,w=w:((.88+d)*math.cos(w),(.88+d)*math.sin(w)),w,1.12)
def castelo_adega(t):
    """adega caiada num socalco de xisto, com quatro tonéis aos cantos e um tonel gigante coroado por cima"""
    a=1.62;caixa('xisto_torre',0,0,0,2*a+.1,2*a+.1,.72,0,.03,BR);caixa('granito',0,0,.72,2*a+.2,2*a+.2,.10,0,.03,BR);caixa('terra',0,0,.80,2*a-.2,2*a-.2,.04,0,.01,BR)
    b=1.18;caixa('cal',0,0,.8,2*b,2*b,1.12,0,.01,CAL);cunhais(0,0,b,.8,1.75);caixa('azulejo_'+t,0,0,1.46,2*b+.025,2*b+.025,.26,0,.005,BR);caixa('granito',0,0,1.76,2*b+.12,2*b+.12,.08,0,.02,BR);caixa('granito',0,0,1.84,2*b+.24,2*b+.24,.09,0,.03,BR)
    for w,P in faces(0,0,b):
        janela(*P(0),.82,w,.52,.66,'porta_a')
        for k in range(4):caixa('granito',*P(0,.62+.17*k),0,.19,.9,.64-.17*k,w,.02)
        for s in(-1,1):
            for k in range(4):X,Y_=P(s*(.52+.22*k),.27);folhas(X,Y_,1.03,.13,.13,.17,12,.6+.9*k%3,.11,.18)
    for sx in(-1,1):
        for sy in(-1,1):
            X,Y_=sx*1.42,sy*1.42;torno('granito',X,Y_,[(.50,.8),(.50,.90),(.4,.92)],24);tonel(t,X,Y_,.9,1.0,.36,.07,(.1,.5,.9));tampa(t,X,Y_,1.89,.36)
            if (sx,sy)!=(-1,1):cacho(X,Y_,1.92,.62)   # no outro está o mastro da bandeira
    caixa('madeira_escura',-1.55,1.55,1.9,.06,.06,3.9,0,.01);bola('ouro',-1.55,1.55,5.85,.08,10)
    torno('granito',0,0,[(1.2,1.9),(1.2,2.0),(1.0,2.03)],40);tonel(t,0,0,2.0,1.95,.98,.17);torno('ouro',0,0,[(.98,3.93),(1.08,3.95),(1.10,4.02),(1.06,4.08),(.9,4.1)],44)
    ramada(0,0,3.88,1.10,10,12);cupula(t,0,0,4.06,.98,.92,12,1.18);coroa(t,0,0,4.86,.47)
    for w in LADOS:torneira(lambda d,w=w:((1.08+d)*math.cos(w),(1.08+d)*math.sin(w)),w,2.42)
def ruina_adega(t):
    """o que resta de uma torre: base de xisto, aduelas partidas, aros caídos e o vinho entornado"""
    n=30;m_=72;vinho=(.045,.0025,.012)
    for h,k_ in((.012,1.),(.016,.82)):   # poça, com a beira mais fina
        p=[(k_*(1.62+.20*math.sin(3*w+1)+.13*math.sin(5*w+.4))*math.cos(w),k_*(1.62+.20*math.sin(3*w+1)+.13*math.sin(5*w+.4))*math.sin(w),h) for w in(tau*i/m_ for i in range(m_))]
        for i in range(m_):q1('vinho',[(0,0,h),p[i],p[(i+1)%m_]],[(0,0)]*3,tuple(c*(1.5 if k_==1 else 1) for c in vinho))
    torno('granito',0,0,[(1.2,0),(1.18,.13),(1.08,.16)],32);H=[.34+.20*abs(math.sin(k*.7+1))+.12*R.random() for k in range(n)]
    for k in range(n):
        A,B,h,g_=tau*k/n,tau*(k+1)/n,H[k],H[(k+1)%n];P=lambda w,r,z:(r*math.cos(w),r*math.sin(w),z)
        for r,s in((1.08,1),(.78,-1)):q('xisto_torre',[P(A,r,.1),P(B,r,.1),P(B,r,g_),P(A,r,h)][::s],[(A*r,0),(B*r,0),(B*r,g_),(A*r,h)][::s])
        q('xisto_torre',[P(A,1.08,h),P(B,1.08,g_),P(B,.78,g_),P(A,.78,h)])
    aduelas(0,0,.12,1.5,.70,.12,24,3,[.30+.26*abs(math.sin(k*.9))+.22*R.random()*(k%3==0) for k in range(24)])
    aro('pintada',(0,0,.42),.80,.04,(.05,.02,1),28,TINTA[t]);aro('pintada',(.35,-.75,.50),.80,.04,(.25,-.75,.75),28,TINTA[t]);aro('pintada',(-1.0,-.70,.06),.55,.035,(.04,.05,1),24,TINTA[t])
    for k in range(13):   # aduelas soltas
        a=tau*k/13+R.uniform(-.2,.2);r=R.uniform(1.15,1.65);k_=R.uniform(.75,1.2);caixa('pintada',r*math.cos(a),r*math.sin(a),.02+.05*(k%3),R.uniform(.5,.95),.15,.05,R.uniform(0,tau),.01,(.27*k_,.135*k_,.055*k_))
    for k in range(20):a=R.uniform(0,tau);r=R.uniform(1.1,1.7);e=R.uniform(.12,.26);caixa(R.choice(['xisto_torre','granito']),r*math.cos(a),r*math.sin(a),-.02,e,e*R.uniform(.6,1),e*R.uniform(.4,.8),R.uniform(0,3),.02)
    for k in range(7):a=tau*k/7+.3;r=1.25+.3*(k%2);folhas(r*math.cos(a),r*math.sin(a),.14,.16,.16,.08,6,1+k%3,.12,.2)
    for k in range(22):a=R.uniform(0,tau);r=R.uniform(.9,1.75);bago(r*math.cos(a),r*math.sin(a),.07,.06,BR)
