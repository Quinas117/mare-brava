"""Varina de Lisboa: saia às riscas da cor da equipa, lenço, cordões de ouro e a canastra de sardinhas à cabeça."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read());exec(open(AQUI+'/coisas.py').read());exec(open(AQUI+'/povo.py').read())
from movimentos import *
from PIL import ImageDraw
NOME='varina'
def palha(nome,cor=(.70,.50,.27),nx=26,ny=20):
    n=512;y,x=np.mgrid[0:n,0:n]/n;l=np.floor(y*ny);f=(y*ny)%1;g=(x*nx+.5*(l%2))%1;h=np.sin(np.pi*f)**.5*(.55+.45*np.sin(np.pi*g)**.6);r=np.random.default_rng(1).random((ny,nx+1))[l.astype(int)%ny,(x*nx+.5*(l%2)).astype(int)%nx];im=np.array(cor)*(h*(.8+.4*r))[...,None];textura(Image.fromarray((im.clip(0,1)*255).astype(np.uint8)),nome,512,None,.10)
def peixe(L=.19):
    nt,na=22,18;t=np.linspace(0,1,nt);T=[0,.06,.22,.45,.72,.9,1];h=np.interp(t,T,[.004,.030,.058,.064,.040,.018,.020])*L/.19*.40;w=np.interp(t,T,[.003,.018,.034,.036,.020,.007,.003])*L/.19*.42;a=np.linspace(0,2*np.pi,na,endpoint=False)
    V=np.stack([w[:,None]*np.sin(a)[None],np.repeat((t-.5)[:,None]*L*.86,na,1),-h[:,None]*np.cos(a)[None]],2);o=grelha('px',V,True);arruma_normais(o);c=np.tile((1-np.cos(a))/2,nt);u=np.repeat(t,na)
    col=np.array((.74,.80,.85))*(1-sm(.62,.74,c))[:,None]+np.array((.02,.09,.16))*sm(.62,.74,c)[:,None];col*= (1-.75*np.exp(-((u-.22)/.02)**2)*sm(.1,.3,c))[:,None];col[(np.abs(u-.10)<.03)&(np.abs(c-.60)<.12)]=(.01,.01,.01)
    rb=[]
    for s in(1,-1):
        rb.append(grelha('rb',[[(.001*q,L*(.41+.15*i/5),s*(i/5*.034+(q/3)*.012*(1-i/6))*L/.19) for q in range(4)] for i in range(6)]))
    rb=junta_pecas('rb',rb);n=len(rb.data.vertices);col=np.r_[col,np.tile((.12,.18,.22),(n,1))];o2=junta_pecas('px',[o,rb]);tinge(o2,col);uv_caixa(o2,8);return o2
b=Boneco(NOME,dict(gender=0,age=.56,muscle=.62,weight=.56,race=dict(african=.08,asian=0,caucasian=.92)),dict(noseWidth=0,noseHump=.1,chinWidth=.12,cheekbones=.4,lips=.3,eyeSize=.12,mouthWidth=.2),['eyebrow010','short02','toigo_basic_tucked_t-shirt','toigo_long_full_skirt'],.16)
pele_tex(NOME,.16,'young','female',tinta=(1.03,.93,.87))
zc=b.osso('head').head_local.z;zo,cyh,rxh,ryh,zth=medidas();zcin=b.osso('spine_01').head_local.z;zs=b.osso('spine_03').head_local.z
ZB=zth+.050   # base da canastra
def osso_novo(nome,pai):   # osso à parte, no sítio do pai, para a peça se poder soltar
    arm=b.arm;bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='EDIT');e=arm.data.edit_bones;p=e[pai];n=e.new(nome);n.head,n.tail,n.roll=p.head.copy(),p.tail.copy(),p.roll;n.parent=p;bpy.ops.object.mode_set(mode='OBJECT');b.nomes.append(nome);b.W0=np.c_[b.W0,np.zeros(len(b.W0),np.float32)]
def solta(nome,k,fim,arco):
    """leva a peça de onde está para a posição fim (matriz sobre o repouso), em arco. k de 0 a 1"""
    if k<.001:return
    q=b.arm.pose.bones[nome];r=b.osso(nome).matrix_local;M=q.matrix@r.inverted();c=r.translation;a=M@c;z=fim@c;p=a.lerp(z,k)+Vector((0,0,arco*4*k*(1-k)));R=M.to_quaternion().slerp(fim.to_quaternion(),min(1,k*1.2)).to_matrix().to_4x4();q.matrix=Matrix.Translation(p)@R@Matrix.Translation(-c)@r;bpy.context.view_layer.update()
ZB=zth+.050   # base da canastra
osso_novo('canastra','head')
# ---------------- animações: a mão esquerda segura a canastra, a direita vai à anca
PAR=dict(tl=-10,cl=14,tr=5,cr=8,tyl=5,tyr=4,s1=-2,pz=10,py=3,sz=-5,hz=2,hx=0,al=60,ar=36,bl=-20,br=-6,el=-60,er=-40,ml=.5,mr=.6,cest=1,anca=1)
def na_canastra(P,V):H=b.arm.pose.bones['head'].matrix@b.osso('head').matrix_local.inverted();h=H.to_3x3();pose_mao('l',H@Vector((.268,cyh-.06,ZB+.045)),h@Vector((.25,-1,.0)),H@Vector((.75,.05,1.35)),(82,70,40))
def na_anca(P,V):pose_mao('r',P((-.168,cyh+.0,zcin+.0)),V((.2,-1,.35)),P((-.9,.35,1.10)),(66,60,30))
maos=Maos(cest=('head',PAR,'l',na_canastra),anca=('pelvis',PAR,'r',na_anca))
def depois(g):
    maos(g);solta('canastra',g('voa',0),Matrix.Translation(Vector((.10,1.62,-ZB+.012)))@Matrix.Rotation(math.radians(24),4,'Z'),.10)
def parado(t):   # bamboleia a anca com a cabeça quieta por baixo da canastra
    a,s=sen(t/4),sen(t/2);return dict(PAR,s1=-2+1.4*s,pz=10+6*a,py=3+2.5*a,sz=-5-3.5*a,hz=2+9*sen(t/4,-.10),cl=14-6*a,tl=-10+3*a,cr=8+6*a,tr=5-3*a)
def correr(t):
    f=t/.8;C=lambda d:cos_(f+d)
    return dict(PAR,anca=0,px=3,s1=2,pz=9*C(0),py=3*sen(f),sz=-8*C(0),hz=4*C(0),tl=-9-23*C(0),tr=-9-23*C(.5),cl=16+42*max(0,C(.31)),cr=16+42*max(0,C(.81)),ar=34,br=-6+30*C(.52),er=-44+14*C(.58),mr=.7,salto=2.5*abs(sen(f,.05)))
Z0=dict(PAR,px=0,salto=0)
atacar=chaves([(0,Z0),(.21,dict(px=-3,pz=-26,sz=-14,hz=26,s1=-5,ar=82,br=26,er=-40,mr=.1,anca=0)),(.40,dict(px=5,pz=26,sz=14,hz=-22,s1=6,ar=64,br=-76,er=-10,anca=0)),(.54,dict(px=7,pz=38,sz=18,hz=-30,s1=9,ar=20,br=-88,er=-48,anca=0)),(.78,dict(px=1,pz=20,sz=2,hz=-8,s1=0,ar=34,br=-26,er=-50,anca=.3)),(1.0,Z0)])   # bofetada de mão aberta
tomba=queda(PAR);bracos=chaves([(0,dict(bl=PAR['bl'],br=PAR['br'],al=60)),(.5,dict(bl=-34,br=-44,al=20)),(.85,dict(bl=30,br=24)),(1.1,dict(bl=44,br=40,al=-20))])
mov=Movimentos(b,fecha,dict(parado=(parado,4.0),correr=(correr,.8),atacar=(atacar,1.0),cair=(lambda t:dict(tomba(t),cest=max(0,1-t/.2),anca=max(0,1-t/.2),voa=float(sm(.12,.80,t)),**bracos(t)),1.1)),depois)
# blusa às flores
bl_=item(b,'toigo_basic_tucked_t-shirt',obra('varina_chita',90,0,'linho',9),1,.3);textura('toigo_basic_tucked_t-shirt.jpg','varina_chita',1024,lambda x:.86+(x-np.median(x))*1.6)
P=pontos(bl_.data);N=normais(bl_.data);x,y,z=P.T;ax=np.abs(x);r=ruido_suave(P,45,2);man=sm(.17,.21,ax);P=P+N*(.007+.016*man*sm(.0,.05,z.max()-z)+.0035*np.sin(ax*160+r[:,0]*3)*man)[:,None]
bl_.data.vertices.foreach_set('co',P.astype(np.float32).ravel());W=b.le_pesos(bl_);tinge(bl_,(.80,.75,.64))
n=1024;r_=np.random.default_rng(4);I=Image.new('RGB',(n,n),(236,226,206));d=ImageDraw.Draw(I)
for k in range(520):
    x_,y_=r_.integers(0,n,2);c=[(176,34,40),(210,120,40),(60,96,60)][k%3]
    for q in range(5):a=q*1.257;d.ellipse([x_+7*math.cos(a)-4,y_+7*math.sin(a)-4,x_+7*math.cos(a)+4,y_+7*math.sin(a)+4],fill=c)
    d.ellipse([x_-3,y_-3,x_+3,y_+3],fill=(240,200,90))
textura(I,'varina_chita',1024);uv_caixa(bl_,2.2);tinge(bl_)
def riscas(me,P,ang,passo=3.2):
    """riscas da mesma largura nas pregas todas: comprimento de pano medido a partir do meio da frente, igual para os dois lados"""
    E=np.asarray(arestas(me));N=normais(me);t=np.stack([-N[:,1],N[:,0],0*N[:,0]],1);t=norm(t)*np.sign(ang+1e-9)[:,None];d=P[E[:,1]]-P[E[:,0]];du=(d*(t[E[:,0]]+t[E[:,1]])*.5).sum(1);n=len(P);w=1/(np.linalg.norm(d,axis=1)+1e-4)**.5
    fr=(np.abs(ang)<.12).astype(float)*30;u=np.abs(ang)*.3;x=u.copy();A=lambda x:(lambda y:np.bincount(E[:,1],y,n)-np.bincount(E[:,0],y,n))(w*(x[E[:,1]]-x[E[:,0]]))+fr*x;b_=np.bincount(E[:,1],w*du,n)-np.bincount(E[:,0],w*du,n);r=b_-A(x);p=r.copy();s=r@r   # gradientes conjugados
    for _ in range(1500):
        q=A(p);a=s/(p@q);x+=a*p;r-=a*q;z_=r@r
        if z_<1e-12:break
        p=r+z_/s*p;s=z_
    return x*passo
# saia pela canela, às riscas
sa=b.itens['toigo_long_full_skirt'];sa.modifiers.clear();subdiv(sa,1);corta_campo(sa,.30-pontos(sa.data)[:,2]);P=pontos(sa.data);zt=P[:,2].max();zm=P[:,2].min();W=difunde(b.le_pesos(sa),arestas(sa.data),12);SG=dict(PAR);SG.update(sz=0,pz=0)
V=simula(b,sa,W,SG,preso=sm(zt-.10,zt-.05,P[:,2]),massa=.32,tens=15,dobra=1.6,quadros=46,entrada=20,folga=.006,auto=False);sa.data.vertices.foreach_set('co',V.astype(np.float32).ravel());z=P[:,2]
n=1024;v=1-np.arange(n)/(n-1.);zz=zm+v*(zt-zm);ba=np.zeros(n)
for a,c in((zm+.055,zm+.095),(zm+.115,zm+.124),(zm+.040,zm+.045)):ba=np.maximum(ba,(zz>a)&(zz<c))
im=np.where(ba[:,None,None]>0,(.88,.84,.74),(.10,.20,.86))*np.ones((1,1024,1));flor=(((np.arange(1024)[None]/1024*18)%1-.5)**2*9+((zz[:,None]-zm-.142)/.012)**2)<1;im=np.where(flor[...,None],(.88,.84,.74),im);textura(Image.fromarray((im*255).astype(np.uint8)),'varina_saia_eq',1024)
ang=np.arctan2(P[:,0],-(P[:,1]-P[:,1].mean()));tinge(sa);por_uv(sa,np.stack([riscas(sa.data,pontos(sa.data),ang),(z-zm)/(zt-zm)],1));b.veste(sa,W,.4,obra('varina_saia_eq',92,0,'linho',5))
im=np.empty((n,n,3));X_=np.arange(n)/n;im[:]=np.where((((X_*14)%1)<.26)[None,:,None],(.93,.89,.80),(.10,.20,.86));v_=1-np.arange(n)/(n-1.);im[(v_<.045)|((v_>.075)&(v_<.09))]=(.93,.89,.80);textura(Image.fromarray((im*255).astype(np.uint8)),'varina_saia_eq',1024)
av=copia(sa,'avental');k=normais(av.data);av.data.vertices.foreach_set('co',(pontos(av.data)+k*.009).astype(np.float32).ravel());corta_campo(av,np.maximum(np.maximum(np.abs(ang)-.78,(zm+.09-z)*4),P[:,1]-P[:,1].mean()));av.modifiers.clear();uv_caixa(av,1);tinge(av,(.045,.040,.045));b.veste(av,pesos_perto(V,W,pontos(av.data)),.4,obra('0',92,0,'linho',6));engrossa(av,.003)
ci=copia(sa,'cinta');k=normais(ci.data);ci.data.vertices.foreach_set('co',(pontos(ci.data)+k*.012).astype(np.float32).ravel());corta_campo(ci,zt-.05-z);uv_caixa(ci,1);tinge(ci,(.045,.040,.045));b.veste(ci,pesos_perto(V,W,pontos(ci.data)),.5,obra('0',92,0,'linho',6));engrossa(ci,.005)
# lenço da cabeça e do cabelo (sem trança)
esc=cabelo_zona(b,'short02',1.40,.03,5);le=copia(b.pele,'lenco');corta(le,(0,0,zc),(0,0,-1));corta(le,(0,zo.y-.004,zo.z+.052),(0,-.95,-1));solda(le);uniforme(le,.0075,3);alisa(le,16,.6);arruma_normais(le);P=pontos(le.data);yc=zo.y+.09;d=norm(P-np.array([0,yc,zo.z+.01]));a=np.arctan2(P[:,0],P[:,2]-zo.z+.05)
P=P+d*(.013+.020*np.maximum(0,(P[:,1]-yc)/.1)+.0030*np.sin(a*15+P[:,1]*46+2*np.sin(P[:,1]*30))+.0016*np.sin(a*33-P[:,1]*70))[:,None];le.data.vertices.foreach_set('co',P.astype(np.float32).ravel());m=le.modifiers.new('e','SOLIDIFY');m.thickness=.004;m.offset=1;aplica(le);P=pontos(le.data);u=np.arctan2(P[:,0],P[:,1]-yc)*.09;tinge(le,(.80,.80,.80),1.0);uv_caixa(le,1);b.veste_osso(le,'head',.35,obra('0',86,0,'linho',9))
yb=P[:,1].max();no=torno('no',[(0,.018),(.014,.014),(.021,0),(.014,-.014),(0,-.018)],16);move(no,Matrix.Translation((0,yb-.012,zc+.035))@Matrix.Diagonal((1.2,.8,.8,1)));pon=[no]
for s in(1,-1):
    vs=[];fs=[];nt=18
    for i in range(nt):
        t=i/(nt-1);w=.008+.034*math.sin(t*2.3)
        for q in range(9):r=(q-4)/4;vs.append((s*(.01+.050*t)+r*w,yb-.006+.010*math.sin(t*7+r*3)+.02*t-.006*r*r,zc+.03-.16*t+.006*r*r))
    for i in range(nt-1):
        for q in range(8):k=i*9+q;fs.append((k,k+1,k+10,k+9))
    pon.append(objeto('ponta',vs,fs))
no=junta_pecas('no',pon);uv_caixa(no,1);tinge(no,(.72,.72,.72),1.0);b.veste_osso(no,'head',.6,obra('0',86,0,'linho',9))
pl=Pelo(b,zc);tl_=arvore(le);base=np.array((.085,.042,.018));pe=lambda t,tl:esc[t].mean(1).clip(0,1)*(lambda f:(f>-.010)*(f<.05))(-.95*(pl.V[t][:,:,1].mean(1)-zo.y+.004)-(pl.V[t][:,:,2].mean(1)-zo.z-.052))*(pl.V[t][:,:,2].mean(1)>zo.z-.01)+1e-12
gp,gn=pl.raizes(900,pe);sx=np.sign(gp[:,0]+1e-4)[:,None];r=ruido_suave(gp,60,2);G=pl.cresce(gp,gn,.034*np.ones(len(gp)),norm(gn*.4+np.array([0,.5,.3])+sx*np.array([.9,0,0])+r*.1),norm(np.array([0,1.,-.3])+sx*np.array([.35,0,0])+r*.15),6,1.2,(.001,.004));S=pl.enche(gp,G,5000,pe,(.2,.6),.0012);poe_fios(b,S,rng.uniform(.0003,.00045,len(S)),tons(len(S),base),so_perto=1);poe_fios(b,S[::9][:,[0,2,5]],.002,tons(len(S[::9]),base),so_longe=1)
tinge(le,(.62,.05,.04));tinge(no,(.62,.05,.04))
B,c=sobrancelhas(b,pl,'eyebrow010',base*.5,1500);poe_fios(b,B,rng.uniform(.0001,.00014,len(B)),c,so_perto=1);olhos(b)
# cordões de ouro
zs=b.osso('neck_01').head_local.z-.15
OU=(.80,.50,.14);tb=arvore(bl_);l=[]
for m,(lz,lx) in enumerate(((.13,.075),(.20,.085),(.075,.066))):
    Q=[]
    for a in np.linspace(0,2*np.pi,90):
        x=lx*math.sin(a);z=zs+.155-lz*(1+math.cos(a))/2;fr=math.cos(a)>-.35
        h=tb.ray_cast(Vector((x,-.6 if fr else .6,z)),Vector((0,1 if fr else -1,0)));h2=b.t_base.ray_cast(Vector((x,-.6 if fr else .6,z)),Vector((0,1 if fr else -1,0)))
        ys=[q[0].y for q in(h,h2) if q[0] is not None];y=(min(ys)-.005 if fr else max(ys)+.005) if ys else 0;Q.append((x,y,z))
    Q=np.array(Q)
    for _ in range(3):Q[1:-1]=.5*Q[1:-1]+.25*(Q[2:]+Q[:-2])
    l.append(tubo('co',Q,.0024+.0006*np.sin(np.arange(90)*1.9),6))
co_=junta_pecas('cordao',l);tinge(co_,OU,0,.4);uv_caixa(co_,6);b.veste(co_,b.pesos_do_corpo(pontos(co_.data)),.5,obra('0',28,95))
for s_ in(1,-1):
    q=np.array((s_*(rxh+.004),cyh+.0,zo.z-.052));e=tubo('br',[q+np.array((0,.013*math.cos(a),.017*math.sin(a)-.012)) for a in np.linspace(0,2*np.pi,25)],.0022,6);tinge(e,OU,0,.4);uv_caixa(e,6);b.veste_osso(e,'head',.6,obra('0',26,95))
# rodilha e canastra com sardinhas
ro=tubo('rodilha',[(.085*math.cos(a),cyh+.085*math.sin(a),zth+.026+.004*math.sin(a*9)) for a in np.linspace(0,2*np.pi,60)],[.026+.003*math.sin(i*1.4) for i in range(60)],14);tinge(ro,(.85,.85,.85),1.);uv_caixa(ro,3);b.veste_osso(ro,'head',.4,obra('0',90,0,'linho',8))
palha('varina_verga');pf=[(0,0),(.20,0),(.235,.008),(.262,.045),(.285,.095),(.296,.100),(.297,.110),(.284,.112),(.272,.100),(.245,.045),(.21,.018),(0,.018)]
tt=np.linspace(0,1,70);pf=np.stack([np.interp(tt,np.linspace(0,1,len(pf)),[x[i] for x in pf]) for i in(0,1)],1);ca=torno('canastra',pf.tolist(),100);V=pontos(ca.data);a=np.arctan2(V[:,1],V[:,0]);r=np.hypot(V[:,0],V[:,1]);V[:,2]+=.004*np.sin(a*26)*(r>.24);por_uv(ca,np.stack([np.abs(a)/np.pi*3,(V[:,2]+r)*2.6],1));T=lambda V:V*[1.12,.92,1]+[0,cyh,ZB];cola(ca,T(V));tinge(ca,(1,.95,.88));b.veste_osso(ca,'canastra',.6,obra('varina_verga',82))
rs=np.random.default_rng(11);L=[]
for k in range(46):
    a=k*2.399;r=.235*math.sqrt((k+.5)/46);o=peixe(rs.uniform(.17,.21));z=.095+.095*(1-(r/.25)**2)+rs.uniform(-.004,.012);M=Matrix.Translation((r*math.cos(a),r*math.sin(a),z))@Matrix.Rotation(rs.uniform(-.7,.7)+(1.57 if k%5==0 else 0)+math.pi*(k%2),4,'Z')@Matrix.Rotation(rs.uniform(-.25,.25),4,'X')@Matrix.Rotation(rs.choice((-1,1))*rs.uniform(.9,1.4),4,'Y');move(o,M);L.append(o)
pe_=junta_pecas('peixes',L);cola(pe_,T(pontos(pe_.data)));b.veste_osso(pe_,'canastra',.5,obra('0',24,35))
acaba_pele(b,esc*.8,[bl_,sa],[bl_,sa,le,ca]);[acrescenta_ao(o,b.sombra_propria(o,[b.pele,sa,av,ca],raios=10)) for o in(av,ci,le,pe_)]
_g=mov.grava;mov.grava=lambda:_g(('canastra',));exporta(b,mov)

