"""Serra da Estrela: torres de granito com neve, pinhal, penedos, casas de pastor e queijos. Corre dentro de arenas_3_4.py."""
NEVE=(.90,.94,1.0);GR=(.95,.97,1.)
def pingentes(x,y,z,r,n):
    for k in range(n):
        a=tau*k/n+R.uniform(-.1,.1);L=R.uniform(.10,.34);X_,Y_=x+r*math.cos(a),y+r*math.sin(a);torno('gelo_claro',X_,Y_,[(.0,z-L),(.032,z)],6)
def neve_disco(x,y,z,r,h=.12,seg=26):
    P=[R.uniform(.93,1.05) for _ in range(seg)]
    for (a,u),(b,v) in zip(((1,-.04),(1.02,.45),(.86,.9),(.5,1)),((1.02,.45),(.86,.9),(.5,1),(0,1.04))):
        for k in range(seg):
            f=lambda s,c,i:(x+r*s*P[i%seg]*math.cos(tau*i/seg),y+r*s*P[i%seg]*math.sin(tau*i/seg),z+h*c);p=[f(a,u,k),f(a,u,k+1),f(b,v,k+1),f(b,v,k)];q1('neve',p if b else p[:3],[(0,0)]*(4 if b else 3),BR,True)
def cone_nevado(t,x,y,z,r,h,corte=.42):
    cone(t,x,y,z,r,h);n=28;P=lambda k,f,d:(x+(r*(1-f)+d)*math.cos(tau*k/n),y+(r*(1-f)+d)*math.sin(tau*k/n),z+h*f+.05);B=[corte+.10*math.sin(k*tau/n*4+1)+.07*math.sin(k*tau/n*7) for k in range(n)]
    for k in range(n):
        a,b=B[k],B[(k+1)%n]
        for i in range(4):
            u=lambda c,i:c+(1-c)*i/4;d=lambda i:(.02,.10,.09,.07,.0)[i];p=[P(k,u(a,i),d(i)),P(k+1,u(b,i),d(i)),P(k+1,u(b,i+1),d(i+1)),P(k,u(a,i+1),d(i+1))];q1('neve',p if i<3 else p[:3],[(0,0)]*(4 if i<3 else 3),BR,True)
    bola('ouro',x,y,z+h+.10,.11);torno('ouro',x,y,[(.04,z+h+.16),(0,z+h+.45)],8)
def torreao(t,x,y,r,z0,h,seg=32):
    torno('pedra_fria',x,y,[(r*1.2,z0),(r*1.13,z0+.22),(r*1.02,z0+.45)],seg,GR);torno('pedra_fria',x,y,[(r,z0+.4),(r*.96,z0+h)],seg);torno('cupula_'+t,x,y,[(r*1.005,z0+h*.55),(r*.995,z0+h*.55+.26)],seg,CC[t]);torno('pedra_lisa',x,y,[(r*.95,z0+h-.12),(r*1.16,z0+h+.02),(r*1.16,z0+h+.12),(r*.7,z0+h+.14)],seg)
def guarita_(t):
    torreao(t,0,0,.98,0,1.95)
    for w in(-math.pi/2,0,math.pi/2,math.pi):janela(.99*math.cos(w),.99*math.sin(w),.62,w,.26,.46)
    for k in range(8):
        a=tau*(k+.5)/8;caixa('pedra_fria',1.02*math.cos(a),1.02*math.sin(a),2.06,.2,.42,.26,a,.02,BR);caixa('neve',1.02*math.cos(a),1.02*math.sin(a),2.31,.25,.47,.11,a,.05,BR)
    torno('pedra_fria',0,0,[(.72,2.05),(.70,2.5)],28);cone_nevado(t,0,0,2.46,.98,1.35,.40);pingentes(0,0,2.45,.95,18);pingentes(0,0,1.99,1.12,20)
    for k in range(10):a=tau*k/10;rocha('neve',1.24*math.cos(a),1.24*math.sin(a),.02,R.uniform(.18,.32),BR,.5,None,9,5)
