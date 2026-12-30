"""A Fadista: vestido preto comprido, xaile da cor da equipa com franjas, carrapito com cravo e guitarra portuguesa."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read())
from movimentos import *
b=Boneco('fadista',dict(gender=0,age=.55,muscle=.45,weight=.48,race=dict(african=.1,asian=0,caucasian=.9)),dict(noseWidth=-.1,noseHump=.15,cheekbones=.35,lips=.35,eyeSize=.1,chinWidth=.05),['eyebrow010','short02','toigo_long_full_skirt','toigo_basic_tucked_t-shirt','toigo_ankle_boots_female'],.16)
pele_tex('fadista',.12,'young','female',tinta=(1.02,.95,.92))
# lábios pintados: a zona da boca na textura
PAR=dict(tl=-7,cl=10,tr=6,cr=8,s1=2,tyl=3,tyr=3,pz=4,hx=-6,hz=6,tr_=0)
def parado(t):
    g=dict(PAR);s=sen(t/2);g.update(s1=2+1.4*s,sz=3*sen(t/2,.2),hz=6+7*sen(t/2,.15),hx=-6-3*s,toque=.5*sen(2*t));return g
def correr(t):
    f=t/.72;C=lambda d:cos_(f+d)
    return dict(PAR,px=4,s1=4,s2=3,pz=5*C(0),sz=-5*C(0),hz=3*C(0),hx=-5,tl=-9-22*C(0),tr=-9-22*C(.5),cl=16+42*max(0,C(.31)),cr=16+42*max(0,C(.81)),salto=2.6*abs(sen(f,.05)),toque=0)
Z0={**PAR,'px':0,'salto':0,'toque':0}
atacar=chaves([(0,Z0),(.22,dict(px=-6,s1=-6,hx=-14,sz=-6,toque=1.6,tl=-10,cl=16)),(.40,dict(px=4,s1=9,hx=-10,sz=5,toque=-1.8,tl=-20,cl=20,tr=12,cr=10)),(.58,dict(px=5,s1=10,hx=-12,toque=-1.2)),(.80,dict(toque=.6,s1=5)),(1.0,Z0)])
MEM={}
zs3=b.osso('spine_03').head_local
def toca(g):
    """as mãos vão às cordas; a guitarra acompanha o peito"""
    if g('deita',0)>.01 and 'cai' in MEM:pass
    pb=b.arm.pose.bones;R=pb['spine_03'].matrix@b.osso('spine_03').matrix_local.inverted()
    for l in 'lr':
        for q in pb:
            if q.name.endswith('_'+l) and any(x in q.name for x in('upperarm','lowerarm','hand','index','middle','ring_','pinky','thumb')):q.matrix_basis=Matrix()
    bpy.context.view_layer.update();ob=set(bpy.data.objects);R3=R.to_3x3();ex=(R3@Vector(EIXO)).normalized();k=g('toque',0)
    agarra(b.p,'l',R@Vector(MAO_E),-ex,tuple(R@Vector((.75,.15,zs3.z-.45))));d=(R3@Vector((0,-.25,-1))).normalized()
    agarra(b.p,'r',R@(Vector(MAO_D)+Vector((0,-.004,.020*k))),d,tuple(R@Vector((-.75,.30,zs3.z-.15))))
    for o in set(bpy.data.objects)-ob:bpy.data.objects.remove(o)
    fecha(b.p,'r',(-34,-40,-20));fecha(b.p,'l',(-14,-10,-5))
# guitarra: eixo do braço, da caixa para a mão esquerda dela (+x)
EIXO=norm(np.array([.90,-.10,.40]));CX=np.array([-.075,-.235,zs3.z-.135]);FR=norm(np.array([.02,-1.,.10]));FR=norm(FR-EIXO*(FR@EIXO));LD=np.cross(EIXO,FR)
MAO_E=CX+EIXO*.47-FR*.012;MAO_D=CX-EIXO*.03+FR*.058+LD*.02
mov=Movimentos(b,fecha,dict(parado=(parado,2.0),correr=(correr,.72),atacar=(atacar,1.0),cair=(queda(PAR),1.1)),toca)
zo=b.osso('eye_l').head_local;zc=b.osso('head').head_local.z;zn=b.osso('neck_01').head_local
# ---------------- vestido: corpete justo de manga comprida e saia rodada, preto com brilho
textura('toigo_basic_tucked_t-shirt.jpg','fadista_veludo',1024,lambda x:.80+(x-np.median(x))*1.2)
co=copia(b.base,'corpete');co.modifiers.clear();W=b.W0;P=pontos(co.data);mao=sum(W[:,b.nomes.index(n)] for n in b.nomes if n.startswith(('hand','thumb','index','middle','ring_','pinky')));ax=np.abs(P[:,0]);dec=zn.z+.030-.095*np.clip(1-(ax/.12)**2,0,1)*(P[:,1]<-.0);cintura=b.osso('spine_01').head_local.z-.05
f=np.maximum(np.maximum(np.where(ax<.17,P[:,2]-dec,-.05),np.where(ax<.33,cintura-P[:,2],-1)),(mao-.35)*.1);co['x']=0;corta_campo(co,f);solda(co);maior_ilha(co);subdiv(co,1);alisa(co,5);P=pontos(co.data);W=difunde(b.pesos_do_corpo(P),arestas(co.data),4);co.data.vertices.foreach_set('co',(P+normais(co.data)*.006).astype(np.float32).ravel());tinge(co,(.020,.017,.020),0,.05);uv_caixa(co,1);b.veste(co,W,.2,obra('0',62,0,'linho',9))
sa=b.itens['toigo_long_full_skirt'];sa.modifiers.clear();subdiv(sa,1);P=pontos(sa.data);zt=P[:,2].max();zm=P[:,2].min();W=difunde(b.le_pesos(sa),arestas(sa.data),12);q=P.copy();k=sm(zt-.2,zm,P[:,2])[:,None];q[:,:2]=q[:,:2]*(1+.10*k);q[:,2]-=.10*k[:,0];sa.data.vertices.foreach_set('co',q.astype(np.float32).ravel());P=q
V=simula(b,sa,W,dict(tl=-7,cl=10,tr=6,cr=8,al=70,ar=70),preso=sm(zt-.12,zt-.05,P[:,2]),massa=.36,tens=15,dobra=1.4,quadros=46,entrada=20,folga=.006,auto=False);sa.data.vertices.foreach_set('co',V.astype(np.float32).ravel())
n=1024;yy=np.arange(n)/(n-1.);xx=np.arange(n)/n;im=np.zeros((n,n,3));im[:]=(.150,.135,.150);X_,Y_=np.meshgrid(xx,yy);ren=(np.abs(Y_-.905-.010*np.abs(np.sin(X_*np.pi*24)))<.0028)|(np.abs(Y_-.955)<.002)|((((X_*24)%1-.5)**2*1.7+((Y_-.93)/.020)**2)<.10);im[ren]=(.62,.46,.20);textura(Image.fromarray((im*255).astype(np.uint8)),'fadista_saia',1024)
ang=np.arctan2(P[:,0],-(P[:,1]-P[:,1].mean()));tinge(sa);por_uv(sa,np.stack([np.abs(ang)/np.pi*2,((P[:,2]-P[:,2].min())/(zt-P[:,2].min()))],1));b.veste(sa,W,.4,obra('fadista_saia',58,0,'linho',5));textura('toigo_ankle_boots_female.jpg','fadista_botas',1024,lambda x:x*.10);bo=item(b,'toigo_ankle_boots_female',obra('fadista_botas',35),1,.25);bpy.data.objects.remove(b.itens.pop('toigo_basic_tucked_t-shirt'))
# ---------------- xaile: manto curto à volta dos ombros, cruzado à frente por baixo da guitarra, bordado e com franjas
na,nz=121,40;V=[];F=[];U=[]
ts=[arvore(co),b.t_base]
def fora(p,d):
    for tr in ts:
        c,nn,_,_=tr.find_nearest(Vector(p));q=(Vector(p)-c).dot(nn)
        if q<d and (Vector(p)-c).length<.12:p=np.array(p)+np.array(nn)*(d-q)
    return np.array(p)
for i in range(nz):
    t=i/(nz-1)
    for j in range(na):
        u=j/(na-1)*2-1;a=u*(math.pi*.93);r0=.085+.17*sm(0,.35,t)+.06*t;ry=.075+.085*sm(0,.4,t)+.05*t;costas=max(0,math.cos(a));z=zn.z+.030-.02*abs(u)-t*(.27+.30*costas**1.5);V.append((math.sin(a)*r0,.012+math.cos(a)*ry,z));U.append((u*2,1-t))
for i in range(nz-1):
    for j in range(na-1):k=i*na+j;F.append((k,k+1,k+na+1,k+na))
xa=objeto('xaile',V,F);P=np.array([fora(p,.014) for p in pontos(xa.data)]);P=difunde(P,arestas(xa.data),3);P=np.array([fora(p,.012) for p in P]);xa.data.vertices.foreach_set('co',P.astype(np.float32).ravel());arruma_normais(xa)
sem=[(('upperarm_l','lowerarm_l','hand_l'),'clavicle_l'),(('upperarm_r','lowerarm_r','hand_r'),'clavicle_r'),(('head',),'neck_01')];t=1-np.array(U)[:,1];W=b.pesos_do_corpo(P);Wm=b.pesos_do_corpo(P,sem);W=difunde(W*.5+Wm*.5,arestas(xa.data),14)
V=simula(b,xa,W,PAR,preso=np.maximum(sm(.10,.02,t),sm(.93,.99,np.abs(np.array(U)[:,0]/2))),massa=.25,tens=13,dobra=1.2,quadros=44,entrada=20,corpos=[co],folga=.010,auto=False);xa.data.vertices.foreach_set('co',V.astype(np.float32).ravel())
n=1024;X_,Y_=np.meshgrid(np.arange(n)/n,np.arange(n)/n);im=np.zeros((n,n,3));im[:]=(.10,.20,.86);cr=(.93,.86,.72)
def flor(cx,cy,r,pet=5,f=0):
    dx=(X_-cx+.5)%1-.5;dy=Y_-cy;q=np.hypot(dx,dy);a=np.arctan2(dy,dx)+f;return (q<r*(.62+.38*np.abs(np.cos(a*pet/2)))),(q<r*.24)
for k in range(8):
    for cy_,r,pt in((.80,.050,6),(.62,.026,5),(.93,.022,5)):
        m,c=flor((k+.5*(cy_<.7))/8,cy_,r,pt,k);im[m]=cr;im[c]=(.70,.10,.08)
fol=np.abs(Y_-.70-.022*np.sin(X_*2*np.pi*8))<.0035;im[fol]=cr;im[np.abs(Y_-.985)<.006]=cr;textura(Image.fromarray((im*255).astype(np.uint8)),'fadista_xaile_eq',1024,None,.03);por_uv(xa,np.array(U)*[.5*2,1]);tinge(xa);b.veste(xa,W,.35,obra('fadista_xaile_eq',74,0,'linho',6));i0=(nz-1)*na;q=np.repeat(V[i0:i0+na],40,0);q=q+rng.random((len(q),1))*np.repeat(np.r_[np.diff(V[i0:i0+na],axis=0),[[0,0,0]]],40,0);WW=np.repeat(W[i0:i0+na],40,0);d=norm(np.array([0,0,-1.])+rng.normal(0,.09,(len(q),3)));S=q[:,None]+d[:,None]*(np.linspace(0,1,5)[None,:,None]*rng.uniform(.13,.155,len(q))[:,None,None]);S=S+norm(q*[1,1,0])[:,None]*(.006*np.sin(np.linspace(0,3,5)))[None,:,None]
poe_fios(b,S,.0008,np.full((len(S),3),.60),W=WW,brilho=2.4,so_perto=1);poe_fios(b,S[::9][:,[0,2,4]],.0050,np.full((len(S[::9]),3),.60),W=WW[::9],brilho=2.4,so_longe=1);engrossa(xa,.0025)
# ---------------- cabelo apanhado num carrapito alto, para se ver de frente e de cima, com um cravo
esc=cabelo_zona(b,'short02',1.38,.03,5);H=pontos(b.pele.data);H=H[H[:,2]>zo.z];yb=H[:,1].max();pl=Pelo(b,1.35);base=np.array((.016,.010,.008));CA=np.array([0,yb-.018,zo.z+.092]);pe=lambda t,tl:esc[t].mean(1).clip(0,1)**1.4+1e-12;gp,gn=pl.raizes(2600,pe);P=[gp-gn*.0008];K=9
for k in range(1,K):
    a=P[-1];d=CA-a;L=np.linalg.norm(d,axis=1,keepdims=True);q=a+d/np.maximum(L,1e-6)*np.minimum(L,np.linalg.norm(CA-gp,axis=1,keepdims=True)*1.45/(K-1))
    for i in range(len(q)):
        h=pl.bv.find_nearest(Vector(q[i]),.08)
        if h[0] is not None:
            dd=(Vector(q[i])-h[0]).dot(h[1]);m=.0025+.006*math.sin(math.pi*k/(K-1))
            if dd<m:q[i]+=np.array(h[1])*(m-dd)
    P.append(q)
G=np.stack(P,1);G=G+ruido_suave(gp,90,3)[:,None]*np.sin(np.linspace(0,np.pi,K))[None,:,None]*.0022
S=pl.enche(gp,G,13000,pe,(.3,.7),.0008,.01);poe_fios(b,S,rng.uniform(.00028,.00042,len(S)),tons(len(S),base),so_perto=1);S=pl.enche(gp,G[:,[0,2,5,8]],2700,pe,(.3,.7),.0008,.0);poe_fios(b,S,rng.uniform(.0030,.0042,len(S)),tons(len(S),base),so_longe=1)
def novelo(n,K):
    a0=rng.random(n)*6.28;t=np.linspace(0,1,K);R=.030+rng.normal(0,.0015,n);th=rng.random(n)*6.28;giro=a0[:,None]+t[None]*3.4;tor=th[:,None]+t[None]*2.6;r=.0185*np.sqrt(rng.uniform(.80,1,n))[:,None];x=(R[:,None]+r*np.cos(tor))*np.cos(giro);z=(R[:,None]+r*np.cos(tor))*np.sin(giro);y=r*np.sin(tor)*1.15;return CA+np.array([0,.012,0])+np.stack([x,y,z],2)
S=novelo(5200,9);poe_fios(b,S,rng.uniform(.0003,.00045,len(S)),tons(len(S),base),so_perto=1);S=novelo(620,5);poe_fios(b,S,.0030,tons(len(S),base),so_longe=1);mi=torno('miolo',[(0,.013),(.034,.012),(.044,0),(.034,-.012),(0,-.013)],20,'y');move(mi,Matrix.Translation(CA+np.array([0,.012,0])));tinge(mi,(.012,.008,.006));b.veste_osso(mi,'head',.4,obra('0',70))
B,c=sobrancelhas(b,pl,'eyebrow010',base*.9,1500,(.004,.007));poe_fios(b,B,rng.uniform(.0001,.00015,len(B)),c,so_perto=1);poe_fios(b,B[::8][:,[0,2,4]],.0007,c[::8],so_longe=1);olhos(b)
pet=[];cr_=np.array([-.068,yb-.085,zo.z+.070]);nf=norm(np.array([-.72,-.35,.60]));u=norm(np.cross(nf,[0,0,1]));w=np.cross(nf,u)
for k in range(30):
    a=k*2.4;r=.009+.027*math.sqrt(k/30);d=u*math.cos(a)+w*math.sin(a);l=np.cross(nf,d);vs=[];ls=.018
    for i in range(5):
        for j in range(5):s_=i/4;q=(j/4*2-1);vs.append(cr_+d*(r*(.3+.9*s_))+l*q*ls*(.3+.8*s_)+nf*(.020*(1-k/30)+.010*s_*(1-.6*k/30)+.0022*math.sin(q*9+k)*s_))
    pet.append(objeto('petala',vs,[(i*5+j,i*5+j+1,i*5+j+6,i*5+j+5) for i in range(4) for j in range(4)]))
pet=junta_pecas('cravo',pet);tinge(pet,np.array((.62,.012,.018))*(1+.4*ruido_suave(pontos(pet.data),200,2)[:,:1]));b.veste_osso(pet,'head',.4,obra('0',70))
for s in(1,-1):   # brincos de filigrana
    p=np.array(b.itens['eyelashes01'].location) if False else None;q=pl.V[(np.sign(pl.V[:,0])==s)&(np.abs(pl.V[:,2]-(zo.z-.030))<.010)];q=q[np.abs(q[:,0]).argmax()];e=junta_pecas('brinco',[tubo('a',[(q[0]+s*.002+.0*math.cos(a),q[1]+.009*math.cos(a),q[2]-.014+.011*math.sin(a)) for a in np.linspace(0,2*math.pi,25)],.0015,6),torno('g',[(0,.004),(.004,0),(0,-.006)],10)]);v=pontos(e.data);m=np.linalg.norm(v,axis=1)<.02;v[m]+=np.array([q[0]+s*.002,q[1],q[2]-.028]);e.data.vertices.foreach_set('co',v.astype(np.float32).ravel());tinge(e,(.80,.50,.14),0,.4);b.veste_osso(e,'head',.6,obra('0',30,95))
# ---------------- guitarra portuguesa: caixa em pera, boca redonda, braço, leque de afinação e doze cordas
Mg=Matrix((LD,FR,EIXO)).transposed();Mg=Matrix.Translation(Vector(CX))@Mg.to_4x4()
def contorno(e=1.0,n=72):
    r=[]
    for k in range(n):a=2*math.pi*k/n;x=math.cos(a);z=math.sin(a);R=.158*(1-.10*max(0,z)**2);r.append((x*R*e*(1-.22*max(0,z)**1.5),z*(.150+.050*max(0,z)**2)*e))
    return r
def placa(nome,cs,y0,y1,cor):
    n=len(cs);V=[(x,y0,z) for x,z in cs]+[(x,y1,z) for x,z in cs];F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(k,k+n,(k+1)%n+n,(k+1)%n) for k in range(n)];o=objeto(nome,V,F);arruma_normais(o);o['c']=0;tinge(o,cor);return o
cl=contorno();gt=[];lado_=placa('ilharga',cl,-.040,.038,(.20,.065,.022));bisela(lado_,.006,3);tinge(lado_,(.20,.065,.022));tp=placa('tampo',contorno(.985),.0385,.0400,(.66,.36,.13));bo2=torno('boca',[(0,.0412),(.036,.0412)],32,'y');tinge(bo2,(.012,.008,.006));ros=torno('roseta',[(.036,.0408),(.037,.0420),(.050,.0420),(.051,.0408)],40,'y');P=pontos(ros.data);a=np.arctan2(P[:,2],P[:,0]);tinge(ros,np.where((np.sin(a*20)>0)[:,None],(.75,.68,.50),(.06,.03,.02)))
for o in(bo2,ros):v=pontos(o.data);v[:,1]=np.abs(v[:,1]);v[:,2]+=.045;o.data.vertices.foreach_set('co',v.astype(np.float32).ravel())
fr_=[(x,z) for x,z in contorno(1.0)];fi=tubo('filete',[(x,.0390,z) for x,z in fr_]+[(fr_[0][0],.0390,fr_[0][1])],.0028,6,cima=(0,1,0));tinge(fi,(.72,.64,.46));br=caixa('braco',(.050,.022,.40),(0,.030,.375),.006);tinge(br,(.16,.055,.022));es=caixa('escala',(.052,.006,.47),(0,.0445,.335),.0015);tinge(es,(.022,.014,.010));tr_=[]
for k in range(14):z=.545-.0405*k*(1-.018*k);tr_.append(caixa('t',(.050,.0022,.0018),(0,.0482,z),0))
tr_=junta_pecas('trastos',tr_);tinge(tr_,(.70,.62,.45));cv=caixa('cavalete',(.095,.010,.007),(0,.045,-.062),.002);tinge(cv,(.75,.70,.58))
cab=placa('cabeca',[(-.026,.57),(.026,.57),(.040,.625),(.046,.665),(.030,.690),(0,.700),(-.030,.690),(-.046,.665),(-.040,.625)],.022,.040,(.16,.055,.022));leq=placa('leque',[(0,.60)]+[(math.sin(a)*.062,.605+math.cos(a)*.072) for a in np.linspace(-1.05,1.05,24)],.0405,.0435,(.66,.60,.50));car=[]
for k,a in enumerate(np.linspace(-.92,.92,12)):o=torno('c',[(0,.010),(.0045,.009),(.0045,0),(0,0)],8,'y');v=pontos(o.data);v[:,1]=np.abs(v[:,1])+.0435;v[:,0]+=math.sin(a)*.052;v[:,2]+=.605+math.cos(a)*.060;o.data.vertices.foreach_set('co',v.astype(np.float32).ravel());car.append(o)
car=junta_pecas('cravelhas',car);tinge(car,(.75,.70,.62));co_=[]
for k in range(12):x=(k//2-2.5)*.0072+(.0011 if k%2 else -.0011);co_.append(tubo('corda',[(x*1.35,.0500,-.062),(x,.0505,.57),(x*1.9,.0460,.635)],.00055,4))
co_=junta_pecas('cordas',co_);tinge(co_,(.80,.78,.72));mad=obra('0',26,0,'madeira',1);met=obra('0',30,92)
for o,m,l in((lado_,mad,.5),(tp,mad,.5),(bo2,obra('0',90),1),(ros,mad,.5),(fi,mad,.3),(br,mad,.5),(es,mad,.5),(tr_,met,.0),(cv,mad,.6),(cab,mad,.6),(leq,met,.6),(car,met,.4),(co_,met,.0)):
    uv_caixa(o,2.2);move(o,Mg)
    if l==0:o['so_perto']=1;l=1
    b.veste_osso(o,'spine_03',l,m)
acaba_pele(b,esc,[co,sa,bo],[co,xa,sa],tira=lambda P:P[:,2]<.15);acrescenta_ao(xa,b.sombra_propria(xa,[b.pele,co,xa,lado_],raios=10));exporta(b,mov)
