"""O Craque. python3 craque.py  (precisa de cam.npz e cal.npz: camisola e calções já simulados)"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.dirname(os.path.abspath(__file__))+'/gente.py').read())
from movimentos import *
import maos
b=Boneco('craque',dict(gender=1,age=.52,muscle=.8,weight=.42,race=dict(african=.35,asian=.05,caucasian=.6)),dict(noseWidth=.35,noseHump=.4,chinWidth=.4,lips=.35,headWidth=.15,earSize=.2,cheekbones=.2),['short01','eyebrow003','shoes06'],.36)
# ---------------- animações
PAR=dict(tl=-13,cl=24,tr=5,cr=16,al=36,ar=34,bl=2,br=-4,el=20,er=14,s1=5,tyl=5,tyr=5,hx=-3,ml=.4,mr=.4)   # braços caídos, um pouco à frente do corpo
def parado(t):
    g=dict(PAR);s=sen(t/2);g.update(s1=5+1.6*s,al=36-1.5*s,ar=34-1.5*s,el=20-2*s,er=14-2*s,sz=2*sen(t/2,.2),hz=5*sen(t/2,.1));return g
def correr(t):
    f=t/.7;C=lambda d:cos_(f+d)
    return dict(px=5,s1=6,s2=5,pz=7*C(0),sz=-8*C(0),hz=4*C(0),hx=-8,tl=-14-34*C(0),tr=-14-34*C(.5),cl=22+62*max(0,C(.31))**1.2,cr=22+62*max(0,C(.81))**1.2,fl=12*C(.4),fr=12*C(.9),al=30,ar=30,bl=4+38*C(0),br=4+38*C(.5),el=-78+12*C(0),er=-78+12*C(.5),salto=4.5*abs(sen(f,.05)),tyl=1,tyr=1)
Z0={**PAR,'pz':0,'sz':0,'px':0,'hz':0,'fr':0,'fl':0,'salto':0}
atacar=chaves([(0,Z0),(.24,dict(px=8,pz=16,s1=8,sz=-14,hz=5,hx=12,tr=42,cr=80,fr=26,tl=-26,cl=24,fl=0,tyr=12,tyl=-3,al=-22,ar=-8,bl=-36,br=34,el=-28,er=-34)),(.40,dict(px=-6,pz=-6,s1=10,sz=4,hx=14,tr=-34,cr=16,fr=34,tl=-10,cl=16,al=-14,ar=6,bl=18,br=-14,el=-30,er=-36,tyr=3)),(.54,dict(px=-12,pz=-20,s1=16,sz=13,hx=4,tr=-84,cr=12,fr=26,tl=2,cl=8,al=4,ar=0,bl=36,br=-46,el=-34,er=-30,salto=3)),(.75,dict(px=-2,pz=-8,sz=5,tr=-40,cr=40,fr=8,tl=-6,cl=16,al=24,ar=20,salto=0)),(1.0,Z0)])
mov=Movimentos(b,maos.fecho(),dict(parado=(parado,2.0),correr=(correr,.7),atacar=(atacar,1.0),cair=(queda(PAR),1.1)))
# ---------------- camisola e calções: vêm da simulação e voltam ao repouso com as dobras
SIM=dict(PAR);SIM.update(al=38,ar=35,bl=8,br=2,el=-13,er=-9,s1=3,tyl=-1,tyr=0,ml=.45*.42,mr=.45*.42,tl=-9,cl=14,tr=4,cr=9,hx=-1,hz=9,sz=2,pz=-3)
mov.pose(lambda n,d=0:SIM.get(n,d));M=b.matrizes();mov.limpa();roupa=[]
for n in('cam','cal'):
    z=np.load(os.path.dirname(os.path.abspath(__file__))+'/dados/'+n+'.npz');r=z['r'].astype(float);o=objeto('pano_'+n,z['v'],z['f']);ed=arestas(o.data)
    W=difunde(b.pesos_do_corpo(r),ed,36 if n=='cam' else 10)
    P=b.dobra(z['v'].astype(float),W,True,M);o.data.vertices.foreach_set('co',P.astype(np.float32).ravel());o.data.update()
    bm=bmesh.new();bm.from_mesh(o.data);bd=[v.index for v in bm.verts if v.is_boundary];bm.free();ds={}
    for k,cond in(('gola',lambda i:(n=='cam' and r[i,2]>1.36 and abs(r[i,0])<.16) or (n=='cal' and r[i,2]>.95)),('bainha',lambda i:not((n=='cam' and r[i,2]>1.36 and abs(r[i,0])<.16) or (n=='cal' and r[i,2]>.95)))):
        ix=[i for i in bd if cond(i)];t=KDTree(len(ix));[t.insert(r[i],i) for i in ix];t.balance();ds[k]=np.array([t.find(Vector(p))[2] for p in r])
    por_uv(o,r[:,[0,2]]);por_uv(o,r[:,[1,2]],'UV2')
    if n=='cam':
        k=sm(.03,.008,ds['gola'])[:,None];P=P*(1-k)+difunde(P,ed,25)*k;Q=P[bd];o.data.vertices.foreach_set('co',P.astype(np.float32).ravel());P=P+normais(o.data)*(sm(.017,.013,ds['gola'])*.0013)[:,None];o.data.vertices.foreach_set('co',P.astype(np.float32).ravel())
    b.veste(o,W,.16 if n=='cam' else .13,'pano_'+n);roupa.append(o);o['ds']=0;cor_vertice(o,np.stack([(r[:,1]<-.02).astype(float),(ds['gola']/.05).clip(0,1),(ds['bainha']/.05).clip(0,1),np.ones(len(r))],1))
# os calções acabam debaixo da camisola, que fica sempre por fora
ca,cl=roupa;P=pontos(ca.data);t=arvore(cl);lim=np.where(P[:,2]<1.0)[0]
for i in lim:
    c,n_,_,_=t.find_nearest(Vector(P[i]));d=(Vector(P[i])-c).dot(n_)
    if d<.011:P[i]+=np.array(n_)*(.011-d)
ca.data.vertices.foreach_set('co',P.astype(np.float32).ravel());apaga_faces(cl,pontos(cl.data)[:,2]>.885)
# ---------------- meias e chuteiras
mei=copia(b.base,'meias');mei.modifiers.clear();corta(mei,(0,0,.05),(0,0,-1));corta(mei,(0,0,.462),(0,0,1));P=pontos(mei.data);apaga_faces(mei,np.abs(P[:,0])>.33);subdiv(mei,1);R=pontos(mei.data);W=b.pesos_do_corpo(R);z=R[:,2];ang=np.arctan2(R[:,1]+.02,np.abs(R[:,0])-.18)
dob=np.sin(z*230+1.6*np.sin(ang*2+R[:,0]*9)+1.1*np.sin(ang*3+z*40))*.5+np.sin(z*410+2*np.sin(ang+1))*.25;amp=.0022*sm(.24,.09,z)+.0011*sm(.36,.42,z)*sm(.445,.43,z)+.0004
mei.data.vertices.foreach_set('co',(R+normais(mei.data)*(.0045+amp*dob+.0022*sm(.418,.422,z))[:,None]).astype(np.float32).ravel());por_uv(mei,np.stack([ang*.055,z],1));b.veste(mei,W,.3,'meias')
sho=b.itens['shoes06'];sho.modifiers.clear();corta(sho,(0,0,.086),(0,0,1));subdiv(sho,1);b.veste(sho,b.pesos_do_corpo(pontos(sho.data)),.25,'chuteiras')
# ---------------- pele e cabelo
t_cab=arvore(b.itens['short01']);P=pontos(b.pele.data);N=normais(b.pele.data);esc=np.zeros(len(P))
for i in np.where(P[:,2]>1.55)[0]:
    if t_cab.ray_cast(Vector(P[i])-Vector(N[i])*.004,Vector(N[i]),.03)[0] is not None:esc[i]=1
esc=difunde(esc,arestas(b.pele.data),5);bpy.data.objects.remove(b.itens['short01'])
pl=Pelo(b,1.5);peso=lambda t,tl:esc[t].mean(1).clip(0,1)**1.5*(pl.V[t][:,:,2].min(1)>1.55)+1e-12
def penteado(p,n,dens,K):
    x,y,z=p.T;topo=sm(.25,.72,n[:,2])*sm(1.70,1.735,z);frente=sm(-.05,-.135,y);alt=sm(1.60,1.72,z);comp=((.0025+.0075*alt)*(1-topo)+topo*(.017+.011*frente))*(.55+.45*np.clip(dens*1.3,0,1));r=ruido_suave(p,70,3);r2=ruido_suave(p,190,4);tp=topo[:,None];ld=sm(-.075,.0,x)[:,None]
    d0=norm(n*(.55+.45*tp)+tp*(np.array([.7,0,0])*ld+np.array([0,.35,.1]))+(1-tp)*np.array([0,.35,-1.])*1.3+r*.25);d1=norm(tp*(np.array([0,.8,0])+np.array([.55,0,0])*(1.5*ld-.35*sm(-.03,-.075,x)[:,None])+np.array([0,0,-.25])+n*.05)+(1-tp)*(np.array([0,.45,-1.])+n*.12)+r*.45+r2*.30)
    return pl.cresce(p,n,comp,d0,d1,K)
gp,gn=pl.raizes(3800,peso);G=penteado(gp,gn,pl.valor(esc,gp),6);log('guias')
base=(.020,.0125,.0085)
def poe_fios(P,l,c,**k):
    o=fita('fio',P,l,c);b.veste_osso(o,'head',1,'fio')
    for a,v in k.items():o[a]=v
S=pl.enche(gp,G[:,[0,1,2,3,5]],15000,peso);poe_fios(S,rng.uniform(.00024,.00038,len(S)),tons(len(S),base),so_perto=1)
S=pl.enche(gp,G[:,[0,2,5]],2600,peso);poe_fios(S,rng.uniform(.0011,.0018,len(S)),tons(len(S),base),so_longe=1)
B,c=sobrancelhas(b,pl,'eyebrow003',np.array(base)*.8);poe_fios(B,rng.uniform(.0001,.00016,len(B)),c,so_perto=1);poe_fios(B[::8][:,[0,2,4]],.0007,c[::8],so_longe=1)
olhos(b);log('olhos')
b.esconde_pele(roupa+[mei]);P=pontos(b.pele.data);kd=pl;esc=pl.valor(esc,P);tapa=[b.pele]+roupa
ao=b.sombra_propria(b.pele,tapa);cor_vertice(b.pele,np.stack([esc,sm(1.5,1.52,P[:,2]),sm(.045,0,np.abs(P[:,0]))*sm(1.60,1.64,P[:,2]),ao],1));b.veste(b.pele,b.le_pesos(b.pele),.14,'pele')
for o in roupa:c=le_cor(o);c[:,3]=b.sombra_propria(o,tapa,raios=14);cor_vertice(o,c)
log('sombras');exporta(b,mov)
