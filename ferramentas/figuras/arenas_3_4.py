"""Arena 3, a Serra da Estrela, e Arena 4, o Vulcão dos Açores: peças comuns às duas; o que é de cada uma está em cena_serra.py e cena_vulcao.py.
python arenas_3_4.py serra|vulcao realista/arena_serra.glb"""
import os,sys
F=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,F)
from so_funcoes import carregar
TEMA,SAIDA=sys.argv[-2:];JOGO=F+'/arena_jogo.py'
exec(carregar(JOGO,('tau','INTEIRO','CT','CC','UM')))
exec(carregar(F+'/arena_douro.py',('FOLHAS',)))
exec(carregar(F+'/torres_douro.py',('TINTA','BR','CAL','LADOS')))
bpy.ops.wm.read_factory_settings(use_empty=True)
R=random.Random(8);ms={};G='fixo';Y=lambda z:-z
INTEIRO|={'chao_'+TEMA,'neve','monte','brasa'}
BRANCO=(.80,.79,.74)
# --- peças comuns ---
def manta(m,x0,x1,z0,z1,alt,cor,passo=.5,uv=1.):
    """terreno: grelha com altura alt(x,z) e cor(x,z); z0 é a beira da frente"""
    nx=max(1,round((x1-x0)/passo));nz=max(1,round((z0-z1)/passo));p=lambda i,j:(x0+(x1-x0)*i/nx,z0+(z1-z0)*j/nz)
    for i in range(nx):
        for j in range(nz):
            k=[p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)];q1(m,[(x,Y(z),alt(x,z)) for x,z in k],[(x*uv,-z*uv) for x,z in k],cor(*p(i+.5,j+.5)),True)
def rocha(m,x,y,z,e,cor=BR,achat=.75,topo=None,N=12,F_=7):
    """pedregulho; topo: material que assenta por cima (neve, musgo)"""
    fs=[R.uniform(0,9) for _ in range(4)]
    def P(i,j,d=0):
        t=tau*(i%N)/N;f=math.pi*j/F_;v=V((math.sin(f)*math.cos(t),math.sin(f)*math.sin(t),math.cos(f)));k=1+.20*math.sin(v.x*3+fs[0])+.17*math.sin(v.y*4+fs[1])+.13*math.sin(v.z*5+fs[2]+v.x*4)+d;return(x+v.x*e*k,y+v.y*e*k,z+v.z*e*achat*k)
    for i in range(N):
        for j in range(F_):
            q1(m,[P(i,j+1),P(i+1,j+1),P(i+1,j),P(i,j)],[(i*e*.5,j*e*.5),(i*e*.5+e*.5,j*e*.5),(i*e*.5+e*.5,j*e*.5+e*.5),(i*e*.5,j*e*.5+e*.5)],cor,True)
            if topo and j<2+(i*7%3==0):q1(topo[0],[P(i,j+1,.045 if j<2 else -.02),P(i+1,j+1,.045 if j<2 else -.02),P(i+1,j,.07),P(i,j,.07)],[(0,0)]*4,topo[1],True)
from mathutils import noise as NO
def penedo(m,x,y,z,e,achat=.8,N=None):
    """rochedo com arestas partidas; a neve ou a cinza por cima é o sombreador que a põe, conforme a inclinação"""
    N=N or(30 if e>.9 else 16);F_=N*2//3;o=V((R.uniform(0,99),R.uniform(0,99),R.uniform(0,99)));sx,sy=R.uniform(.85,1.25),R.uniform(.8,1.1);pl=[(V((R.gauss(0,1),R.gauss(0,1),R.gauss(.2,.7))).normalized(),R.uniform(.70,.92)) for _ in range(7)];C={}
    def P(i,j):
        i%=N
        if (i,j) in C:return C[i,j]
        t=tau*i/N;f=math.pi*j/F_;v=V((math.sin(f)*math.cos(t),math.sin(f)*math.sin(t),math.cos(f)));k=1.08
        for n,d in pl:
            c=v.dot(n)
            if c>.05:k=min(k,d/c)
        k*=1+.13*NO.noise(v*1.7+o)+.07*NO.noise(v*4+o)+.035*NO.noise(v*9+o);C[i,j]=(x+v.x*e*k*sx,y+v.y*e*k*sy,z+v.z*e*achat*k);return C[i,j]
    for i in range(N):
        for j in range(F_):
            p=[P(i,j+1),P(i+1,j+1),P(i+1,j),P(i,j)];p=p[:3] if j==0 else p;q1(m,p,[(0,0)]*len(p) if m.startswith('penedo') else plano(p),BR,True)