def castelo_(t):
    a=1.42;quadrado('pedra_fria',a+.28,0,.45,GR,.06);quadrado('pedra_fria',a,.4,1.7);quadrado('cupula_'+t,a+.012,1.35,.26,CC[t],.004);quadrado('pedra_lisa',a+.12,2.05,.14,BR,.04);quadrado('neve',a+.02,2.17,.10,BR,.05)
    for w,P in faces(0,0,a):
        for u in(-.62,0,.62):caixa('pedra_fria',*P(u),2.15,.2,.34,.30,w,.02,BR);caixa('neve',*P(u),2.44,.25,.38,.11,w,.05,BR)
        janela(*P(0),.45,w,.62,.95,'porta_a')
        for u in(-.75,.75):janela(*P(u),.75,w,.22,.46,'luzquente')
    degraus(a,'granito_f',.95,.62,GR)
    for sx in(-1,1):
        for sy in(-1,1):
            torreao(t,sx*1.42,sy*1.42,.50,0,2.55,24)
            if (sx,sy)!=(-1,1):cone_nevado(t,sx*1.42,sy*1.42,2.65,.66,1.05,.42);pingentes(sx*1.42,sy*1.42,2.66,.62,12)
            else:neve_disco(sx*1.42,sy*1.42,2.68,.56)
    torno('pedra_fria',0,0,[(1.0,2.2),(.95,3.85)],40);torno('cupula_'+t,0,0,[(.985,3.2),(.975,3.5)],40,CC[t]);torno('pedra_lisa',0,0,[(.95,3.75),(1.2,3.95),(1.2,4.08),(.8,4.1)],40)
    for k in range(8):w=tau*(k+.5)/8;janela(.985*math.cos(w),.985*math.sin(w),2.45,w,.24,.55,'luzquente')
    for k in range(10):w=tau*k/10;caixa('pedra_fria',1.08*math.cos(w),1.08*math.sin(w),4.06,.18,.4,.26,w,.02,BR);caixa('neve',1.08*math.cos(w),1.08*math.sin(w),4.31,.22,.44,.10,w,.05,BR)
    cone_nevado(t,0,0,4.12,.92,.95,.30);pingentes(0,0,3.97,1.17,22);coroa(t,0,0,4.62,.47)
def ruina_(t):
    ruina(t);trocar('pedra','pedra_fria');trocar('cal','granito_f');trocar('pedra_lisa','granito_f')
    for k in range(26):
        a=R.uniform(0,tau);r=R.choice((R.uniform(0,.65),R.uniform(1.2,1.85)));rocha('neve',r*math.cos(a),r*math.sin(a),.10 if r<1 else .0,R.uniform(.12,.30),BR,.45,None,9,5)
    for k in range(9):a=tau*k/9+.2;neve_disco(.92*math.cos(a),.92*math.sin(a),.62+.25*abs(math.sin(k*2.)),.20,.14,9)
    for k in range(5):a=tau*k/5+.5;fio('madeira_escura',(.3*math.cos(a),.3*math.sin(a),.2),(1.4*math.cos(a+.3),1.4*math.sin(a+.3),.5+.12*k),.055)
def pinheiro(x,z,h,alt):
    y=Y(z);torno('madeira_escura',x,y,[(.12*alt/3,h),(.05,h+alt*.8)],8);n=int(alt*2.6)
    for i in range(n):
        f=i/n;r=(1-f)*alt*.30+.08;zz=h+alt*(.16+.80*f);m=max(6,int(r*17))
        for k in range(m):
            a=tau*(k+.5*(i%2))/m+R.uniform(-.1,.1);d=V((math.cos(a),math.sin(a),0));l=V((-d.y,d.x,0));p0=V((x,y,zz+.16));p1=p0+d*r*R.uniform(.88,1.1)-V((0,0,r*.50+.08));w=min(.26,tau*r/m*.75);e=R.uniform(.6,1.1)
            q1('folha',[p0,p0.lerp(p1,.6)-l*w,p1,p0.lerp(p1,.6)+l*w][::-1],[(0,0)]*4,(.030*e,.085*e,.055*e))
            if (k+i)%4:u=V((0,0,.045));q1('neve_chao',[p0+u,p0.lerp(p1,.62)-l*w*.72+u,p0.lerp(p1,.9)+u,p0.lerp(p1,.62)+l*w*.72+u][::-1],[(0,0)]*4,tuple(c*R.uniform(.88,1) for c in NEVE))
