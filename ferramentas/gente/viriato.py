"""Viriato: guerreiro lusitano, com falcata, escudo redondo, elmo de bronze e manto da cor da equipa."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read())
from movimentos import *
import maos
def grelha(nome,V):V=np.asarray(V,float);n,m=V.shape[:2];return objeto(nome,V.reshape(-1,3),[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)])
T='rehmanpolanski_viking_'
b=Boneco('viriato',dict(gender=1,age=.62,muscle=.95,weight=.62,race=dict(african=.05,asian=0,caucasian=.95)),dict(noseWidth=.3,noseHump=.5,chinWidth=.5,chinProminent=.3,headWidth=.2,cheekbones=.4,noseSize=.3),['eyebrow007','culturalibre_hair_05','rehmanpolanski_beard_viking',T+'tunic',T+'pants',T+'boots'],.2)
pele_tex('viriato',.18,'middleage',tinta=(1,.94,.9))
# ---------------- animações
PAR=dict(tl=-20,cl=30,tr=10,cr=22,al=30,ar=26,bl=-26,br=8,el=-78,er=-42,s1=8,tyl=8,tyr=9,pz=14,sz=-4,hz=-10,hx=-4,ml=1.2,mr=1.25)
def parado(t):
    g=dict(PAR);s=sen(t/2);g.update(s1=8+1.6*s,al=30-1.5*s,ar=26-2*s,er=-42-4*s,el=-78+2*s,hz=-10+5*sen(t/2,.15));return g
def correr(t):
    f=t/.74;C=lambda d:cos_(f+d)
    return dict(PAR,px=7,s1=9,s2=6,pz=8+5*C(0),sz=-4-5*C(0),hz=-2,hx=-10,tl=-14-32*C(0),tr=-14-32*C(.5),cl=24+56*max(0,C(.31))**1.2,cr=24+56*max(0,C(.81))**1.2,fl=10*C(.4),fr=10*C(.9),al=28,bl=-22+8*C(0),el=-80,ar=24,br=6+30*C(.5),er=-62+8*C(.5),salto=4*abs(sen(f,.05)),tyl=3,tyr=3)
Z0={**PAR,'px':0,'salto':0,'dr':0}
atacar=chaves([(0,Z0),(.22,dict(px=-6,pz=-22,sz=-16,hz=16,s1=0,ar=66,br=-118,er=-88,dr=0,tl=-30,cl=36,tr=16,cr=24,al=34,bl=-10,el=-70)),(.40,dict(px=8,pz=24,sz=14,hz=-16,s1=18,ar=30,br=-62,er=-12,tl=-34,cl=40,tr=24,cr=16,al=44,bl=10,el=-64)),(.54,dict(px=12,pz=36,sz=20,hz=-26,s1=22,ar=4,br=-14,er=-18,tl=-36,cl=44,tr=26,cr=18,al=46,bl=16)),(.76,dict(px=4,pz=22,sz=4,ar=20,br=6,er=-36)),(1.0,Z0)])
mov=Movimentos(b,maos.fecho({'r':.0155,'l':.014}),dict(parado=(parado,2.0),correr=(correr,.74),atacar=(atacar,1.0),cair=(queda(PAR),1.1)))
# ---------------- roupa
def cota(x):
    x=x.copy();n=x.shape[0];q=lambda a:int(a*n);k=q(.115);w=q(.10);x[q(.23):q(.23)+k,q(.15):q(.15)+w]=x[q(.335):q(.335)+k,q(.235):q(.235)+w].copy();return (x*1.5+.01)*np.array([1.08,.98,.86])
textura(T+'tunic.jpg','viriato_tunica',2048,cota,.06);textura(T+'pants.jpg','viriato_calcas',1024,lambda x:x*.9);textura(T+'boots.jpg','viriato_botas',1024,lambda x:x*.85)
tu=item(b,T+'tunic',obra('viriato_tunica',72,0,'linho',14),1,.35);P=pontos(tu.data)
tu.data.vertices.foreach_set('co',(P+normais(tu.data)*.004).astype(np.float32).ravel())
ca=item(b,T+'pants',obra('viriato_calcas',86),1,.25);bo=item(b,T+'boots',obra('viriato_botas',62),1,.3)
# manto: meia capa presa nos ombros, simulada
def manto():
    zs=b.osso('clavicle_l').head_local.z+.02;V=[];F=[];na,nz=61,64;L=1.05
    for i in range(nz):
        t=i/(nz-1)
        for j in range(na):
            u=j/(na-1)*2-1;a=u*(1.75-.45*t);r=.17+.10*t;V.append((math.sin(a)*(r+.05*(1-abs(u))*0),.035+math.cos(a)*(.115+.17*t),zs+.035-.05*abs(u)**2-L*t+.02*math.sin(a*9)*t))
    for i in range(nz-1):
        for j in range(na-1):k=i*na+j;F.append((k,k+1,k+na+1,k+na))
    o=objeto('manto',V,F);uniforme(o,.017,3);arruma_normais(o);return o
ma=manto();P=pontos(ma.data);top=P[:,2].max()
# empurra o que nasceu dentro do corpo
t=arvore(b.base)
for i in range(len(P)):
    c,n_,_,_=t.find_nearest(Vector(P[i]));d=(Vector(P[i])-c).dot(n_)
    if d<.03:P[i]+=np.array(n_)*(.03-d)
P=difunde(P,arestas(ma.data),3);ma.data.vertices.foreach_set('co',P.astype(np.float32).ravel())
W=b.pesos_do_corpo(P);k=sm(top-.10,top-.45,P[:,2])[:,None];fixo=np.zeros_like(W);fixo[:,b.nomes.index('spine_02')]=1;W=W*(1-k)+fixo*k
for n in b.nomes:
    if n.startswith(('hand','lowerarm','thigh','calf','upperarm')):W[:,b.nomes.index('spine_03')]+=W[:,b.nomes.index(n)];W[:,b.nomes.index(n)]=0
W=difunde(W,arestas(ma.data),8);V=simula(b,ma,W,PAR,preso=(P[:,2]>top-.045).astype(float),massa=.35,tens=16,dobra=2.2,corpos=[tu],folga=.006,auto=False)
ma.data.vertices.foreach_set('co',V.astype(np.float32).ravel());uv_caixa(ma,1);b.veste(ma,W,.3,obra('0',88,0,'linho',5));bx=sm(.06,.05,P[:,2]-P[:,2].min());tinge(ma,(.85,.85,.85),1.0)
m=ma.modifiers.new('e','SOLIDIFY');m.thickness=.004;aplica(ma);b.veste(ma,b.le_pesos(ma),.35,obra('0',88,0,'linho',5))
# cinto com fivela, alfinetes do manto
pecas=[]
for s in(1,-1):
    o=torno('alfinete',[(.0,.010),(.012,.012),(.018,.008),(.026,.010),(.030,.005),(.028,-.004),(0,-.004)],20,'y');c=b.osso('clavicle_l').tail_local;q,n_,_,_=arvore(tu).ray_cast(Vector((s*.125,-.5,c.z-.03)),Vector((0,1,0)));move(o,Matrix.Translation(q+Vector((0,-.008,0))));tinge(o,(.50,.28,.09),0,.3);b.veste_osso(o,'spine_03',1,obra('0',36,90))
# ---------------- elmo: calote de bronze com aba, nervura e penacho da cor da equipa
zo=b.osso('eye_l').head_local;H=pontos(b.base.data);H=H[H[:,2]>zo.z+.03];cx,cy=0,(H[:,1].min()+H[:,1].max())/2;rx=np.abs(H[:,0]).max()+.012;ry=(H[:,1].max()-H[:,1].min())/2+.012;zt=H[:,2].max()+.014;zb=zo.z+.042
perf=[(1.10,zb-.004),(1.115,zb+.002),(1.10,zb+.008),(1.025,zb+.012),(1.02,zb+.020),(1.035,zb+.026),(1.02,zb+.032)]+[(math.cos(a)*1.0,zb+.034+(zt-zb-.03)*math.sin(a)) for a in np.linspace(.12,1.50,16)]+[(.045,zt+.012),(.05,zt+.02),(.0,zt+.028)]
el=torno('elmo',perf,40);V=pontos(el.data);V[:,0]=V[:,0]*rx+cx;V[:,1]=V[:,1]*ry+cy;a=np.arctan2(V[:,1]-cy,V[:,0]);V[:,2]+=(-.028*sm(0,1,np.sin(a)))*sm(zb+.07,zb,V[:,2]);el.data.vertices.foreach_set('co',V.astype(np.float32).ravel())
am=ruido_suave(V,60,2)[:,0]*.5+ruido_suave(V,170,5)[:,1]*.5;tinge(el,np.array([.52,.30,.11])*(1+am*.9)[:,None]);uv_caixa(el,6);b.veste_osso(el,'head',.6,obra('0',38,92,'lisa',2))
# proteções da cara
for s in(1,-1):
    pts=[(s*(rx*1.03),cy-ry*.10,zb+.012),(s*(rx*.90),cy-ry*.62,zb+.012),(s*(rx*.80),cy-ry*.72,zb-.050),(s*(rx*.76),cy-ry*.58,zb-.095),(s*(rx*.90),cy-ry*.18,zb-.055)];o=objeto('face',pts,[(0,1,2,3,4)]);m=o.modifiers.new('s','SUBSURF');m.subdivision_type='SIMPLE';m.levels=3;m=o.modifiers.new('e','SOLIDIFY');m.thickness=.004;aplica(o);arruma_normais(o);tinge(o,(.50,.28,.10));uv_caixa(o,6);b.veste_osso(o,'head',.5,obra('0',40,92,'lisa',2))
# penacho em crina
n=2600;t=rng.random(n);ang=np.radians(20+158*t);rr=np.array([np.zeros(n),cy-np.cos(ang)*(ry+.004),zb+.03+(zt-zb-.02)*np.clip(np.sin(ang),-.4,1)]).T
rr=np.array([rng.normal(0,.007,n),cy-np.cos(ang)*(ry*.98),zb+.034+(zt-zb-.024)*np.sin(ang)]).T;fora=norm(np.stack([rng.normal(0,.10,n),-np.cos(ang),np.sin(ang)*1.1+.12],1));comp=.075*(.8+.25*np.sin(np.pi*t))*rng.uniform(.85,1.1,n);s=np.linspace(0,1,5)
C=rr[:,None]+fora[:,None]*(comp[:,None]*s)[...,None]+np.array([0,.030,-.012])*(s**2)[None,:,None];poe_fios(b,C,rng.uniform(.0009,.0014,n),tons(n,(.55,.55,.55),.2,0),brilho=2.6,so_perto=1);poe_fios(b,C[::5][:,[0,2,4]],.0034,tons(len(C[::5]),(.55,.55,.55),.2,0),brilho=2.6,so_longe=1)
# ---------------- cabelo comprido e barba
base=np.array((.055,.030,.016));esc=cabelo_zona(b,'culturalibre_hair_05',b.osso('neck_01').head_local.z+.05,.05);P=pontos(b.pele.data)
bb=cabelo_zona(b,'rehmanpolanski_beard_viking',b.osso('neck_01').head_local.z,.022,3)*(P[:,1]<cy+.0)
pl=Pelo(b,b.osso('neck_01').head_local.z-.05)
pe=lambda t,tl:esc[t].mean(1).clip(0,1)**1.5*(pl.V[t][:,:,2].max(1)<zb+.05)*(pl.V[t][:,:,1].min(1)>cy-.022)+1e-12
gp,gn=pl.raizes(1500,pe);r=ruido_suave(gp,55,8);c=.10+.09*sm(cy-.02,cy+.06,gp[:,1]);G=pl.cresce(gp,gn,c,norm(gn*.5+np.array([0,.25,-.9])+r*.3),norm(np.array([0,.10,-1.])+gn*np.array([.25,.1,0])+r*.5),7,1.4,(.002,.014))
G+=np.sin(np.linspace(0,9,7))[None,:,None]*norm(r[:,None]+1e-6)*.0045
S=pl.enche(gp,G,9000,pe,(.3,.75),.003,.06);poe_fios(b,S,rng.uniform(.00030,.00048,len(S)),tons(len(S),base),so_perto=1);S=pl.enche(gp,G[:,[0,3,6]],1000,pe,(.3,.7),.003);poe_fios(b,S,rng.uniform(.0017,.0026,len(S)),tons(len(S),base),so_longe=1)
pb=lambda t,tl:bb[t].mean(1).clip(0,1)**1.3+1e-12;zq=P[bb>.5][:,2].min();gp,gn=pl.raizes(1400,pb);r=ruido_suave(gp,80,4);c=.028+.050*sm(zo.z-.055,zo.z-.115,gp[:,2])*sm(.06,.0,np.abs(gp[:,0]));G=pl.cresce(gp,gn,c,norm(gn*.8+np.array([0,-.1,-.6])+r*.3),norm(np.array([0,-.12,-1.])+r*.55-gp*np.array([3.,0,0])),6,1.3,(.001,.006))
S=pl.enche(gp,G,9000,pb,(.3,.7),.002,.08);poe_fios(b,S,rng.uniform(.00024,.0004,len(S)),tons(len(S),base*1.15),so_perto=1);S=pl.enche(gp,G[:,[0,2,5]],900,pb,(.3,.7),.002);poe_fios(b,S,rng.uniform(.0014,.002,len(S)),tons(len(S),base*1.15),so_longe=1)
B,c=sobrancelhas(b,pl,'eyebrow007',base*.8);poe_fios(b,B,rng.uniform(.00012,.00018,len(B)),c,so_perto=1);poe_fios(b,B[::8][:,[0,2,4]],.0008,c[::8],so_longe=1);olhos(b);log('cabelo')
# ---------------- falcata: lâmina curva que alarga perto da ponta
def falcata():
    n=26;V=[];F=[];z=np.linspace(.05,.62,n);t=(z-.05)/.57;meio=.028*np.sin(t*4.2)*-1+.01*t;larg=(.020+.016*sm(.3,.72,t)*sm(1.0,.80,t)+.002)*np.sqrt(np.clip((1-t)/.22,0,1)).clip(.03,1)
    for i in range(n):
        for y,x in((-1,.0),(-.55,.0032),(.8,.0036),(1,.0025),(1,-.0025),(.8,-.0036),(-.55,-.0032)):V.append((x,meio[i]+y*larg[i],z[i]))
    for i in range(n-1):
        for k in range(7):F.append((i*7+k,i*7+(k+1)%7,(i+1)*7+(k+1)%7,(i+1)*7+k))
    o=objeto('lamina',V,F);arruma_normais(o);tinge(o,(.55,.56,.58));uv_caixa(o,5);k=tubo('punho',[(0,0,-.062),(0,.004,-.02),(0,.002,.02),(0,0,.05)],[.014,.0155,.0145,.017],14);tinge(k,(.05,.024,.012));uv_caixa(k,10);g=caixa('guarda',(.028,.085,.014),(0,.004,.052),.005);tinge(g,(.46,.27,.09));p=torno('pomo',[(0,-.085),(.018,-.08),(.022,-.07),(.014,-.058),(0,-.056)],16);tinge(p,(.46,.27,.09));return o,k,g,p
l,k,g,p_=falcata();na_mao(b,'r',l,obra('0',24,95,'lisa',1));na_mao(b,'r',k,obra('0',70,0,'couro',2));na_mao(b,'r',g,obra('0',36,90));na_mao(b,'r',p_,obra('0',36,90))
# ---------------- escudo: madeira pintada da cor da equipa, aro e umbo de bronze
R=.30;es=torno('escudo',[(0,.052)]+[(R*x,.052*(1-x*x)) for x in np.linspace(.08,1,22)]+[(R,-.012),(R*.5,.020),(0,.036)],56);P=pontos(es.data);q=np.hypot(P[:,0],P[:,1])/R;a=np.arctan2(P[:,1],P[:,0]);frente=P[:,2]>.052*(1-q*q)-.006
raio=(np.abs(((a/(2*np.pi)*8)%1)-.5)<.5-.42*sm(.35,.95,q))&(q>.34)&(q<.80);cor=np.where(raio[:,None],(.70,.62,.45),(.8,.8,.8));eq=np.where(raio,0,1.)*(q<.985)*frente;cor=np.where((~frente)[:,None],(.18,.10,.05),cor);cor=cor*(.86+.3*ruido_suave(P,40,3)[:,0])[:,None]
tinge(es,cor.clip(0,1),eq);por_uv(es,P[:,:2]*2.2)
aro=tubo('aro',[(R*math.cos(x),R*math.sin(x),.0) for x in np.linspace(0,2*math.pi,57)],.011,10);tinge(aro,(.50,.29,.10));um=torno('umbo',[(0,.115),(.018,.112),(.030,.100),(.050,.085),(.068,.068),(.076,.058),(.098,.054),(.100,.046)],32);tinge(um,(.52,.30,.11));cr=[]
for k in range(16):
    x=2*math.pi*k/16;o=torno('cravo',[(0,.010),(.006,.008),(.009,0)],8);move(o,Matrix.Translation((R*.90*math.cos(x),R*.90*math.sin(x),.052*(1-.81)+.001)));cr.append(o)
cr=junta_pecas('cravos',cr);tinge(cr,(.52,.30,.11))
h,F0,K0,N0=palma(b,'l');e=b.osso('lowerarm_l').head_local;c=e.lerp(h,.72)-N0*.062;Z_=(-N0).normalized();X_=F0;Y_=Z_.cross(X_).normalized();X_=Y_.cross(Z_);M=Matrix.Translation(c)@Matrix((X_,Y_,Z_)).transposed().to_4x4()
# costas do escudo: tábuas, duas réguas de ferro, a pega onde a mão fecha e a correia que prende o antebraço
atras_=lambda x,y:(lambda q:.036-.032*q if q<.5 else .020-.064*(q-.5))(min(1,math.hypot(x,y)/R));ta=[];fe=[];Mi=M.inverted();lar=R*.93*2/7
for k in range(7):
    x0,x1=-R*.93+lar*k+.0022,-R*.93+lar*(k+1)-.0022;V=[[(x,y,atras_(x,y)-.005) for y in np.linspace(-1,1,13)*math.sqrt(max(.0001,(R*.965)**2-x*x))] for x in(x0,x0+.004,*np.linspace(x0+.012,x1-.012,6),x1-.004,x1)];V[0]=[(x,y,z+.004) for x,y,z in V[0]];V[-1]=[(x,y,z+.004) for x,y,z in V[-1]]
    o=grelha('tabua',V);tinge(o,np.array((.27,.145,.062))*(.65+.7*((k*37)%10)/10));por_uv(o,np.array(V).reshape(-1,3)[:,:2]*2.2+k*.31);ta.append(o)
ta=junta_pecas('tabuas',ta);pg=Mi@Vector(h+F0*.082+N0*.03);ey=pg.y
for s in(1,-1):
    xs=np.linspace(-.225,.225,15);y=ey+s*.064;V=[[(x,y+dy,atras_(x,y)-.007-(.0045 if abs(dy)<.012 else 0)) for x in xs] for dy in(-.0135,-.011,.011,.0135)];fe.append(grelha('regua',V))
    for x in(-.21,-.10,.03,.21):o=torno('prego',[(0,.0075),(.005,.006),(.0075,0)],8);move(o,Matrix.Translation((x,y,atras_(x,y)-.011))@Matrix.Rotation(math.pi,4,'X'));fe.append(o)
zf=atras_(pg.x,ey+.064)-.008;pe_=[(pg.x,ey+s*.064,zf) if i==0 else (pg.x,ey+s*yy,pg.z+dz) for s,ls in((1,((.064,0),(.064,.030),(.060,.010),(.050,.001))),(-1,((.050,.001),(.060,.010),(.064,.030),(.064,0)))) for i,(yy,dz) in (enumerate(ls) if s>0 else ((3-j,q) for j,q in enumerate(ls)))]
fe.append(tubo('pega',pe_,.0068,10));fe=junta_pecas('ferros',fe);tinge(fe,(.30,.27,.24));pu_=tubo('punho',[(pg.x,ey+y,pg.z) for y in(-.050,-.030,0,.030,.050)],[.0115,.013,.014,.013,.0115],14);tinge(pu_,(.20,.085,.035));uv_caixa(pu_,10)
tr_=[arvore(tu),b.t_base];xc=-.085;eM=M.to_3x3();ei=Mi@Vector(e);hi=Mi@Vector(h);cor_=[]   # a correia mede o braço e a manga e passa-lhes por cima
for x in np.linspace(xc-.019,xc+.019,5):
    ce=ei.lerp(hi,(x-ei.x)/(hi.x-ei.x));li=[]
    for a in np.linspace(math.radians(-8),math.radians(188),19):
        d=Vector((0,math.cos(a),-math.sin(a)));r=.040
        for t in tr_:
            q=t.ray_cast(M@(ce+d*.13),eM@(-d),.13)
            if q[0] is not None:r=max(r,.13-q[3])
        li.append(ce+d*(r+.006))
    li=[Vector((x,li[0].y+.010,atras_(x,li[0].y)-.004)),*li,Vector((x,li[-1].y-.010,atras_(x,li[-1].y)-.004))];cor_.append([tuple(q) for q in li])
co_=grelha('correia',cor_);engrossa(co_,.004);tinge(co_,(.24,.10,.04));uv_caixa(co_,4)
for o,m_ in((ta,obra('0',72,0,'madeira',1)),(fe,obra('0',48,85)),(pu_,obra('0',74,0,'couro',2)),(co_,obra('0',62,0,'couro',7))):arruma_normais(o);move(o,M);b.veste_osso(o,'lowerarm_l',.6,m_)
for o,m_,lg in((es,obra('0',58,0,'madeira',1),.5),(aro,obra('0',36,90),.4),(um,obra('0',32,90),.6),(cr,obra('0',36,90),.5)):move(o,M);b.veste_osso(o,'lowerarm_l',lg,m_)
acaba_pele(b,np.maximum(esc,bb*.75),[tu,ca,bo],[tu,ca,bo,ma]);acrescenta_ao(ma,b.sombra_propria(ma,[b.pele,tu,ma],raios=10));exporta(b,mov)