def trocar(a,b):
    """passa um material de uma peça para outro"""
    m=ms.pop((G,a),None)
    if m:d=ms.setdefault((G,b),M(b));i=len(d.v);d.v+=m.v;d.f+=[tuple(k+i for k in f) for f in m.f];d.uv+=m.uv;d.c+=m.c;d.liso+=m.liso
def corpo(m,c,r,cor,N=10,F_=6,des=0):
    """elipsoide liso; c centro e r três raios"""
    P=lambda i,j:(c[0]+r[0]*math.sin(math.pi*j/F_)*math.cos(tau*i/N),c[1]+r[1]*math.sin(math.pi*j/F_)*math.sin(tau*i/N),c[2]+r[2]*math.cos(math.pi*j/F_))
    for i in range(N):
        for j in range(F_):
            p=[P(i,j+1),P(i+1,j+1),P(i+1,j),P(i,j)];p=p[:3] if j==0 else p[1:] if False else p;q1(m,p,[(0,0)]*len(p),cor,True)
def ovelha(x,y,z,a,la=(.78,.75,.67)):
    c,s=math.cos(a),math.sin(a);T=lambda u,v:(x+u*c-v*s,y+u*s+v*c)
    for u,v,h,r in((0,0,.42,.27),(-.2,.05,.43,.23),(.2,-.04,.44,.23),(.02,.12,.46,.2),(0,-.13,.46,.2)):corpo('pena',(*T(u,v),z+h),(r,r*.9,r*.85),tuple(k*R.uniform(.9,1.05) for k in la),8,5)
    corpo('pintada',(*T(.44,0),z+.52),(.13,.10,.12),(.06,.05,.045),8,5)
    for u in(-.2,.22):
        for v in(-.12,.12):fio('pintada',(*T(u,v),z),(*T(u,v),z+.3),.03,(.06,.05,.045))
def cerca(x0,x1,z,h,cor=(.75,.7,.62)):
    n=round((x1-x0)/.9)
    for k in range(n+1):caixa('madeira',x0+(x1-x0)*k/n,Y(z),h-.1,.09,.09,.85,R.uniform(-.1,.1),.012,cor)
    for u in(.3,.58):fio('madeira',(x0,Y(z),h+u),(x1,Y(z),h+u+R.uniform(-.03,.03)),.035,cor)
def copa(x,y,z,r,n,cor,t0=.1,t1=.18,achat=.7):
    """tufo de folhas"""
    for _ in range(n):
        d=V((R.gauss(0,1),R.gauss(0,1),R.gauss(.25,.8))).normalized();p=V((x,y,z))+V((d.x*r,d.y*r,d.z*r*achat))*R.uniform(.6,1);l=d.orthogonal().normalized();a=R.uniform(0,tau);l=l*math.cos(a)+d.cross(l)*math.sin(a);c=d.cross(l);s=R.uniform(t0,t1);k=R.uniform(.6,1.2)*(.55+.5*max(0,d.z+.35));q1('folha',[p-c*s,p+l*s*.55,p+c*s,p-l*s*.55],[(0,0)]*4,tuple(v*k for v in cor))