def queijo(x,y,z,r=.2):torno('pintada',x,y,[(r*.94,z),(r,z+.04),(r,z+.12),(r*.94,z+.16),(0,z+.165)],18,(.80,.52,.16));torno('vela',x,y,[(r*1.015,z+.03),(r*1.015,z+.13)],18,(.85,.82,.74))
def beira(alt):
    """a neve arredonda-se sobre o canal, dos dois lados e ao fundo, em vez de acabar a direito"""
    r=.95;x0,x1,z0,zf=14.1,17.9,-1.25,-7.;C=[]   # contorno do canal com os cantos do fundo redondos: ponto e direção para a água
    n=22;C+=[(x0,z0+(zf+r-z0)*k/n,1,0) for k in range(n)]
    for k in range(11):a=math.pi/2*k/10;C.append((x0+r-r*math.cos(a),zf+r-r*math.sin(a),math.cos(a),math.sin(a)))
    C+=[(x0+r+(x1-x0-2*r)*k/10,zf,0,1) for k in range(1,10)];C+=[(x0+x1-x,z,-nx,nz) for x,z,nx,nz in C[:n+11][::-1]]
    def solo(x,z):   # altura da neve em terra; sobre a água, a da margem mais perto
        if x0<x<x1 and z>zf:x,z=min(((x0,z),(x1,z),(x,zf)),key=lambda p:abs(p[0]-x)+abs(p[1]-z))
        return max(.12,alt(x,z)+.03)
    PF=((-1.15,-.05),(-.7,.025),(-.3,.05),(.02,.055),(.17,.02),(.25,-.10),(.22,-.24),(.08,-.36),(-.25,-.40));M_=[]
    for k,(x,z,nx,nz) in enumerate(C):
        f=min(1,.35+min(k,len(C)-1-k)*.12);on=1+.30*math.sin(k*.83)+.16*math.sin(k*1.61+1);h=solo(x,z);M_.append([(x+nx*d*(on*f if d>0 else 1),Y(z+nz*d*(on*f if d>0 else 1)),(solo(x+nx*d,z+nz*d) if d<0 and j<4 else h)+a*(1 if a>0 else on*f if j>3 else 1)) for j,(d,a) in enumerate(PF)])
    for A,B in zip(M_,M_[1:]):
        for j in range(len(PF)-1):p=[A[j],A[j+1],B[j+1],B[j]];q1('neve',p,[(v[0],v[1]+v[2]) for v in p],BR,True)
    q('pedra_fria',[(x0,Y(zf),-3),(x1,Y(zf),-3),(x1,Y(zf),alt(16,zf)-.2),(x0,Y(zf),alt(16,zf)-.2)],None,(.8,.8,.8))
