"""O Mister: fato escuro, cachecol branco e bordô, prancheta na mão e apito ao pescoço."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read())
from movimentos import *
import maos
b=Boneco('mister',dict(gender=1,age=.72,muscle=.55,weight=.62,race=dict(african=.02,asian=0,caucasian=.98)),dict(noseWidth=.2,noseHump=.3,chinWidth=.3,headWidth=.25,cheekbones=.1,noseSize=.25,lips=-.2,earSize=.3),['eyebrow009','short02','male_elegantsuit01','shoes03'],.12,olhos='blue')
pele_tex('mister',.10,'middleage',tinta=(1.02,.94,.90))
PAR=dict(tl=-6,cl=8,tr=5,cr=8,al=30,ar=40,bl=-22,br=-4,el=-86,er=-30,s1=3,tyl=5,tyr=6,pz=6,hz=-4,hx=-2,ml=.4,mr=.4)
def parado(t):
    g=dict(PAR);s=sen(t/2);k=max(0,sen(t/2,.1));g.update(s1=3+1.3*s,al=30-1.5*s,er=-30-26*k,br=-4-10*k,ar=40-6*k,hz=-4+12*sen(t/2,.25),sz=2*sen(t/2,.2));return g
def correr(t):
    f=t/.74;C=lambda d:cos_(f+d)
    return dict(PAR,px=4,s1=5,s2=4,pz=6*C(0),sz=-6*C(0),hz=3*C(0),hx=-7,tl=-11-29*C(0),tr=-11-29*C(.5),cl=18+54*max(0,C(.31))**1.2,cr=18+54*max(0,C(.81))**1.2,fl=10*C(.4),fr=10*C(.9),bl=-20+10*C(0),el=-86,ar=26,br=4+32*C(.5),er=-74+10*C(.5),mr=.8,salto=3.6*abs(sen(f,.05)),tyl=2,tyr=2)
Z0={**PAR,'px':0,'salto':0}
atacar=chaves([(0,Z0),(.22,dict(px=-4,pz=-14,sz=-10,hz=12,s1=-2,ar=70,br=-60,er=-110,mr=.9,tl=-12,cl=16)),(.40,dict(px=6,pz=16,sz=12,hz=-12,s1=10,ar=22,br=-92,er=-8,mr=.1,tl=-26,cl=28,tr=16,cr=12)),(.58,dict(px=7,pz=18,sz=13,hz=-12,s1=11,ar=20,br=-88,er=-4,mr=.1,hx=-6)),(.80,dict(ar=34,br=-34,er=-40,pz=8)),(1.0,Z0)])
ombro=b.osso('upperarm_l').head_local.copy()
def mostra(g):
    """a mão esquerda segura a prancheta pela beira de baixo, com a folha virada para a frente"""
    R=b.arm.pose.bones['spine_03'].matrix@b.osso('spine_03').matrix_local.inverted();R3=R.to_3x3()
    maos.braco(b.p,'l',R@(ombro+Vector((.13,-.27,-.10))),R3@Vector((.10,.10,.98)),R3@Vector((-.12,-.95,.10)),R@(ombro+Vector((.35,.1,-.9))));maos.dedos(b.p,'l','placa',lambda:maos.segura_placa(b.p,'l'))
mov=Movimentos(b,maos.fecho(),dict(parado=(parado,2.0),correr=(correr,.74),atacar=(atacar,1.0),cair=(queda(PAR),1.1)),mostra)
def fato(x):
    g=x.mean(2,keepdims=True);escuro=sm(.42,.30,g);sat=x.max(2,keepdims=True)-x.min(2,keepdims=True)
    n=x.shape[0];risca=(np.arange(n)[None,:,None]%26<1.6)*.05;t=x*1.0+np.array([.012,.018,.04])+risca*(g>.08)*(g<.22);return np.where(escuro>.5,t*np.array([.92,1.0,1.28]),x)
textura('male_elegantsuit01.jpg','mister_fato',2048,fato,.05);textura('shoes03.jpg','mister_sapatos',1024,lambda x:x*1.6+.02)
fa=item(b,'male_elegantsuit01',obra('mister_fato',78,0,'linho',22),1,.5);P=pontos(fa.data);N=normais(fa.data);bm=bmesh.new()
# rugas nos cotovelos, joelhos e bainhas
r=ruido_suave(P,30,4);x,y,z=P.T;j=lambda n,l,ra:np.exp(-((P-np.array(b.osso(n+'_'+l).head_local))**2).sum(1)/ra**2);dob=sum(j(n,l,.10) for n in('lowerarm','calf') for l in 'lr')+.8*np.exp(-((z-.10)/.09)**2)+.5*sum(j('upperarm',l,.09) for l in 'lr')
P=P+N*(.0045*dob*np.sin(z*150+r[:,0]*6+x*40)+.0015*r[:,1]+.002)[:,None];fa.data.vertices.foreach_set('co',P.astype(np.float32).ravel());sa=item(b,'shoes03',obra('mister_sapatos',26),1,.3)
# ---------------- sobretudo de fazenda cor de camelo, aberto à frente: dá-lhe vulto e lê-se bem de cima
CAMELO=np.array((.40,.225,.095));zp=b.osso('neck_01').head_local.z;zi=b.osso('spine_01').head_local.z-.03;zj=b.osso('calf_l').head_local.z;tf=arvore(fa)
def por_fora(P,d,tr,alc=.12):
    P=np.array(P,float)
    for i,p in enumerate(P):
        c,nn,_,_=tr.find_nearest(Vector(p));q=(Vector(p)-c).dot(nn)
        if q<d and (Vector(p)-c).length<alc:P[i]=p+np.array(nn)*(d-q)
    return P
so=copia(b.base,'sobretudo');so.modifiers.clear();W=b.W0;P=pontos(so.data);mao=sum(W[:,b.nomes.index(n)] for n in b.nomes if n.startswith(('hand','thumb','index','middle','ring_','pinky')));ax=np.abs(P[:,0])
tira_=.052;f=np.maximum(np.maximum(np.where(ax<.17,P[:,2]-(zp+.012),-.05),np.where(ax<.33,zi-P[:,2],-1)),np.maximum((mao-.25)*.1,np.where(P[:,1]<b.osso('spine_03').head_local.y,tira_-ax,-.05)))
so['x']=0;corta_campo(so,f);solda(so);maior_ilha(so);subdiv(so,1);alisa(so,6);P=por_fora(pontos(so.data)+normais(so.data)*.012,.013,tf);ar_=arestas(so.data);P=por_fora(difunde(P,ar_,4),.011,tf);so.data.vertices.foreach_set('co',P.astype(np.float32).ravel());arruma_normais(so)
W=difunde(b.pesos_do_corpo(P),ar_,5);tinge(so,CAMELO);uv_caixa(so,1);engrossa(so,.005);W=np.concatenate([W,W]) if len(so.data.vertices)==2*len(W) else b.pesos_do_corpo(pontos(so.data));b.veste(so,W,.45,obra('0',86,0,'linho',14))
# abas, da cinta ao joelho, com racha atrás
na,nz=65,20;V=[];F=[];U=[]
for i in range(nz):
    t=i/(nz-1);z=zi+.045-t*(zi+.045-zj-.02)
    for j in range(na):
        u=j/(na-1)*2-1;a=u*math.radians(158);h=tf.ray_cast(Vector((math.sin(a)*.6,.6*math.cos(a)+.01,max(z,zi-.16))),Vector((-math.sin(a),-math.cos(a),0)));r=.6-h[3] if h[0] is not None else .17
        r=max(r,.135)+.014+.050*t+.010*t*math.sin(a*7);V.append((math.sin(a)*r,.01+math.cos(a)*r,z))
for i in range(nz-1):
    for j in range(na-1):
        if j==na//2 and i>10:continue
        k=i*na+j;F.append((k,k+1,k+na+1,k+na))
ab=objeto('abas',V,F);P=np.array(V);ae=arestas(ab.data);P=por_fora(difunde(P,ae,3),.014,tf);ab.data.vertices.foreach_set('co',P.astype(np.float32).ravel());arruma_normais(ab)
t=np.clip((zi+.045-P[:,2])/(zi+.045-zj),0,1);W=np.zeros((len(P),len(b.nomes)));lado=np.clip(P[:,0]/.09,-1,1);co_=.85*sm(.05,.7,t);W[:,b.nomes.index('thigh_l')]=co_*(.5+.5*lado);W[:,b.nomes.index('thigh_r')]=co_*(.5-.5*lado);W[:,b.nomes.index('pelvis')]=1-co_
tinge(ab,CAMELO);uv_caixa(ab,1);b.veste(ab,W,.6,obra('0',86,0,'linho',14));engrossa(ab,.005)
cs=[]
for k in range(61):
    a=math.radians(-158+316*k/60);z=zi+.040;h=tf.ray_cast(Vector((math.sin(a)*.6,.6*math.cos(a)+.01,z)),Vector((-math.sin(a),-math.cos(a),0)));r=max(.6-h[3] if h[0] is not None else .17,.135)+.026;cs.append((math.sin(a)*r,.01+math.cos(a)*r,z))
for _ in range(3):cs[1:-1]=[tuple((np.array(cs[k-1])+2*np.array(cs[k])+np.array(cs[k+1]))/4) for k in range(1,60)]
V=[(x,y,z+dz) for dz in(.022,-.022) for x,y,z in cs];cn=objeto('cinto',V,[(k,k+1,k+62,k+61) for k in range(60)]);arruma_normais(cn);tinge(cn,CAMELO*.62);uv_caixa(cn,1);b.veste_osso(cn,'pelvis',1,obra('0',86,0,'linho',14));engrossa(cn,.006);so_t=arvore(so)
# ---------------- cachecol com franjas, às riscas
pes=b.osso('neck_01').head_local;tf=arvore(fa);tb=b.t_base;L=[];n=150;t=np.linspace(0,1,n);C=np.zeros((n,3))
def fora(p,d):
    for tr in(tf,tb,so_t):
        c,nn,_,_=tr.find_nearest(Vector(p));q=(Vector(p)-c).dot(nn)
        if q<d and (Vector(p)-c).length<.10:p=np.array(p)+np.array(nn)*(d-q)
    return np.array(p)
tz=pes.z+.035
for i,u in enumerate(t):   # ponta esquerda, volta ao pescoço, ponta direita
    if u<.32:k=u/.32;C[i]=(.062+.012*math.sin(k*3),-.15,tz-.42+.40*k)
    elif u<.68:a=(u-.32)/.36*math.pi;C[i]=(math.cos(a)*.074,-.055+.0+math.sin(a)*.105-.05*(1-math.sin(a)),tz-.01+.045*math.sin(a))
    else:k=(u-.68)/.32;C[i]=(-.062-.010*math.sin(k*3),-.15,tz-.02-.33*k)
for _ in range(10):
    C[1:-1]=C[1:-1]*.4+.3*(C[2:]+C[:-2]);C=np.array([fora(p,.026) for p in C])
for _ in range(3):C[1:-1]=C[1:-1]*.4+.3*(C[2:]+C[:-2])
T=norm(np.gradient(C,axis=0));Nf=np.array([np.array(tb.find_nearest(Vector(p))[1]) for p in C]);Nf=difunde(Nf,np.stack([np.arange(n-1),np.arange(1,n)],1),12);Nf=norm(Nf-T*(Nf*T).sum(1,keepdims=True));B_=np.cross(T,Nf);V=[];F=[];m=17;W_=.046
for i in range(n):
    for k in range(m):
        q=(k/(m-1)*2-1);V.append(C[i]+B_[i]*W_*q*(1+.05*math.sin(i*.5))+Nf[i]*(.006*math.cos(q*7+i*.05)+.002*math.sin(i*.9+q*4)))
for i in range(n-1):
    for k in range(m-1):a=i*m+k;F.append((a,a+1,a+m+1,a+m))
ca=objeto('cachecol',V,F);P=pontos(ca.data);P=np.array([fora(p,.013) for p in P]);ca.data.vertices.foreach_set('co',P.astype(np.float32).ravel());lg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
im=np.zeros((512,512,3));v=np.arange(512)/512;im[:]=(.90,.87,.80);im[(v%.25)<.115]=(.30,.022,.045);im*=(.86+.14*np.sin(np.arange(512)*2*np.pi/8))[None,:,None];textura(Image.fromarray((im*255).clip(0,255).astype(np.uint8)),'mister_cachecol',512,None,.08)
por_uv(ca,np.stack([np.tile(np.linspace(0,1,m),n),np.repeat(lg*3.2,m)],1));tinge(ca);Wc=difunde(b.pesos_do_corpo(P,[(('head',),'neck_01'),(('upperarm_l','upperarm_r','clavicle_l','clavicle_r'),'spine_03')]),arestas(ca.data),10);b.veste(ca,Wc,.35,obra('mister_cachecol',95,0,'malha',10));engrossa(ca,.007);por=b.le_pesos(ca)
for i0 in(0,n-1):   # franjas
    q=np.repeat(pontos(ca.data)[:n*m][i0*m:(i0+1)*m],14,0)+rng.normal(0,.0016,(m*14,3));d=norm(np.array([0,-.05,-1.])+rng.normal(0,.10,(len(q),3)));S=q[:,None]+d[:,None]*(np.linspace(0,1,4)[None,:,None]*rng.uniform(.045,.055,len(q))[:,None,None]);W=np.repeat(Wc[i0*m:(i0+1)*m],14,0);poe_fios(b,S,.0012,np.full((len(S),3),.62),W=W,brilho=.1,so_perto=1);poe_fios(b,S[::5][:,[0,3]],.0045,np.full((len(S[::5]),3),.62),W=W[::5],brilho=.1,so_longe=1)
# ---------------- prancheta com o desenho da tática, na mão esquerda
im=Image.new('RGB',(512,720),(238,236,228));d=ImageDraw.Draw(im) if 'ImageDraw' in globals() else __import__('PIL.ImageDraw',fromlist=['x']).Draw(im);vd=(36,120,66);d.rectangle((40,60,472,660),fill=(62,142,84),outline=(245,245,245),width=6);d.line((40,360,472,360),fill=(245,245,245),width=5);d.ellipse((186,290,326,430),outline=(245,245,245),width=5);[d.rectangle(q,outline=(245,245,245),width=5) for q in((146,60,366,160),(146,560,366,660))]
for x,y in((256,610),(120,520),(210,535),(302,535),(392,520),(160,430),(256,455),(352,430),(130,320),(256,270),(382,320)):d.ellipse((x-17,y-17,x+17,y+17),fill=(150,28,40),outline=(255,255,255),width=3)
for a,b_ in(((130,300),(150,180)),((382,300),(330,170)),((256,250),(256,130))):d.line((*a,*b_),fill=(250,214,60),width=7);d.polygon((b_[0]-13,b_[1]+16,b_[0]+13,b_[1]+16,b_[0],b_[1]-8),fill=(250,214,60))
textura(im.resize((512,512)),'mister_tatica',512,None,.01)
pr=caixa('prancheta',(.215,.007,.30),(0,0,0),.003);tinge(pr,(.17,.085,.04));uv_caixa(pr,3);fo=objeto('folha',[(-.098,-.0048,-.135),(.098,-.0048,-.135),(.098,-.0048,.125),(-.098,-.0048,.125)],[(0,1,2,3)]);por_uv(fo,[(0,0),(1,0),(1,1),(0,1)]);tinge(fo);mo=caixa('mola',(.085,.014,.022),(0,-.008,.132),.004);tinge(mo,(.6,.6,.62))
h,F0,K0,N0=palma(b,'l');Zp=F0;Yp=-N0;Xp=Yp.cross(Zp).normalized();M2=Matrix.Translation(h+F0*(.052+.15)+N0*(maos.PLACA+.0035))@Matrix((Xp,Yp,Zp)).transposed().to_4x4()   # a folha fica do lado da palma, os dedos por trás
for o,m_ in((pr,obra('0',60,0,'madeira',1)),(fo,obra('mister_tatica',70)),(mo,obra('0',28,95))):move(o,M2);b.veste_osso(o,'hand_l',1,m_)
# ---------------- cabelo grisalho, penteado para trás
esc=cabelo_zona(b,'short02',1.5);zo=b.osso('eye_l').head_local;P=pontos(b.pele.data);topo_=P[:,2].max();esc=esc*(1-sm(.075,.045,P[:,1]-zo.y)*sm(.062,.050,np.abs(P[:,0]))*sm(.068,.052,P[:,2]-zo.z));pl=Pelo(b,1.45);pe=lambda t,tl:esc[t].mean(1).clip(0,1)**1.5+1e-12;gp,gn=pl.raizes(3000,pe);tp=sm(.2,.7,gn[:,2])[:,None];r=ruido_suave(gp,60,3);r2=ruido_suave(gp,170,5);lado=np.sign(gp[:,:1]+.03)
c=(.012+.026*tp[:,0])*(.5+.5*pl.valor(esc,gp).clip(0,1));G=pl.cresce(gp,gn,c,norm(gn*(.10+.10*tp)+np.array([0,1.,0])*tp+(1-tp)*np.array([0,.7,-.8])+r*.16),norm(tp*np.array([0,1.,-.30])+(1-tp)*np.array([0,.7,-.9])+r*.3+r2*.15),6,1.6,(.0010,.004))
# prateado nas têmporas e mais escuro no alto, sem saltos de um fio para o outro
cz=lambda q:(lambda k:np.array((.33,.285,.235))*(1-k)+np.array((.82,.765,.68))*k)((.25+.75*sm(.0,.05,np.abs(q[:,:1,0])-.030)+rng.normal(0,.10,(len(q),1))).clip(0,1))*rng.lognormal(0,.10,(len(q),1))
S=pl.enche(gp,G,14000,pe);poe_fios(b,S,rng.uniform(.00024,.00038,len(S)),cz(S),so_perto=1);S=pl.enche(gp,G[:,[0,2,5]],2400,pe);poe_fios(b,S,rng.uniform(.0018,.0028,len(S)),cz(S),so_longe=1)
B,c=sobrancelhas(b,pl,'eyebrow009',(.06,.05,.045),1500,(.003,.006));poe_fios(b,B,rng.uniform(.00012,.00018,len(B)),c,so_perto=1);poe_fios(b,B[::8][:,[0,2,4]],.0008,c[::8],so_longe=1);olhos(b)
acaba_pele(b,esc,[fa,sa],[fa,ca],tira=lambda P:P[:,2]<.14);acrescenta_ao(ca,b.sombra_propria(ca,[b.pele,ca,fa],raios=12));exporta(b,mov)