def moldura(x0,x1,muro,rebordo,capa=None,uvz=.75):
    """as paredes, o rebordo e o chão de uma ilha"""
    for i in range(60):
        for j in range(56):a,b,c,d=x0+i*.25,x0+i*.25+.25,Y(14)+j*.25,Y(14)+j*.25+.25;q1('chao_'+TEMA,[(a,c,0),(b,c,0),(b,d,0),(a,d,0)],[(a/32,-c/14),(b/32,-c/14),(b/32,-d/14),(a/32,-d/14)])
    e=.2
    for ax,ay,bx,by in((x0-e,Y(14)-e,x1+e,Y(14)-e),(x0-e,Y(0)+e,x1+e,Y(0)+e),(x0-e,Y(14),x0-e,Y(0)),(x1+e,Y(14),x1+e,Y(0))):
        L=math.hypot(bx-ax,by-ay);n=round(L/.8);w=math.atan2(by-ay,bx-ax)
        for k in range(n):
            f=(k+.5)/n;X_,Y_=ax+(bx-ax)*f,ay+(by-ay)*f;rebordo(X_,Y_,L/n,w)
            if capa:capa(X_,Y_,L/n,w,k)
    for ax,ay,bx,by in((x0-.36,Y(14)-.36,x1+.36,Y(14)-.36),(x1+.36,Y(14)-.36,x1+.36,Y(0)+.36),(x1+.36,Y(0)+.36,x0-.36,Y(0)+.36),(x0-.36,Y(0)+.36,x0-.36,Y(14)-.36)):L=math.hypot(bx-ax,by-ay);q(muro,[(ax,ay,-3),(bx,by,-3),(bx,by,-.2),(ax,ay,-.2)],[(0,-3),(L,-3),(L,-.2),(0,-.2)],(uvz,)*3)
def ilhas(muro,rebordo,capa=None,cantos=None,uvz=.75):
    for x0,x1 in((0,15),(17,32)):
        moldura(x0,x1,muro,rebordo,capa,uvz)
        for x in(x0-.2,x1+.2):
            for z in(-.2,14.2):(cantos or pilar)(x,Y(z))
def bloco(m,cor=None):return lambda x,y,l,w:caixa(m,x,y,-.42,l-.014,.44,.52+R.uniform(-.012,.012),w+R.uniform(-.008,.008),.035,cor)
def ponte_pedra(m,guarda,neve=False,cor=BR):
    for z in(2.5,11.5):
        for k in range(5):
            for j in range(3):caixa(m,14.55+2.9*(k+.5)/5,Y(z)+(j-1)*.62,.0,.565,.605,.16+R.uniform(-.006,.006),0,.02,tuple(c*R.uniform(.85,1.05) for c in cor))
        for s in(-1,1):
            n=10
            for k in range(n):
                f0,f1=math.pi*k/n,math.pi*(k+1)/n;P=lambda f:(16-1.1*math.cos(f),-.72+.62*math.sin(f));(a,b),(c,d)=P(f0),P(f1);y=Y(z)+s*1.02;p=[(a,y,b),(c,y,d),(c,y,.16),(a,y,.16)];q(guarda,p if s<0 else p[::-1])
            caixa(guarda,16,Y(z)+s*1.06,.02,2.9,.2,.42,0,.01,(1,1,1))
            for k in range(4):
                caixa(m,14.55+2.9*(k+.5)/4,Y(z)+s*1.06,.43,.715,.30,.10,0,.025,cor)
                if neve:caixa('neve',14.55+2.9*(k+.5)/4,Y(z)+s*1.06,.52,.70,.27,.09,0,.045,BR)
            for x in(14.6,17.4):
                caixa(m,x,Y(z)+s*1.06,-.35,.36,.36,1.05,0,.04,cor);caixa(m,x,Y(z)+s*1.06,.70,.44,.44,.08,0,.03,cor)
                if neve:bola('neve',x,Y(z)+s*1.06,.82,.19,14)
                else:bola(m,x,Y(z)+s*1.06,.90,.15,16,cor)
def margem(muro,capa_m,chao_m,cor=BR,fundo=-2.0):
    """muro do cais e caminho da margem norte, dos dois lados do canal"""
    for x0,x1 in((-9,14.1),(17.9,41)):
        n=int(x1-x0)
        for k in range(n):caixa(capa_m,x0+(x1-x0)*(k+.5)/n,Y(-1.0),-.5,(x1-x0)/n-.014,.5,.6,0,.03,tuple(c*R.uniform(.9,1.05) for c in cor))
        q(muro,[(x0,Y(-.8),-3),(x1,Y(-.8),-3),(x1,Y(-.8),-.4),(x0,Y(-.8),-.4)],None,(.75,)*3)
        X=x1 if x0<0 else x0;p=[(X,Y(-.8),-3),(X,Y(-46),-3),(X,Y(-46),.05),(X,Y(-.8),.05)];q(muro,p if x0<0 else p[::-1],[(v[1],v[2]) for v in(p if x0<0 else p[::-1])],(.75,)*3)
        if chao_m:manta(chao_m,x0,x1,-1.2,fundo,lambda x,z:.03,lambda x,z:BR,.45)
