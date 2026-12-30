"""Careto de Podence: fato de franjas de lã às cores, máscara de lata vermelha com nariz, chocalhos à cinta e cajado."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read())
from movimentos import *
b=Boneco('caretos',dict(gender=1,age=.45,muscle=.6,weight=.45,race=dict(african=.1,asian=0,caucasian=.9)),{},['short02','eyebrow001','toigo_ankle_boots_male'],.2)
pele_tex('caretos',.15)
PAR=dict(tl=-26,cl=42,tr=6,cr=34,al=44,ar=48,bl=-20,br=-10,el=-60,er=-66,s1=14,tyl=10,tyr=12,hx=-10,ml=.7,mr=1.25)
def parado(t):
    g=dict(PAR);s=sen(t);k=abs(sen(t/2));g.update(s1=14+3*s,al=44+8*s,ar=48-6*s,sz=9*sen(t/2),pz=-8*sen(t/2),hz=12*sen(t/2,.1),cl=42+8*k,tl=-26-4*k,cr=34+8*k,tr=6-4*k,salto=1.5*k);return g
def correr(t):
    f=t/.56;C=lambda d:cos_(f+d)
    return dict(PAR,px=9,s1=10,s2=6,pz=9*C(0),sz=-10*C(0),hz=6*C(0),hx=-14,tl=-24-38*C(0),tr=-24-38*C(.5),cl=30+66*max(0,C(.31))**1.2,cr=30+66*max(0,C(.81))**1.2,fl=12*C(.4),fr=12*C(.9),al=46,ar=50,bl=-10+34*C(0),br=-14+30*C(.5),el=-70,er=-76,salto=8*abs(sen(f,.05)),tyl=5,tyr=5)
Z0={**PAR,'px':0,'pz':0,'sz':0,'salto':0,'hz':0}
atacar=chaves([(0,Z0),(.22,dict(px=-8,pz=-24,sz=-14,hz=14,s1=2,ar=60,br=-140,er=-80,tl=-30,cl=44,salto=6)),(.40,dict(px=12,pz=22,sz=14,hz=-12,s1=22,ar=30,br=-58,er=-10,tl=-36,cl=46,tr=20,cr=26,salto=0)),(.55,dict(px=16,pz=30,sz=18,hz=-18,s1=26,ar=10,br=-18,er=-14)),(.78,dict(pz=10,sz=4,ar=40,br=-4,er=-50)),(1.0,Z0)])
mov=Movimentos(b,fecha,dict(parado=(parado,2.0),correr=(correr,.56),atacar=(atacar,1.0),cair=(queda(PAR),1.1)))
textura('toigo_ankle_boots_male.jpg','caretos_botas',1024,lambda x:x*.7);bo=item(b,'toigo_ankle_boots_male',obra('caretos_botas',60),1,.3)
# ---------------- fato: pele afastada, por baixo da lã
zc=b.osso('head').head_local.z;zo=b.osso('eye_l').head_local;zn=b.osso('neck_01').head_local.z
fa=copia(b.base,'fato');fa.modifiers.clear();P=pontos(fa.data);W=b.W0.copy();mao=sum(W[:,b.nomes.index(n)] for n in b.nomes if n.startswith(('hand','thumb','index','middle','ring_','pinky')))
zcab=(P[:,2]>zc-.06);cara=(P[:,2]>zc-.035)&(P[:,1]<zo.y+.045)&(P[:,2]<zo.z+.07);apaga_faces(fa,(mao>.4)|(P[:,2]<.09)|cara);subdiv(fa,1);alisa(fa,8);P=pontos(fa.data);N=normais(fa.data);W=difunde(b.pesos_do_corpo(P),arestas(fa.data),6);P2=P+N*.016;fa.data.vertices.foreach_set('co',P2.astype(np.float32).ravel());tinge(fa,(.13,.035,.025));uv_caixa(fa,1);b.veste(fa,W,.16,obra('0',95,0,'malha',12))
# ---------------- franjas: fiadas de lã, cada uma com a sua cor
# amarelo, vermelho e verde de Podence entre fiadas largas da cor da equipa
faixa=[((1.,1.,1.),1),((1.,1.,1.),1),((1.,.74,.06),0),((.95,.05,.03),0),((1.,1.,1.),1),((1.,1.,1.),1),((1.,.74,.06),0),((.10,.62,.16),0)]
class Sup(Pelo):   # raízes sobre o fato em vez da pele
    def __init__(s,o,W):
        me=o.data;me.calc_loop_triangles();s.V=pontos(me);s.N=normais(me);s.T=np.array([t.vertices[:] for t in me.loop_triangles]);s.L=s.T;s.W=W;s.bv=arvore(o);s.b=b
sp=Sup(fa,W);braco=sum(W[:,b.nomes.index(n+l)] for n in('upperarm_','lowerarm_') for l in 'lr')
def fiada(n,larg,comp,so,K=5):
    v=sp.V;h=v[:,2].copy();a0=np.array(b.osso('upperarm_l').head_local);ax=np.array(b.osso('hand_l').head_local)-a0;La=np.linalg.norm(ax);ax/=La;q=v.copy();q[:,0]=np.abs(q[:,0]);al=(q-a0)@ax;h=np.where(braco>.5,1.36-al,h);PASSO=.052
    f=h/PASSO;dentro=np.abs((f%1)-.5)<.5   # todas as alturas, com mais raízes no topo de cada fiada
    p_=lambda t,tl:np.exp(-(((f[t].mean(1)%1)-.75)/.20)**2)*(v[t][:,:,2].mean(1)*0+1)*~((v[t][:,:,1].mean(1)<zo.y+.095)&(v[t][:,:,2].mean(1)>zo.z-.02)&(v[t][:,:,2].mean(1)<zo.z+.064))+.30*~((v[t][:,:,1].mean(1)<zo.y+.095)&(v[t][:,:,2].mean(1)>zo.z-.02)&(v[t][:,:,2].mean(1)<zo.z+.064))
    t,_=sp.T,0;ar=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1)*p_(t,t);i=rng.choice(len(t),n,p=ar/ar.sum());u=rng.random((n,2));m=u.sum(1)>1;u[m]=1-u[m];w=np.stack([1-u.sum(1),u[:,0],u[:,1]],1);p=(v[t[i]]*w[...,None]).sum(1);nn=norm((sp.N[t[i]]*w[...,None]).sum(1));WW=(W[t[i]]*w[...,None]).sum(1);hh=(h[t[i]]*w).sum(1);br=(braco[t[i]]*w).sum(1)>.5
    baixo=np.where(br[:,None],ax*np.stack([np.sign(p[:,0]),np.ones(n),np.ones(n)],1),np.array([0,0,-1.]));r=ruido_suave(p,70,4);frente=(p[:,2]>zo.z+.06)&(p[:,1]<zo.y+.125);baixo[frente]=(0,1.,.05);baixo=baixo-nn*(baixo*nn).sum(1,keepdims=True)*.85;baixo=norm(baixo+np.where(np.linalg.norm(baixo,axis=1,keepdims=True)<.35,np.stack([np.sign(p[:,0]),0*hh,0*hh],1)*.4,0))
    d0=norm(nn*.9+baixo*.7+r*.3);d1=norm(baixo+nn*.12+r*.35);c=comp*rng.uniform(.8,1.15,n);P=[p-nn*.001]
    for k in range(1,K):t_=k/(K-1);P.append(P[-1]+norm(d0*(1-t_)**1.2+d1*(1-(1-t_)**1.2))*(c/(K-1))[:,None])
    P=np.stack(P,1);ond=np.sin(np.linspace(0,8,K)[None]+rng.random((n,1))*6.28)*.0022;P+=(ond[...,None])*norm(np.cross(nn,baixo)+1e-6)[:,None]*np.linspace(0,1,K)[None,:,None]
    ix=np.floor(hh/PASSO).astype(int)%len(faixa);cor=np.array([x[0] for x in faixa])[ix]*rng.lognormal(0,.10,n)[:,None];eq=np.array([x[1] for x in faixa])[ix]
    for e in(0,1):
        s_=eq==e;poe_fios(b,P[s_],larg*rng.uniform(.8,1.2,s_.sum()),cor[s_],W=WW[s_],brilho=2.45 if e else .45,**{so:1})
# o pano por baixo leva a cor da fiada, para não se verem falhas entre as franjas
v=sp.V;a0=np.array(b.osso('upperarm_l').head_local);ax=np.array(b.osso('hand_l').head_local)-a0;ax/=np.linalg.norm(ax);q=v.copy();q[:,0]=np.abs(q[:,0]);ix=np.floor(np.where(braco>.5,1.36-(q-a0)@ax,v[:,2])/.052).astype(int)%len(faixa)
tinge(fa,np.array([x[0] for x in faixa])[ix]*.30,np.array([float(x[1]) for x in faixa])[ix])
fiada(52000,.0010,.062,'so_perto');fiada(4500,.0082,.066,'so_longe',3)
# ---------------- máscara de lata: concha vermelha, olhos e boca abertos, nariz em bico
nu,nv=45,57;V=[];F=[];cy=zo.y+.075;tb=b.t_base
for i in range(nv):
    v=i/(nv-1)*2-1
    for k in range(nu):
        u=k/(nu-1)*2-1;a=u*1.25*(1-.16*v*v);r=.088*(1-.10*v*v-.10*max(0,-v)**2);x=math.sin(a)*r;z=zo.z-.020+v*.112;y=cy-math.cos(a)*(.125+.0)*(1-.10*abs(v)**2.4);y-=.078*math.exp(-(u/.12)**2)*(max(0,min(1,(.38-v)/.62))**1.3 if v>-.24 else math.exp(-((v+.24)/.05)**2));y-=.012*math.exp(-((v-.42)/.10)**2)*math.exp(-(u/.55)**4);V.append((x,y,z))
for i in range(nv-1):
    for k in range(nu-1):a=i*nu+k;F.append((a,a+1,a+nu+1,a+nu))
V=np.array(V);q=V.copy();ma=objeto('mascara',V,F);x,z=V[:,0],V[:,2]
ol=1-((np.abs(x)-.034)/.017)**2-((z-zo.z-.004)/.0085)**2;bo_=1-(x/.034)**2-((z-zo.z+.078)/.0075)**2;corta_campo(ma,np.maximum(ol,bo_)*.01);P=pontos(ma.data);x,z=P[:,0],P[:,2]
d1=((np.abs(x)-.034)/.017)**2+((z-zo.z-.004)/.0085)**2;d2=(x/.034)**2+((z-zo.z+.078)/.0075)**2;preto=(d1<2.3)|(d2<1.9);cruz=(np.abs(np.abs(x)-.056)<.004)&(np.abs(z-zo.z+.045)<.018)|(np.abs(z-zo.z+.045)<.004)&(np.abs(np.abs(x)-.056)<.016);cor=np.where(preto[:,None],(.012,.01,.01),(.56,.018,.012));cor=np.where(cruz[:,None],(.75,.52,.10),cor);am=ruido_suave(P,90,3);cor=cor*(1+.55*am[:,:1]);cor=np.where((am[:,1:2]>.62),(.30,.28,.27),cor)
tinge(ma,cor.clip(0,1));uv_caixa(ma,5);engrossa(ma,.0025,-1);b.veste_osso(ma,'head',.35,obra('0',34,35,'lisa',1));olhos(b)
# ---------------- chocalhos à cinta e correia a tiracolo
tf=arvore(fa);zb=b.osso('spine_01').head_local.z-.03;pt=[]
for k in range(61):
    a=2*math.pi*k/60;h=tf.ray_cast(Vector((math.cos(a)*.6,math.sin(a)*.6,zb)),Vector((-math.cos(a),-math.sin(a),0)));pt.append(np.array(h[0])+np.array((math.cos(a),math.sin(a),0))*.022)
ci=tubo('cinta',pt,.008,8,1);v=pontos(ci.data);tinge(ci,(.10,.05,.025));uv_caixa(ci,8);b.veste_osso(ci,'pelvis',.4,obra('0',65,0,'couro',1));ch=[]
for a in np.radians([-115,-65,-20,20,60,120,160,200]):
    h=tf.ray_cast(Vector((math.cos(a)*.6,math.sin(a)*.6,zb)),Vector((-math.cos(a),-math.sin(a),0)));c=np.array(h[0])+np.array((math.cos(a),math.sin(a),0))*.055;o=torno('chocalho',[(0,0),(.012,-.002),(.024,-.010),(.029,-.030),(.031,-.065),(.036,-.085),(.033,-.086),(.026,-.05),(0,-.03)],18);move(o,Matrix.Translation((c[0],c[1],zb-.006))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(.18,4,'Y')@Matrix.Diagonal((.8,1.1,1.15,1)));ch.append(o)
ch=junta_pecas('chocalhos',ch);v=pontos(ch.data);tinge(ch,np.array((.50,.31,.12))*(1+.5*ruido_suave(v,60,2)[:,:1]));uv_caixa(ch,6);b.veste_osso(ch,'pelvis',.5,obra('0',38,90,'lisa',1))
# ---------------- cajado
cj=tubo('cajado',[(.006*math.sin(k*.7),.006*math.cos(k*.9),-.42+1.15*k/33) for k in range(34)],[.0145+.0022*math.sin(k*1.9)+.006*max(0,(k-28)/5) for k in range(34)],12);v=pontos(cj.data);por_uv(cj,np.stack([v[:,0]*3+v[:,1],v[:,2]],1));tinge(cj,np.array((.30,.17,.08))*(1+.45*ruido_suave(v*[1,1,.3],70,3)[:,:1]));na_mao(b,'r',cj,obra('0',70,0,'madeira',1),.6)
for k in('short02','eyebrow001'):bpy.data.objects.remove(b.itens.pop(k))
acaba_pele(b,np.zeros(len(b.pele.data.vertices)),[fa,bo],[fa]);exporta(b,mov)