def cena():
    alt=lambda x,z:max(.05,(-z-3.0)*.30)+.28*math.sin(x*.55+z*.4)*min(1,max(0,-z-3)/3)+(max(0,-z-15)*.24)*(1+.35*math.sin(x*.21+1))
    sn=lambda x,y,l,w,k:caixa('neve',x,y,.08,l*R.uniform(.75,.98),R.uniform(.28,.40),R.uniform(.09,.17),w,.055,BR) if k%7 else None
    ilhas('pedra_fria',bloco('granito_f',GR),sn);ponte_pedra('granito_f','pedra_fria',True,GR);margem('pedra_fria','granito_f',None,GR)
    for x0,x1 in((-9,14.1),(17.9,41)):
        # a manta fina acaba à altura da grossa e mergulha nela, para a junta não se ver
        reta=lambda x,z:(lambda i,u:alt(i,z)*(1-u)+alt(i+1,z)*u)(math.floor(x),x-math.floor(x))
        fina=lambda x,z:(lambda t:max(.12,alt(x,z)+.06*math.sin(x*2.1)*math.sin(z*2.7))*(1-t)+(reta(x,z)+.03)*t)(min(1,max(0,(-z-4.6)/2.4)))
        manta('neve',x0,x1,-1.05,-7,fina,lambda x,z:BR,.4);manta('neve',x0,x1,-7,-7.8,lambda x,z:reta(x,z)+.03-.2*(-7-z),lambda x,z:BR,.4)
        n=int((x1-x0)/1.3)
        for k in range(n):x=x0+(x1-x0)*(k+.5)/n;caixa('neve',x,Y(-.98),.08,1.25,.42,.12+.05*math.sin(k*2.),0,.055,BR)
    manta('neve',-23,55,-7,-46,alt,lambda x,z:BR,1.)
    for k in range(11):z=-1.6-k*.52;[penedo('penedo',x+R.uniform(-.12,.12),Y(z),.0,R.uniform(.26,.48),.8,12) for x in(14.0,18.0)]
    for k in range(14):penedo('penedo',R.uniform(14.2,17.8),Y(-7.2)+R.uniform(-.4,.4),.1,R.uniform(.5,.9))
    for X,f in((14.1,1),(17.9,-1)):   # terra que se vê por baixo da beira, do lado do canal
        for k in range(6):a,b=-1.-k,-2.-k;p=[(X,Y(a),-3),(X,Y(b),-3),(X,Y(b),alt(X,b)+.02),(X,Y(a),alt(X,a)+.02)];q('pedra_fria',p if f>0 else p[::-1],None,(.8,.8,.8))
    beira(alt)
    for lado in(-1,1):
        canto(lado,'neve','pedra_fria');X=lambda x:x if lado<0 else 32-x
        pinheiro(X(-1.5),19.3,.2,2.6);pinheiro(X(.6),20.4,.2,2.1);pinheiro(X(-3.4),18.2,.2,2.2)
        for x,z,e in((1.7,17.5,.55),(2.1,18.8,.35),(-.4,17.4,.3)):penedo('penedo',X(x),Y(z),.25,e)
    for x,z,a in((-3,-4.6,3.0),(1.4,-4.2,2.5),(3.2,-6.2,3.6),(9.9,-4.4,2.8),(12.7,-5.4,3.3),(19.6,-4.3,2.7),(21.6,-6.6,3.7),(29.4,-4.5,3.0),(31.6,-6.0,3.4),(35.5,-4.4,3.0),(-6,-6,3.6),(39,-6,3.5)):pinheiro(x,z,alt(x,z)-.1,a)
    for k in range(95):
        x=R.uniform(-20,52);z=R.uniform(-36,-10)
        if 13.4<x<18.6 and z>-9 or 22.5<x<30.5 and z>-13 or 4.5<x<9.5 and z>-12:continue
        pinheiro(x,z,alt(x,z)-.15,R.uniform(2.8,4.6))
    for x,z,e in((-5,-2.8,.6),(4.6,-3.0,.7),(5.5,-2.6,.4),(11.6,-2.8,.55),(13.2,-3.2,.8),(18.9,-2.9,.75),(24.2,-3.0,.5),(27.6,-2.9,.7),(33.4,-2.9,.6),(37,-3.1,.8),(14.6-1.2,-9,1.7),(19.4,-10,1.9),(12,-13,2.2),(33,-12,2.0),(1.5,-11,1.7),(21,-16,2.6),(9,-19,3.0),(28,-20,2.8)):penedo('penedo',x,Y(z),alt(x,z)+e*.15,e)
    casa_pedra(7.0,-6.6,alt(7,-7)-.3,3.6,2.8,1.9,'pedra_fria',('madeira_escura',BR),BR,True);casa_pedra(26.4,-7.2,alt(26,-7)-.3,4.4,3.0,2.1,'pedra_fria',('madeira_escura',BR),BR,True);casa_pedra(23.2,-11.5,alt(23,-12)-.3,3.2,2.6,1.8,'pedra_fria',('madeira_escura',BR),BR,True)
    for a,b in((-1.2,4.2),(28.9,33.2)):cerca(a,b,-2.35,.12)
    for x,z,a in((.2,-3.0,.4),(1.5,-2.9,2.6),(2.7,-3.2,-.3),(3.4,-2.75,1.2),(30.0,-3.0,.2),(31.2,-2.85,2.9),(32.3,-3.1,.8),(6.2,-2.0,3.4)):ovelha(x,Y(z),max(.12,alt(x,z)),a)
    for cx in(8.6,22.4):   # banca de queijo da serra
        for s in(-1,1):caixa('madeira_escura',cx+s*.8,Y(-1.95),.1,.09,.5,.6,0,.01)
        caixa('madeira',cx,Y(-1.95),.68,2.0,.72,.07,0,.012)
        for k in range(4):queijo(cx-.72+.48*k,Y(-1.95),.75);(queijo(cx-.72+.48*k,Y(-1.95),.915) if k%2 else 0)
        torno('madeira_escura',cx+1.6,Y(-1.8),[(.34,.1),(.34,.5),(0,.5)],14)
    for k in range(9):   # lenha
        fio('madeira',(11.0,Y(-1.7)-.14*(k%3),.22+.15*(k//3)),(12.1,Y(-1.7)-.14*(k%3),.22+.15*(k//3)),.075,(.8,.7,.6))
    for k in range(34):   # placas de gelo
        x,z=R.choice([(16,R.uniform(3.8,10.3)),(R.uniform(-3.4,-1.1),R.uniform(0,14)),(R.uniform(33.1,35.4),R.uniform(0,14)),(R.uniform(3.5,28.5),R.uniform(15.3,20))]);x+=R.uniform(-.2,.2);r=R.uniform(.22,.36) if abs(x-16)<.5 else R.uniform(.35,.9);n=R.randint(5,8);f=R.uniform(0,6);p=[(x+r*R.uniform(.75,1.1)*math.cos(f+tau*i/n),Y(z)+r*R.uniform(.75,1.1)*math.sin(f+tau*i/n)) for i in range(n)]
        q1('neve',[(a,b,-.33) for a,b in p],[(0,0)]*n,(.80,.90,1.));[q1('gelo_claro',[(*p[i],-.62),(*p[(i+1)%n],-.62),(*p[(i+1)%n],-.33),(*p[i],-.33)],[(0,0)]*4) for i in range(n)]