def canto(lado,m,muro,cor=BR):
    """canto da frente, que se vê ao lado das cartas"""
    a,b=(-7,2.7) if lado<0 else (29.3,39);h=.25;manta(m,a,b,24,16.5,lambda x,z:h,lambda x,z:tuple(c*R.uniform(.92,1.05) for c in cor),.5)
    q(muro,[(a,Y(24),-3),(b,Y(24),-3),(b,Y(24),h),(a,Y(24),h)]);q(muro,[(b,Y(16.5),-3),(a,Y(16.5),-3),(a,Y(16.5),h),(b,Y(16.5),h)][::1])
    e=b if lado<0 else a;p=[(e,Y(24),-3),(e,Y(16.5),-3),(e,Y(16.5),h),(e,Y(24),h)];q(muro,p if lado<0 else p[::-1],[(v[1],v[2]) for v in(p if lado<0 else p[::-1])])
def mastro():caixa('madeira_escura',-1.55,1.55,1.9,.06,.06,3.9,0,.01);bola('ouro',-1.55,1.55,5.85,.08,10)
def quadrado(m,a,z,h,cor=BR,ch=.02):caixa(m,0,0,z,2*a,2*a,h,0,ch,cor)
def degraus(b,m='granito',larg=.9,alto=.8,cor=BR):
    for w,P in faces(0,0,b):
        for k in range(4):caixa(m,*P(0,.12+.17*k),0,.19,larg,alto-.2*k,w,.02,cor)
def casa_pedra(x,z,h0,w,d,h,m,telhado,cor=BR,neve=False):
    yf=Y(z);caixa(m,x,yf+d/2,h0,w,d,h,0,.02,cor);janela(x,yf-.005,h0+.02,-math.pi/2,.6,1.35,'porta_b');H=1.0;W_=w/2+.2;L=d/2+.25
    for s in(-1,1):janela(x+s*w*.32,yf-.005,h0+.75,-math.pi/2,.4,.55,'vidro')
    for s in(-1,1):
        O=V((x,yf+d/2,h0+h));p=[O+V((-W_,s*L,-.05)),O+V((W_,s*L,-.05)),O+V((W_,0,H)),O+V((-W_,0,H))];q(telhado[0],p[::(1 if s<0 else -1)],None,telhado[1])
        if neve:p=[v+V((0,0,.13)) for v in p];q('neve',p[::(1 if s<0 else -1)],None,BR);a,b=O+V((-W_,s*L,-.07)),O+V((W_,s*L,-.07));fio('neve',a+V((0,0,.12)),b+V((0,0,.12)),.13)
        q(m,[(x+s*w/2,yf,h0+h),(x+s*w/2,yf+d,h0+h),(x+s*w/2,yf+d/2,h0+h+H*.92)][::s],None,cor)
def vazio():
    """nós que o jogo pede e esta proposta não usa"""
    for n in('rabelo_0','rabelo_1'):
        if not any(gr==n for gr,_ in ms):e=bpy.data.objects.new(n,None);bpy.context.collection.objects.link(e)
exec(open(F+'/cena_%s.py'%TEMA,encoding='utf-8').read())
for t in'ab':
    R.seed(5);G='guarita_'+t;guarita_(t);G='castelo_'+t;castelo_(t);mastro();G='ruina_'+t;'ruina_' in globals() and ruina_(t)
G='fixo';R.seed(8);cena()
fim=open(JOGO,encoding='utf-8').read();fim=fim[fim.index('for m in ms.values():m.o='):]
exec(carregar(F+'/arena_douro.py',()))   # separar()
fim=fim.replace("pais={}","separar()\npais={}",1).replace("'folha','vidro'","'folha','brasa','vidro'")
exec(compile(fim,'fim','exec'))
