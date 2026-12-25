"""Francesinha em plena ação: pão, carnes às camadas, queijo derretido, ovo estrelado e o molho a ferver que salta do prato."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read());exec(open(AQUI+'/coisas.py').read())
from movimentos import sen
b=Coisa('francesinha',{'prato':(None,(0,0,0),(0,0,.1)),'sande':('prato',(0,0,.06),(0,0,.4)),'molho':('prato',(0,0,.05),(0,0,.3))})
par=lambda t:{'sande':(0,0,0,0,0,.006*abs(sen(t/2)))}
mov=Passos(b,dict(parado=(par,1.0),correr=(par,1.0),atacar=(par,1.0),cair=(lambda t:{'prato':(0,0,0,0,0,0,max(.01,1-t))},1.1)))
rn=lambda P,k,s,c=0:ruido_suave(np.asarray(P,float),k,s)[:,c]
def cola(o,V):o.data.vertices.foreach_set('co',np.asarray(V,np.float32).ravel());o.data.update()
def poe_(o,osso,m,l=.5):b.veste_osso(o,osso,l,m);return o
# ---------------- prato fundo de faiança
pf=[(0,.030),(.26,.030),(.33,.034),(.385,.055),(.415,.085),(.43,.098),(.50,.108),(.555,.120),(.565,.118),(.560,.108),(.50,.094),(.43,.080),(.39,.050),(.34,.018),(.26,.010),(.255,0),(.235,0),(.23,.012),(0,.012)]
t=np.linspace(0,1,len(pf));tt=np.linspace(0,1,150);pf=np.stack([np.interp(tt,t,[x[i] for x in pf]) for i in(0,1)],1);pr=torno('prato',pf.tolist(),200);v=pontos(pr.data)
n=1024;Y_,X_=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1,1,n),indexing='ij');rr=np.hypot(X_,Y_);aa=np.arctan2(Y_,X_);im=np.full((n,n,3),(.93,.92,.88));az=(.10,.20,.86)
def m_(q,c):im[q]=c
m_((rr>.955)&(rr<.985),az);m_((rr>.772)&(rr<.782),az);u=(aa/(2*np.pi)*28)%1-.5;w=(rr-.868)/.062
m_((np.abs(np.abs(u)*2+np.abs(w)-.86)<.10),az);m_((np.hypot(u*2.4,w)<.36),az);m_(np.hypot(u*2.4,w)<.15,(.90,.62,.12));m_(np.hypot((np.abs(u)-.5)*2.4,np.abs(w)-.85)<.26,az)
textura(Image.fromarray((im*255).clip(0,255).astype(np.uint8)),'francesinha_prato_eq',1024,None,.012);por_uv(pr,np.stack([.5+v[:,0]/1.135,.5+v[:,1]/1.135],1));tinge(pr);poe_(pr,'prato',obra('francesinha_prato_eq',14))
# ---------------- a sande: um quadrado cortado à frente, para se verem as camadas
A=.215;Z0=.052
def camada(nome,z0,z1,e,cor,raio=.05,ond=.004,sem=1,frente=-A,rug=80,tira=0,esc=30,fr_corte=None,n=180,mat_=None,brilho=0.):
    """fatia de cantos redondos com o lado da frente cortado a direito"""
    a=np.linspace(0,2*np.pi,n,endpoint=False);L=A+e;c,s=np.cos(a),np.sin(a);p=6.0;R=L/((np.abs(c)**p+np.abs(s)**p)**(1/p));X=c*R;Y=s*R;Y=np.maximum(Y,frente+tira);nz=14;V=[]
    H=z1-z0;ba=min(.012,H*.42)
    prof=[(-.30,0)]+[(-ba*(1-math.sin(x)),ba*(1-math.cos(x))) for x in np.linspace(0,math.pi/2,5)]+[(0,H*q) for q in np.linspace(.3,.7,4)]+[(-ba*(1-math.cos(x)),H-ba*(1-math.sin(x))) for x in np.linspace(0,math.pi/2,5)]+[(-.30,H)]
    for d,h in prof:
        k=1+d/L;fx=X*k;fy=Y*k;corte=Y<=frente+tira+1e-6;fy=np.where(corte&(d>-.1),Y,fy);V.append(np.stack([fx,fy,np.full(n,z0+h)],1))
    V.insert(0,np.tile([[0,0,z0]],(n,1)));V.append(np.tile([[0,0,z1]],(n,1)));V=np.array(V);P=V.reshape(-1,3);N3=np.stack([rn(P,esc,sem,k) for k in range(3)],1);P=P+N3*ond;o=grelha(nome,P.reshape(V.shape),True)
    m=o.modifiers.new('s','SUBSURF');m.subdivision_type='SIMPLE';m.levels=1;aplica(o);P=pontos(o.data);P=P+np.stack([rn(P,110,sem+9,k) for k in range(3)],1)*ond*.5;cola(o,P);solda(o,1e-5);arruma_normais(o);P=pontos(o.data)
    q=rn(P,esc*1.6,sem+3)+.6*rn(P,140,sem+4);c_=np.array(cor)*(1+.55*q)[:,None]
    if fr_corte is not None:   # o miolo do corte é mais claro do que a côdea
        g=sm(frente+tira+.006,frente+tira+.001,P[:,1])*sm(0,.006,P[:,2]-z0-.004)*sm(0,.006,z1-.004-P[:,2])*sm(L-.004,L-.012,np.abs(P[:,0]));c_=c_*(1-g[:,None])+np.array(fr_corte)*(1+.45*q)[:,None]*g[:,None]
    tinge(o,c_.clip(0,1),0,brilho);uv_caixa(o,4);return poe_(o,'sande',mat_ or obra('0',rug,0,'couro',2))
z=Z0
def sobe(h):
    global z
    a=z;z+=h;return a,z
P1=sobe(.044);camada('pao1',*P1,0,(.50,.235,.075),ond=.004,sem=1,fr_corte=(.78,.60,.34),rug=88)
Q=sobe(.012);camada('fiambre',*Q,.010,(.72,.27,.23),ond=.006,sem=2,rug=45,tira=-.006,brilho=.3)
Q=sobe(.036);camada('bife',*Q,.004,(.145,.052,.026),ond=.007,sem=3,rug=60,esc=45,fr_corte=(.40,.13,.085),brilho=.35)
# rodelas de linguiça e salsicha, cortadas à frente
Q=sobe(.038);zc=(Q[0]+Q[1])/2
for y0 in(-A-.002,):
    for i,x in enumerate(np.linspace(-A+.026,A-.026,9)):
        ling=i%2==0;r=.0215 if ling else .0205;o=torno('rodela',[(0,.16),(r*.7,.16),(r,.150),(r,.006),(r*.93,.001),(r*.80,0),(r*.4,-.0015),(0,-.0015)],30,'y');v=pontos(o.data);sub=o.modifiers.new('s','SUBSURF');sub.subdivision_type='SIMPLE';sub.levels=2;aplica(o);v=pontos(o.data);v-=[0,v[:,1].min(),0];d=np.hypot(v[:,0],v[:,2])
        fr=(v[:,1]<.0045)&(d<r*.90);w=v+[x*7,0,i];g=rn(w,260,i)+.7*rn(w,480,i+3)
        if ling:c_=np.where(fr[:,None],np.where((g>.17)[:,None],(.80,.50,.33),(.44,.075,.028)),(.30,.042,.016))
        else:c_=np.where(fr[:,None],np.array((.74,.36,.23)),(.50,.175,.080))*(1+.35*g)[:,None]
        v[:,2]*=.98;cola(o,v+[x,y0,zc]);tinge(o,c_.clip(0,1),0,.35);uv_caixa(o,5);poe_(o,'sande',obra('0',44,0,'couro',2))
camada('recheio',Q[0]+.002,Q[1]-.002,-.012,(.36,.08,.035),ond=.004,sem=5,rug=50,tira=.05)
Q=sobe(.010);camada('queijo2',*Q,.004,(.88,.52,.12),ond=.005,sem=6,rug=40,tira=-.005,brilho=.4)
P2=sobe(.042);camada('pao2',*P2,.001,(.50,.235,.075),ond=.004,sem=7,fr_corte=(.78,.60,.34),rug=88);topo=z
# ---------------- queijo derretido: cobre o topo e escorre pelos lados
na,ns=520,84;a=np.linspace(0,2*np.pi,na,endpoint=False);c,s=np.cos(a),np.sin(a);p=6.;Rb=(A+.007)/((np.abs(c)**p+np.abs(s)**p)**(1/p));cs=np.stack([c*1.,s*1.,0*a],1)
g=.5+.9*rn(cs,7,21)+.55*rn(cs,17,22)+.35*rn(cs,34,23);fr=sm(-.62,-.80,s);comp=np.where(fr>0,.026+.085*np.clip(g-.25,0,1)**1.4,0)*fr+(1-fr)*(.075+.10*np.clip(g,0,1));comp=np.clip(comp,.016,.185);comp=(comp+np.roll(comp,1)+np.roll(comp,-1))/3
V=[];gg=[]
for i,q in enumerate(np.linspace(0,1,ns)):
    if q<.55:u=q/.55;rr=Rb*u**.9;hz=np.full(na,topo+.012)-.010*sm(.88,1.,u);
    else:
        u=(q-.55)/.45;L=comp*u;rr=Rb+.012*np.sin(np.minimum(1,u*3)*math.pi/2)+.0065*np.exp(-((u-.93)/.10)**2)*sm(.04,.10,comp);hz=topo+.002-L;rr=rr-.012*sm(.94,1,u)
    y=s*rr;V.append(np.stack([c*rr,y,hz],1));gg.append(np.full(na,q))
P=np.array(V).reshape(-1,3);qq=np.concatenate(gg);r1=rn(P,16,31);r2=rn(P,42,32);P=P+np.stack([0*r1,0*r1,(.010*r1+.004*r2)*(qq<.6)],1);qj=grelha('queijo',P.reshape(ns,na,3),True);solda(qj,1e-5);arruma_normais(qj);alisa(qj,2);P=pontos(qj.data);r1=rn(P,16,31);r2=rn(P,42,32);r3=rn(P,120,33)
top_=sm(topo-.01,topo+.004,P[:,2]);tost=(sm(.02,.36,r1+.5*r2+.25*r3)*top_)[:,None];c_=np.array((.84,.27,.012))*(1+.16*r2)[:,None];c_=c_*(1-.75*tost)+.75*tost*np.array((.34,.085,.012));mol=(sm(.02,.30,rn(P,10,41)+.4*r2)*.92)[:,None];c_=c_*(1-mol)+mol*np.array((.66,.15,.018))
tinge(qj,c_.clip(0,1),0,.65);uv_caixa(qj,3);poe_(qj,'sande',obra('0',38,0,'couro',1))
# ---------------- ovo estrelado
na,ns=260,60;a=np.linspace(0,2*np.pi,na,endpoint=False);cs=np.stack([np.cos(a),np.sin(a),0*a],1);Rb=.128*(1+.17*rn(cs,3,51)+.10*rn(cs,8,52)+.04*rn(cs,22,53));V=[];qq=[]
for q in np.linspace(0,1,ns):R=Rb*q;V.append(np.stack([np.cos(a)*R,np.sin(a)*R,.013*(1-q**5)+0*a],1));qq.append(np.full(na,q))
P=np.array(V).reshape(-1,3);qq=np.concatenate(qq);P[:,2]+=.004*rn(P,38,54)*(qq>.3)+.005*rn(P,90,55)*sm(.8,1,qq)+.006*sm(.86,.97,qq);tq=arvore(qj);C=np.array([.012,.020,0]);P+=C
for i in range(len(P)):h=tq.ray_cast(Vector((P[i,0],P[i,1],topo+.2)),Vector((0,0,-1)))[0];P[i,2]+=(h.z if h else topo)
cl=grelha('clara',P.reshape(ns,na,3),True);solda(cl,1e-5);arruma_normais(cl);alisa(cl,2);P=pontos(cl.data);q=np.hypot(*(P[:,:2]-C[:2]).T)/.128;k=np.clip(sm(.80,1.08,q+.25*rn(P,60,56)),0,1)[:,None];tinge(cl,(np.array((.92,.90,.84))*(1-k)+k*np.array((.52,.22,.06))).clip(0,1),0,.55);uv_caixa(cl,3);poe_(cl,'sande',obra('0',40,0,'couro',1))
ge=torno('gema',[(0,.036)]+[(.049*math.sin(x),.036*math.cos(x)**.8 if x<1.57 else 0) for x in np.linspace(.08,1.5,26)]+[(.050,-.004)],64);zt=P[:,2][q<.3].max();cola(ge,pontos(ge.data)+[C[0]-.012,C[1]-.006,zt-.004]);tinge(ge,(.95,.36,.012),0,1);uv_caixa(ge,2);poe_(ge,'sande',obra('0',24))
# ---------------- batatas fritas, amontoadas atrás e aos lados
r=np.random.default_rng(12);bt=[]
def batata(p,yaw,pit,L,k):
    e=r.uniform(.022,.028);o=caixa('batata',(e,L,e*r.uniform(.85,1.1)),(0,0,0),.0035);m=o.modifiers.new('s','SUBSURF');m.subdivision_type='SIMPLE';m.levels=3;aplica(o);v=pontos(o.data);v[:,2]+=r.uniform(-.018,.018)*(v[:,1]/(L/2))**2;v+=np.stack([rn(v+k,60,k%7+60,j) for j in range(3)],1)*.0035
    y=np.abs(v[:,1])/(L/2);g=rn(v+k,80,k%5+70);can=np.maximum(np.abs(v[:,0]),np.abs(v[:,2]))/(e/2);t=np.clip(sm(.82,1.02,y)*.8+.45*sm(.0,.5,g)+.35*sm(.9,1.1,can),0,1)[:,None];c_=np.array((.98,.62,.13))*(1-t)+t*np.array((.66,.27,.045));cola(o,v);tinge(o,c_.clip(0,1),0,.2);uv_caixa(o,4);move(o,Matrix.Translation(p)@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(pit,4,'X'));bt.append(o)
k=0
for an in np.linspace(-14,194,34):
    for cam in range(2):
        a=math.radians(an+r.uniform(-4,4));R=(.330 if cam==0 else .305)+r.uniform(-.012,.02);p=(math.cos(a)*R*1.03,math.sin(a)*R*1.0,(.115 if cam==0 else .165)+r.uniform(-.01,.02));batata(p,a+(math.pi/2 if r.random()<.35 else 0)+r.uniform(-.6,.6)-math.pi/2,math.radians(r.uniform(18,62)),r.uniform(.13,.19),k);k+=1
bt=junta_pecas('batatas',bt);poe_(bt,'prato',obra('0',72,0,'couro',2))
# ---------------- molho a ferver: poça, onda que salta por cima do prato, pingos
r=np.random.default_rng(5);l=[]
po=torno('p',[(0,.098),(.34,.098),(.405,.100),(.424,.094),(.40,.070),(.35,.045),(0,.045)],96);l.append(po)
def jato(a0,forca,alt,r0,n=20,desvio=0.,fim=1.0):
    """arco de líquido que sai do prato: sobe, dobra e desfaz-se em gotas"""
    a=math.radians(a0);d=np.array([math.cos(a),math.sin(a),0]);la=np.array([-d[1],d[0],0]);P=[];R=[]
    for t in np.linspace(0,fim,n):P.append(d*(.33+forca*t)+la*desvio*t*t+np.array([0,0,.085+alt*4*t*(1-t*.86)*.5]));R.append(r0*(1-.62*t)*(1+.18*math.sin(t*15+a0)))
    R=[q*.72 for q in R];l.append(tubo('j',P,R,12));l.append(bola_(P[-1],R[-1]*1.12));u=norm(P[-1]-P[-2])
    for q in range(r.integers(4,8)):
        c=P[-1]+u*(.03+.035*q)+r.normal(0,.012,3)+np.array([0,0,-.012*q*q*.5]);l.append(bola_(c,r.uniform(.0045,.0105),1.2))
def bola_(c,R,e=1.):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=12,radius=R);o=bpy.context.object;move(o,Matrix.Translation(Vector(c))@Matrix.Diagonal((1,1,e,1)));return o
# lençol da onda à frente: superfície curva com a crista recortada
def onda(a0,a1,forca,alt,sem):
    na,nt=80,26;A_=np.radians(np.linspace(a0,a1,na));lat=np.sin(np.linspace(0,np.pi,na))**.6;cr=np.stack([np.cos(A_*3),np.sin(A_*3),A_*2],1);rec=(.72+.55*rn(cr,3.2,sem)+.4*rn(cr,8,sem+1))*lat;V=[];E=[]
    for t in np.linspace(0,1,nt):
        q=t*rec;R=.345+forca*q;h=.080+alt*(2.3*q-1.35*q*q)*lat;V.append(np.stack([np.cos(A_)*R,np.sin(A_)*R,h],1))
    o=grelha('onda',V);m=o.modifiers.new('e','SOLIDIFY');m.thickness=.015;m.offset=0;aplica(o);l.append(o)
    top=np.array(V[-1]);dr=norm(top-np.array(V[-2]))
    for i in range(3,na-3,5):
        if rec[i]>.35:
            L=r.uniform(.012,.050)*(rec[i]);P=[top[i]-dr[i]*.01+dr[i]*L*x+np.array([0,0,-.02*x*x]) for x in np.linspace(0,1,8)];l.append(tubo('d',P,np.linspace(.0095,.0042,8),10));l.append(bola_(P[-1],r.uniform(.006,.0095)))
            if r.random()<.75:l.append(bola_(np.array(P[-1])+dr[i]*r.uniform(.03,.09)+r.normal(0,.01,3),r.uniform(.005,.012),1.2))
onda(-122,-18,.25,.19,3);onda(-208,-128,.21,.15,9);onda(-24,30,.18,.13,15)
for a0,f,h,r0 in((-152,.27,.24,.024),(-28,.30,.27,.026),(-72,.34,.22,.028),(8,.22,.20,.020),(-108,.27,.17,.022)):jato(a0,f,h,r0,desvio=r.uniform(-.06,.06))
# bolhas da fervura
for i in range(70):
    a=r.uniform(0,2*np.pi);R=r.uniform(.30,.405);c=(math.cos(a)*R,math.sin(a)*R,.097);l.append(bola_(c,r.uniform(.006,.019),.75))
ml=junta_pecas('molho',l);m=ml.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.0036;aplica(ml);alisa(ml,7,.55);P=pontos(ml.data)
for p in ml.data.polygons:p.use_smooth=True
# o molho não entra na sande nem fura o prato por baixo
g=rn(P,24,81)+.5*rn(P,60,82);c_=np.array((.50,.066,.005))*(1+.30*g)[:,None];go=sm(.10,.40,rn(P,48,85))[:,None];c_=c_*(1-.5*go)+.5*go*np.array((.74,.17,.012));tinge(ml,c_.clip(0,1),0,.9);uv_caixa(ml,2);poe_(ml,'molho',obra('0',30),.4)
# salsa picada
sa=[];
for i in range(70):
    x,y=r.uniform(-.19,.19,2);h=tq.ray_cast(Vector((x,y,topo+.2)),Vector((0,0,-1)))[0];z_=(h.z if h else topo)+.003
    if np.hypot(x-C[0],y-C[1])<.115:continue
    s_=r.uniform(.0025,.006);o=objeto('s',[(0,-s_,0),(s_,0,s_*.5),(0,s_*1.3,0),(-s_,0,s_*.4)],[(0,1,2,3)]);move(o,Matrix.Translation((x,y,z_))@Matrix.Rotation(r.random()*6,4,'Z')@Matrix.Rotation(r.normal()*.4,4,'X'));sa.append(o)
sa=junta_pecas('salsa',sa);tinge(sa,(.10,.24,.035));uv_caixa(sa,4);poe_(sa,'sande',obra('0',70))
sd=[o for o in b.pecas if o.name.split('.')[0] in('pao1','pao2','fiambre','bife','queijo2','rodela','queijo','clara','recheio')]
for o,l_ in((pr,[pr,ml]),(bt,[bt,qj]),(qj,[qj,cl]),(cl,[cl,ge])):acrescenta_ao(o,b.sombra_propria(o,l_,.08,10))
for o in sd:
    if o.name.split('.')[0] in('pao1','pao2','fiambre','bife','queijo2','rodela'):acrescenta_ao(o,b.sombra_propria(o,sd,.035,8))
# as superfícies lisas ficam com um quarto dos triângulos, senão o modelo do menu pesava 53 MB
for o in b.pecas:
    if len(o.data.polygons)>12000:m=o.modifiers.new('d','DECIMATE');m.ratio=.25;aplica(o)
exporta(b,mov)
