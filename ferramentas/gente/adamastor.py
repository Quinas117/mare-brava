"""Adamastor: gigante de rocha saído do mar, com barba de algas, cracas, uma âncora presa por correntes e uma vela rasgada à cinta."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read())
from movimentos import *
b=Boneco('adamastor',dict(gender=1,age=.7,muscle=1,weight=.85,race=dict(african=.2,asian=0,caucasian=.8)),dict(noseWidth=.8,noseSize=.7,noseHump=.6,chinWidth=.9,chinProminent=.6,headWidth=.6,cheekbones=.9),['short02','eyebrow001'],.2)
for k in('short02','eyebrow001'):bpy.data.objects.remove(b.itens.pop(k))
# ---------------- proporções de gigante: mãos e antebraços enormes, ombros largos, cabeça metida nos ombros
O={n:np.array(b.osso(n).head_local) for n in b.nomes}
def cresce_mao(P,W):
    P=P.copy()
    for l in 'lr':
        w=sum(W[:,b.nomes.index(n)] for n in b.nomes if n.endswith('_'+l) and n.startswith(('hand','thumb','index','middle','ring_','pinky')));P+=(P-O['hand_'+l])*(w*.75)[:,None]
    return P
bpy.context.view_layer.objects.active=b.arm;bpy.ops.object.mode_set(mode='EDIT')
for e in b.arm.data.edit_bones:
    if e.name.startswith(('thumb','index','middle','ring_','pinky')):
        h=Vector(O['hand_'+e.name[-1]]);e.use_connect=False;a,c=e.head.copy(),e.tail.copy();e.head=h+(a-h)*1.75;e.tail=h+(c-h)*1.75
bpy.ops.object.mode_set(mode='OBJECT')
ro=b.pele;b.pecas=[];aplica(ro);maior_ilha(ro);subdiv(ro,1);P=pontos(ro.data);W=b.pesos_do_corpo(P);N=normais(ro.data);w=lambda *ns:sum(W[:,b.nomes.index(n)] for n in ns)
par=lambda *ns:w(*[n+'_'+l for n in ns for l in 'lr']);ed=arestas(ro.data);dedos=1-np.clip(sum(W[:,b.nomes.index(n)] for n in b.nomes if n.startswith(('thumb','index','middle','ring_','pinky'))),0,1);cab=w('head');zo=O['eye_l'][2]
g=par('lowerarm')*.050+par('upperarm')*.052+par('clavicle')*.055+w('spine_03')*.050+w('spine_02','spine_01','pelvis')*.032+par('thigh')*.035+par('calf')*.048+par('foot','ball')*.035+w('neck_01')*.06+cab*.012+par('hand')*.02+(1-dedos)*.007
P=cresce_mao(P,W)+difunde(N,ed,20)*difunde(g,ed,25)[:,None];x,y,z=P.T;sob=cab*(y<O['eye_l'][1]+.03);P[:,1]-=sob*(.020*np.exp(-((z-zo-.022)/.012)**2)*sm(.068,.045,np.abs(x))+.012*np.exp(-((z-zo+.030)/.016)**2-((np.abs(x)-.040)/.020)**2));P[:,1]+=sob*.012*np.exp(-((z-zo+.055)/.016)**2-((np.abs(x)-.045)/.014)**2)
ro.data.vertices.foreach_set('co',P.astype(np.float32).ravel())
# ---------------- pedra: cada pedaço é aplanado contra o seu próprio plano, em duas escalas, com fendas entre pedaços
def lasca(P,N,passo,forca,sem,torto=.45):
    r=np.random.default_rng(sem);idx=r.permutation(len(P));k=KDTree(len(P));C=[];cel={}
    for i in idx:   # sementes espaçadas
        q=tuple((P[i]/passo).astype(int))
        if q in cel:continue
        cel[q]=1;C.append(i)
    C=np.array(C);kd=KDTree(len(C));[kd.insert(P[c],i) for i,c in enumerate(C)];kd.balance();NC=norm(N[C]+r.normal(size=(len(C),3))*torto);Q=P.copy();f=np.zeros(len(P));tom=r.random(len(C));T_=np.zeros(len(P))
    esc_=P+ruido_suave(P,18/passo*.12,sem)*passo*.25
    for i in range(len(P)):
        v=kd.find_n(Vector(esc_[i]),2);a,b_=v[0],v[1];d=(P[i]-P[C[a[1]]])@NC[a[1]];Q[i]-=NC[a[1]]*np.clip(d,-passo*.35,passo*.5)*forca[i];f[i]=max(0,1-(b_[2]-a[2])/(passo*.16));T_[i]=tom[a[1]]
    return Q,f,T_
fc=(1-.90*cab)*(.35+.65*dedos);Nl=difunde(N,ed,6)
P1,f1,t1=lasca(P,Nl,.115,.80*fc,3);Nl=norm(Nl);P2,f2,t2=lasca(P1,Nl,.045,.62*(.22+.78*fc),5);r=ruido_suave(P2,130,2)
f1s=difunde(f1,ed,1);f2s=difunde(f2,ed,1);P3=P2-Nl*(f1s*.013*fc+f2s*.0045)[:,None]+Nl*(.0016*r[:,:1]);ro.data.vertices.foreach_set('co',P3.astype(np.float32).ravel())
for p in ro.data.polygons:p.use_smooth=True
P=P3;N=normais(ro.data);log('pedra',len(P))
# cor: basalto, mais claro nas arestas, musgo por cima, lapas e água em baixo
cur=np.zeros(len(P));e=ed;d=((P[e[:,1]]-P[e[:,0]])*N[e[:,0]]).sum(1)/np.linalg.norm(P[e[:,1]]-P[e[:,0]],axis=1).clip(1e-5);cur=np.bincount(e[:,0],d,len(P))-np.bincount(e[:,1],((P[e[:,1]]-P[e[:,0]])*N[e[:,1]]).sum(1)/np.linalg.norm(P[e[:,1]]-P[e[:,0]],axis=1).clip(1e-5),len(P));cur=difunde(cur/np.bincount(ed.ravel(),minlength=len(P)),ed,1)
base=np.array((.150,.165,.175))[None]*(.62+.55*t1+.30*t2)[:,None]*(1+.35*r[:,1:2]);base=np.where((t1>.78)[:,None],base*np.array((1.15,1.0,.82)),base);base*=(1+2.2*np.clip(-cur*2.5,-.25,.55))[:,None];base*=(1-.72*np.clip(f1s+.5*f2s,0,1))[:,None]
mr=ruido_suave(P,9,8)[:,0]+.5*ruido_suave(P,40,9)[:,0];musgo=sm(.35,.75,N[:,2]+mr*.55)*(1-.85*cab);base=base*(1-musgo[:,None])+musgo[:,None]*np.array((.060,.105,.028))*(1+.5*r[:,2:3]);molh=sm(.5,.12,P[:,2]+.05*mr);base*=(1-.45*molh)[:,None]
textura(Image.open(AQUI+'/../../realista/tex/lisa_diff.jpg').convert('RGB'),'adamastor_pedra',1024,lambda x:.86+np.repeat(x.mean(2,keepdims=True)-x.mean(),3,2)*1.5,.09)
tinge(ro,base.clip(0,1),0,.5*molh);uv_caixa(ro,2.2);b.veste(ro,W,.62,obra('adamastor_pedra',82))
# olhos em brasa, metidos nas órbitas
br=[]
for l in 'lr':o=torno('brasa',[(0,.021),(.012,.017),(.020,.006),(.020,-.006),(.012,-.017),(0,-.021)],16);move(o,Matrix.Translation(Vector(O['eye_'+l])+Vector((0,-.012,0))));br.append(o)
br=junta_pecas('brasas',br);tinge(br,(1.,.24,.02));uv_caixa(br,1);b.veste_osso(br,'head',.5,obra('0',30,0,'brasa',2));bpy.data.objects.remove(b.itens.pop('low-poly'));bpy.data.objects.remove(b.itens.pop('eyelashes01'))
# ---------------- animações: tudo pesado
PAR=dict(tl=-16,cl=26,tr=2,cr=22,al=12,ar=12,bl=-14,br=-8,el=-24,er=-28,s1=12,s2=5,tyl=11,tyr=11,hx=-12,ml=.55,mr=.55)
def parado(t):
    g=dict(PAR);s=sen(t/2.4);g.update(s1=12+2.2*s,s2=5+1.4*s,al=12+2*s,ar=12+2*s,hz=9*sen(t/4.8),hx=-12-2*s,el=-24-3*s,er=-28-3*s);return g
def correr(t):
    f=t/1.15;C=lambda d:cos_(f+d)
    return dict(PAR,px=6,s1=14,s2=6,pz=11*C(0),sz=-11*C(0),hz=6*C(0),py=0,tl=-14-24*C(0),tr=-14-24*C(.5),cl=24+40*max(0,C(.31))**1.2,cr=24+40*max(0,C(.81))**1.2,fl=8*C(.4),fr=8*C(.9),bl=-10+22*C(0),br=-10+22*C(.5),el=-26,er=-26,al=14,ar=14,salto=4*abs(sen(f,.05)),tyl=9,tyr=9)
Z0={**PAR,'px':0,'pz':0,'sz':0,'salto':0,'hz':0}
atacar=chaves([(0,Z0),(.20,dict(px=-12,s1=-10,s2=-8,hx=-18,al=26,ar=26,bl=-165,br=-165,el=-42,er=-42,tl=-22,cl=30,tr=4,cr=24,ml=1.1,mr=1.1)),(.40,dict(px=20,s1=34,s2=18,hx=-34,al=16,ar=16,bl=-72,br=-72,el=-12,er=-12,tl=-52,cl=66,tr=-24,cr=62,ml=1.2,mr=1.2)),(.56,dict(px=22,s1=38,s2=20,hx=-34,bl=-64,br=-64,el=-10,er=-10)),(.82,dict(px=6,s1=20,al=16,ar=16,bl=-26,br=-24,el=-28,er=-28,tl=-24,cl=36,tr=-6,cr=32)),(1.0,Z0)])
mov=Movimentos(b,fecha,dict(parado=(parado,4.8),correr=(correr,1.15),atacar=(atacar,1.0),cair=(queda(PAR),1.1)))
# ---------------- algas: barba, sobrancelhas, cabelo e tufos nos ombros
class Sup(Pelo):
    def __init__(s,o,W):
        me=o.data;me.calc_loop_triangles();s.V=pontos(me);s.N=norm(difunde(normais(me),arestas(me),12));s.T=np.array([t.vertices[:] for t in me.loop_triangles]);s.L=s.T;s.W=W;s.bv=arvore(o);s.b=b;s.kd=KDTree(len(s.V));[s.kd.insert(p,i) for i,p in enumerate(s.V)];s.kd.balance()
sp=Sup(ro,W);V=sp.V;x,y,z=V.T;frente=y<O['eye_l'][1]+.075
barba=cab*frente*sm(zo-.062,zo-.085,z)*(1-np.exp(-((x/.036)**2+((z-zo+.075)/.013)**2)**2));topo=cab*(y>O['eye_l'][1]+.10)*sm(zo-.06,zo-.0,z);tufo=(par('clavicle')+par('upperarm'))*sm(.6,.9,sp.N[:,2])*sm(.1,.5,mr)+.5*w('spine_03')*sm(.55,.85,sp.N[:,2])*sm(.2,.6,mr)
def algas(m,n,comp,larg,K,so,d,cai=1.0,solta=.35):
    pe=lambda t,tl:m[t].mean(1).clip(0,1)+1e-9;p,nn=sp.raizes(n,pe);r=ruido_suave(p,45,4);c=comp*rng.uniform(.45,1.15,n);G=sp.cresce(p,nn,c,norm(nn*.7+np.array(d)+r*.5),norm(np.array([0,-.12,-1.])*cai+np.array(d)*.3+r*solta),K,1.5,(.002,.010));o=rng.random(n)*6.28;t=np.linspace(0,1,K);G=G+np.stack([np.sin(t[None]*7+o[:,None]),np.cos(t[None]*6+o[:,None]),0*t[None]+0*o[:,None]],2)*(.007*t)[None,:,None]
    cor=np.array([(.016,.034,.008),(.032,.044,.009),(.010,.024,.010),(.042,.027,.008)])[rng.integers(0,4,n)]*rng.lognormal(0,.25,(n,1));WW=np.array([W[sp.kd.find(Vector(q))[1]] for q in p]);poe_fios(b,G,larg*rng.uniform(.5,1.5,n),cor,W=WW,brilho=1.2,**{so:1})
algas(barba,2100,.25,.0036,9,'so_perto',(0,-.5,-.6));algas(topo,1300,.19,.0034,8,'so_perto',(0,.9,.0));algas(tufo,2600,.17,.0032,7,'so_perto',(0,0,0))
algas(barba,270,.25,.011,5,'so_longe',(0,-.5,-.6));algas(topo,170,.19,.011,4,'so_longe',(0,.9,0));algas(tufo,300,.17,.011,3,'so_longe',(0,0,0))
# ---------------- cracas e lapas, em cachos
def craca(k):
    r=.010+.010*rng.random();h=r*rng.uniform(.8,1.3);n=14;pf=[(r,0),(r*.86,h*.45),(r*.58,h),(r*.44,h*.97),(r*.36,h*.45),(0,h*.4)];o=torno('craca',pf,n);v=pontos(o.data);a=np.arctan2(v[:,1],v[:,0]);v[:,:2]*=(1+.13*np.cos(a*7+k))[:,None];o.data.vertices.foreach_set('co',v.astype(np.float32).ravel());o['h']=h;return o
cr=[];wc=[];zona=(par('upperarm','clavicle','thigh','calf','lowerarm')+w('spine_03','spine_02','pelvis'))*(ruido_suave(P,14,21)[:,0]>.28);p,nn=sp.raizes(230,lambda t,tl:zona[t].mean(1)+1e-9)
for k in range(len(p)):
    o=craca(k);move(o,Matrix.Translation(Vector(p[k]-nn[k]*.003))@Vector(nn[k]).to_track_quat('Z','Y').to_matrix().to_4x4());cr.append(o);wc+= [sp.kd.find(Vector(p[k]))[1]]*len(o.data.vertices)
cr=junta_pecas('cracas',cr);v=pontos(cr.data);wc=np.array([sp.kd.find(Vector(q))[1] for q in v]);tinge(cr,np.array((.50,.47,.40))*(1+.5*ruido_suave(v,70,2)[:,:1]));uv_caixa(cr,8);b.veste(cr,W[wc],.25,obra('adamastor_pedra',88))
# ---------------- vela rasgada à cinta, com a cruz; corda por cima
zc=O['spine_01'][2]+.015;tr=arvore(ro);na,nz=120,34;V=[];F=[];U=[]
def anel(z,folga):
    R=[]
    for j in range(na):a=2*math.pi*j/na;h=tr.ray_cast(Vector((0,O['pelvis'][1],z)),Vector((math.sin(a),-math.cos(a),0)));R.append(h[3] if h[0] is not None else .26)   # de dentro para fora, para não apanhar as mãos
    R=np.array(R);R=np.minimum(R,.36);k=np.stack([np.arange(na),(np.arange(na)+1)%na],1);return difunde(np.maximum(R,difunde(R,k,6)),k,4)+folga
R0=anel(zc,.014);R1=np.maximum(anel(zc-.12,.02),R0)
for i in range(nz):
    t=i/(nz-1)
    for j in range(na):a=2*math.pi*j/na;q=min(1,t*3.2);R=R0[j]*(1-q)+R1[j]*q+.035*t;V.append((math.sin(a)*R,O['pelvis'][1]-math.cos(a)*R,zc-t*.44));U.append((j/na*4 if j<na else 4,1-t))
for i in range(nz-1):
    for j in range(na):k=i*na+j;m=i*na+(j+1)%na;F.append((k,m,m+na,k+na))
ve=objeto('vela',V,F);P0=pontos(ve.data);U=np.array(U);a=U[:,0]/4;t=1-U[:,1];rasg=.72+.20*np.sin(a*2*np.pi*3+1)+.10*np.sin(a*2*np.pi*11)+.07*np.abs(np.sin(a*2*np.pi*23));fr=np.abs((a+.5)%1-.5);rasg=np.where(fr<.10,np.maximum(rasg,1.02),rasg);BR=[(tuple(n for n in b.nomes if n.endswith('_'+l) and not n.startswith(('thigh','calf','foot','ball'))),'spine_01') for l in 'lr'];Wv=b.pesos_do_corpo(P0,BR);Wv=difunde(Wv,arestas(ve.data),16)
Vv=simula(b,ve,Wv,PAR,preso=sm(.12,.02,t),massa=.4,tens=16,dobra=1.6,quadros=44,entrada=22,folga=.045,auto=False);ve.data.vertices.foreach_set('co',Vv.astype(np.float32).ravel())
n=1024;X_,Y_=np.meshgrid(np.arange(n)/n,np.arange(n)/n);im=np.zeros((n,n,3));im[:]=(.10,.20,.86);im*=(.80+.2*np.random.default_rng(1).random((64,64)).repeat(16,0).repeat(16,1))[...,None]
def cruz(cx,cy,s):
    dx=np.abs((X_-cx+.5)%1-.5)/s;dy=np.abs(Y_-cy)/s;return ((dx<.16+.24*np.clip(dy-.35,0,1)**1.5)&(dy<1))|((dy<.16+.24*np.clip(dx-.35,0,1)**1.5)&(dx<1))
im[cruz(0,.52,.30)]=(.88,.84,.74);im[(Y_%.25)<.006]*=.6;suj=np.asarray(Image.fromarray((np.random.default_rng(4).random((24,24))*255).astype(np.uint8)).resize((n,n),Image.BICUBIC),float)/255;im*=(.62+.5*suj)[...,None];textura(Image.fromarray((im*255).clip(0,255).astype(np.uint8)),'adamastor_vela_eq',1024,None,.03)
por_uv(ve,U*[1,1]);sj=sm(.4,1.1,t/rasg);tinge(ve,np.array((1,1,1))*(1-.45*sj)[:,None]);ve.data.update()
bm=bmesh.new();bm.from_mesh(ve.data);uvl=bm.loops.layers.uv['UV'];[l.__getitem__(uvl).__setattr__('uv',(l[uvl].uv.x+4,l[uvl].uv.y)) for f_ in bm.faces if max(l[uvl].uv.x for l in f_.loops)-min(l[uvl].uv.x for l in f_.loops)>2 for l in f_.loops if l[uvl].uv.x<1];bm.to_mesh(ve.data);bm.free()
b.veste(ve,Wv,.5,obra('adamastor_vela_eq',90,0,'linho',5));corta_campo(ve,(t-rasg)*.1);engrossa(ve,.004)
def volta(z,folga):
    R=anel(z,folga);C=[(math.sin(2*math.pi*j/na)*R[j%na],O['pelvis'][1]-math.cos(2*math.pi*j/na)*R[j%na],z+.010*math.sin(j*.21)) for j in range(na+1)];return np.array(C)
def torcida(nome,C,r,cor):   # corda de três cabos
    pc=[];m=len(C)*3;tt=np.linspace(0,len(C)-1,m);C=np.stack([np.interp(tt,np.arange(len(C)),C[:,i]) for i in range(3)],1);T=norm(np.gradient(C,axis=0));u=norm(np.cross(T,[0,.05,1.]));v_=np.cross(T,u);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
    for k in range(3):f=L/r*.75+k*2.094;pc.append(tubo('c',C+(u*np.cos(f)[:,None]+v_*np.sin(f)[:,None])*r*.55,r*.62,7))
    o=junta_pecas(nome,pc);v=pontos(o.data);tinge(o,np.array(cor)*(1+.5*ruido_suave(v,80,2)[:,:1]));uv_caixa(o,12);b.veste(o,difunde(b.pesos_do_corpo(v,BR),arestas(o.data),3),.22,obra('0',92,0,'linho',2));return o
torcida('corda',volta(zc+.005,.028),.014,(.30,.20,.10));torcida('corda2',volta(zc-.022,.032),.014,(.26,.17,.085))
# ---------------- corrente a tiracolo com a âncora nas costas
tc=O['spine_03'];C=[]
for j in range(161):
    ang=2*math.pi*j/160;px=math.sin(ang)*.9;py=-math.cos(ang)*.9;z=tc[2]-.02+.24*math.sin(ang);h=tr.ray_cast(Vector((px,tc[1]+py,z)),Vector((-px,-py,0)));q=np.array(h[0]);q[0]=np.clip(q[0],-.36,.36);C.append(q+norm(np.array([px,py,0]))*.022)
C=np.array(C);k=np.stack([np.arange(160),(np.arange(160)+1)%160],1);C=C[:160];C=difunde(C,k,14);D=norm(C-[0,tc[1],0])*[1,1,0];C=C+D*.022
L=np.r_[0,np.cumsum(np.linalg.norm(np.roll(C,-1,0)-C,axis=1))];nl=int(L[-1]/.048);el_=[];C2=np.vstack([C,C[:1]])
for i in range(nl):
    s_=np.array([np.interp((i+.5)/nl*L[-1]+dd,L,C2[:,q]) for dd in(-.01,0,.01) for q in range(3)]).reshape(3,3);T=norm(s_[2]-s_[0]);nn=norm(D[int(np.searchsorted(L,(i+.5)/nl*L[-1])-1)%160]);nn=norm(nn-T*(nn@T));bb=np.cross(T,nn);u=nn if i%2 else bb;f=np.linspace(0,2*math.pi,15);rx,rz=.019,.033;pts=[s_[1]+u*math.cos(q)*rx+T*(math.sin(q)*rx+math.copysign(rz-rx,math.sin(q))) for q in f];el_.append(tubo('elo',pts,.0068,7,cima=tuple(np.cross(u,T))))
co=junta_pecas('corrente',el_);v=pontos(co.data);fe=ruido_suave(v,40,3);cf=np.where(fe[:,:1]>.05,(.20,.085,.035),(.11,.10,.095))*(1+.5*fe[:,1:2]);tinge(co,cf);uv_caixa(co,8);b.veste(co,difunde(b.pesos_do_corpo(v,[(('upperarm_l','lowerarm_l'),'spine_03'),(('upperarm_r','lowerarm_r'),'spine_03')]),arestas(co.data),2),.25,obra('0',58,60,'lisa',1))
an=[tubo('a',[(0,0,.30),(0,0,-.28)],.024,12,cima=(0,1,0)),tubo('t',[(-.17,0,.22),(.17,0,.22)],.018,10),tubo('arg',[(math.cos(q)*.05,0,.35+math.sin(q)*.05) for q in np.linspace(0,2*math.pi,21)],.011,8,cima=(0,1,0)),tubo('br',[(math.sin(q)*.235,0,-.06-math.cos(q)*.225) for q in np.linspace(-1.15,1.15,25)],[.014+.014*math.cos(q*1.1) for q in np.linspace(-1.15,1.15,25)],12,cima=(0,1,0))]
for s_ in(1,-1):o=objeto('u',[(s_*x_,y_,z_) for x_,y_,z_ in((.160,-.010,-.150),(.265,-.010,-.165),(.222,-.010,-.040),(.160,.010,-.150),(.265,.010,-.165),(.222,.010,-.040))],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)]);arruma_normais(o);bisela(o,.004);an.append(o)
an=junta_pecas('ancora',an);h=tr.ray_cast(Vector((0,1.2,tc[2]-.08)),Vector((0,-1,0)));move(an,Matrix.Translation(Vector((0,h[0].y+.055,tc[2]-.10)))@Matrix.Rotation(math.radians(28),4,'Y')@Matrix.Scale(1.25,4));v=pontos(an.data);fe=ruido_suave(v,26,3);tinge(an,np.where(fe[:,:1]>.0,(.22,.09,.035),(.12,.11,.10))*(1+.5*fe[:,1:2]));uv_caixa(an,6);b.veste_osso(an,'spine_03',.5,obra('0',62,55,'lisa',1))
for o,q in((ro,[ro,ve,an]),(ve,[ro,ve]),(cr,[ro])):acrescenta_ao(o,b.sombra_propria(o,q,.14,10))
exporta(b,mov)
