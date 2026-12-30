"""D. Teresa: vestido comprido de mangas largas, manto da cor da equipa, véu e coroa. Braços cruzados, de quem não está para conversas."""
import sys,os;G_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,G_)
exec(open(G_+'/gente.py').read());exec(open(G_+'/coisas.py').read())
from movimentos import *
exec(open(G_+'/povo.py').read())
b=Boneco('teresa',dict(gender=0,age=.66,muscle=.5,weight=.52,race=dict(african=0,asian=0,caucasian=1)),dict(noseWidth=-.05,noseHump=.35,noseLength=.15,cheekbones=.55,lips=.15,eyeSize=.1,chinWidth=.05,chinProminent=.25),['eyebrow010','short02','toigo_long_full_skirt','toigo_basic_tucked_t-shirt','toigo_ankle_boots_female'],.05)
pele_tex('teresa',.05,'middleage','female',tinta=(1.03,.95,.92));OURO=(.80,.47,.13)
zs=b.osso('upperarm_l').head_local.z;xs=abs(b.osso('upperarm_l').head_local.x);zn=b.osso('neck_01').head_local;zc=b.osso('pelvis').head_local.z+.10
PAR=dict(tl=-4,cl=5,tr=3,cr=4,s1=-2,tyl=2,tyr=2,pz=-8,sz=-3,hz=14,hx=-5,al=34,ar=34,bl=-10,br=-10,cruza=1)
def ancas(P,V):
    R=pontos(b.base.data);zq=b.osso('pelvis').head_local.z+.075;m=np.abs(R[:,2]-zq)<.03;m&=np.abs(R[:,0])<.26;rx_=np.abs(R[m][:,0]).max();c_=R[m][:,1].mean()
    for l,s in(('r',-1),('l',1)):pose_mao(l,P((s*(rx_+.050),c_-.020,zq)),V((-s*.2,-1,.35)),P((s*.95,.30,1.10)),(60,66,36))
maos=Maos(cruza=('pelvis',dict(PAR,cruza=0),'lr',ancas))
def parado(t):
    g=dict(PAR);s=sen(t/2);g.update(s1=-2+1.0*s,hz=14+4*sen(t/2,.2),hx=-5-2*s);return g
def ralhar(t):   # abana a cabeça, inclinada para a frente
    f=t/1.2;s=sen(f);return dict(PAR,s1=5+2.5*sen(2*f),hz=10*s,hx=2+3*sen(2*f,.1),sz=-3+2*s)
mov=Movimentos(b,fecha,dict(parado=(parado,2.0),ralhar=(ralhar,1.2)),maos)
SEM={**PAR,'cruza':0,'bl':-6,'br':-6,'el':-20,'er':-20,'al':46,'ar':46}
# ---------------- vestido: corpete com galão ao peito e saia até ao chão
co=copia(b.base,'corpete');co.modifiers.clear();W=b.W0;P=pontos(co.data);mao=sum(W[:,b.nomes.index(n)] for n in b.nomes if n.startswith(('hand','thumb','index','middle','ring_','pinky')));ax=np.abs(P[:,0]);dec=zn.z+.010-.035*np.clip(1-(ax/.10)**2,0,1)*(P[:,1]<0);cint=b.osso('spine_01').head_local.z-.05
f=np.maximum(np.maximum(np.where(ax<.17,P[:,2]-dec,-.05),np.where(ax<.33,cint-P[:,2],-1)),(mao-.35)*.1);corta_campo(co,f);solda(co);maior_ilha(co);subdiv(co,1);uniforme(co,.011,3);alisa(co,60,.6);A_1=pontos(co.data);alisa(co,260,.6);A_2=pontos(co.data);k=sm(.18,.12,np.abs(A_1[:,0]))[:,None];cola(co,A_1*(1-k)+A_2*k);P=pontos(co.data);Wc=difunde(b.pesos_do_corpo(P),arestas(co.data),4);cola(co,P+normais(co.data)*.014);VI=(.155,.018,.040)
tinge(co,VI);uv_caixa(co,1);b.veste(co,Wc,.25,obra('0',74,0,'linho',8));borda(co,.0055,OURO,obra('0',40,80),fica=lambda q:q[:,2].mean()>zs)
sa=b.itens['toigo_long_full_skirt'];sa.modifiers.clear();subdiv(sa,1);P=pontos(sa.data);zt=P[:,2].max();zm=P[:,2].min();W=difunde(b.le_pesos(sa),arestas(sa.data),12);q=P.copy();k=sm(zt-.2,zm,P[:,2])[:,None];q[:,:2]*=1+.16*k;q[:,2]-=(zm-.035)*k[:,0]*1.0;cola(sa,q);P=q;zm=P[:,2].min()
V=simula(b,sa,W,SEM,preso=sm(zt-.12,zt-.05,P[:,2]),massa=.36,tens=15,dobra=1.4,quadros=44,entrada=18,folga=.006,auto=False);V[:,2]=np.maximum(V[:,2],.012);cola(sa,V);v=(P[:,2]-zm)/(zt-zm);n=1024;yy=np.arange(n)/(n-1.);xx=np.arange(n)/n;X_,Y_=np.meshgrid(xx,yy);im=np.empty((n,n,3));im[:]=(.44,.145,.22)
o_=((Y_>.915)&(Y_<.925))|((Y_>.985))|((np.abs((X_*20)%1-.5)*1.4+np.abs(Y_-.955)/.026)<.72);im[o_]=(.86,.65,.30);textura(Image.fromarray((im*255).astype(np.uint8)),'teresa_saia',1024);ang=np.arctan2(P[:,0],-(P[:,1]-P[:,1].mean()));tinge(sa);por_uv(sa,np.stack([np.abs(ang)/np.pi*2,v],1));b.veste(sa,W,.4,obra('teresa_saia',74,0,'linho',5));sa['dupla']=1
textura('toigo_ankle_boots_female.jpg','teresa_botas',512,lambda x:x*.10);bo=item(b,'toigo_ankle_boots_female',obra('teresa_botas',45),1,.2);bpy.data.objects.remove(b.itens.pop('toigo_basic_tucked_t-shirt'))
cinto,R_,cy=cintura([co,sa],cint-.005,cint+.040,OURO,obra('0',40,80),0,.006,2);P=pontos(co.data)
# punhos dourados
for l in 'lr':
    A_=b.osso('lowerarm_'+l);h,t_=np.array(A_.head_local),np.array(A_.tail_local);d=norm(t_-h);m=P[np.linalg.norm(P-t_,axis=1)<.06];rr=np.percentile(np.linalg.norm(m-t_-((m-t_)@d)[:,None]*d,axis=1),85)+.004;pu=torno('punho',[(rr*.98,-.028),(rr*1.05,-.026),(rr*1.05,.010),(rr*.98,.012)],32);q_=Vector(d).to_track_quat('Z','Y').to_matrix().to_4x4();move(pu,Matrix.Translation(Vector(t_-d*.030))@q_);tinge(pu,OURO,0,.2);uv_caixa(pu,5);b.veste_osso(pu,'lowerarm_'+l,.4,obra('0',36,88))
# ---------------- manto comprido da cor da equipa, preso nos ombros
V=[];F=[];na,nz=81,64;L=zn.z-.02
for i in range(nz):
    t=i/(nz-1)
    for j in range(na):u=j/(na-1)*2-1;a_=u*(1.95-.55*t);r=.17+.20*t;V.append((math.sin(a_)*r,.02+math.cos(a_)*(.115+.30*t),zn.z+.015-.040*abs(u)**2-L*t+.02*math.sin(a_*8)*t))
for i in range(nz-1):
    for j in range(na-1):k=i*na+j;F.append((k,k+1,k+na+1,k+na))
ma=objeto('manto',V,F);UV=np.array([(j/(na-1),1-i/(nz-1)) for i in range(nz) for j in range(na)]);vv=1-UV[:,1]
for _ in range(2):fora_de(ma,[co,b.base],.024,.22)
P=pontos(ma.data);W=b.pesos_do_corpo(P);k=sm(.08,.35,vv)[:,None];fx=np.zeros_like(W);fx[:,b.nomes.index('spine_02')]=1;W=W*(1-k)+fx*k
for nn in b.nomes:
    if nn.startswith(('hand','lowerarm','thigh','calf','upperarm','clavicle')):W[:,b.nomes.index('spine_03')]+=W[:,b.nomes.index(nn)];W[:,b.nomes.index(nn)]=0
W=difunde(W,arestas(ma.data),8);V=simula(b,ma,W,SEM,preso=(vv<.04).astype(float),massa=.32,tens=16,dobra=1.8,corpos=[co,sa],folga=.008,auto=False);V[:,2]=np.maximum(V[:,2],.012);cola(ma,V)
def folga_na_pose(o,W,alvos,d,voltas=10):
    b.mov.pose(lambda n,q=0:SEM.get(n,q));M=b.matrizes();Vp=b.dobra(pontos(o.data),W,False,M);ed=arestas(o.data);D=np.zeros(len(Vp));tc=[BVHTree.FromPolygons([Vector(q) for q in b.dobra(pontos(a_.data),b.le_pesos(a_),False,M)],[p.vertices[:] for p in a_.data.polygons]) for a_ in alvos]
    for i,q in enumerate(Vp):
        for t_ in tc:
            h=t_.ray_cast(Vector((q[0],1.2,q[2])),Vector((0,-1,0)))[0]
            if h is not None and h.y>-.02:D[i]=max(D[i],h.y+d-q[1])
    for _ in range(voltas):D=np.maximum(D,difunde(D,ed,8))
    Vp[:,1]+=D;V=b.dobra(Vp,W,True,M);b.mov.limpa();cola(o,V)
folga_na_pose(ma,W,[co,sa],.020);bd=np.minimum(np.minimum(UV[:,0],1-UV[:,0])*1.2,UV[:,1]);our=(bd<.030);tinge(ma,np.where(our[:,None],(.80,.62,.30),(.85,.85,.85)),np.where(our,0.,1.));uv_caixa(ma,1);b.veste(ma,W,.35,obra('0',84,0,'linho',6));engrossa(ma,.004);b.veste(ma,b.le_pesos(ma),.35,obra('0',84,0,'linho',6));ma['dupla']=1
tp=arvore(co)
for s_ in(1,-1):
    h_=tp.ray_cast(Vector((s_*(xs-.040),-.6,zs+.012)),Vector((0,1,0)))
    if h_[0] is None:continue
    o=torno('firmal',[(0,.016),(.010,.014),(.016,.009),(.022,.009),(.026,.004),(.026,-.004)],28);move(o,Matrix.Translation(h_[0])@h_[1].to_track_quat('Z','Y').to_matrix().to_4x4());tinge(o,OURO,0,.3);uv_caixa(o,6);b.veste_osso(o,'spine_03',.5,obra('0',30,92))
# ---------------- véu e barbeta: só se vê a cara
esc=cabelo_zona(b,'short02',1.38,.03,5);zo,cyh,rx,ry,zt_=medidas();CR=(.90,.88,.82)
def fc(P):x,y,z=P.T;ro=np.where(y<cyh+.0,1-np.hypot(x/.062,(z-(zo.z-.012))/.074),-1.);return np.maximum(ro*.1,np.maximum((zn.z-.005)-z,np.abs(x)-.13))
ba=copia(b.base,'barbeta');ba.modifiers.clear();corta_campo(ba,fc(pontos(ba.data)));solda(ba);maior_ilha(ba);uniforme(ba,.008,3);alisa(ba,30,.6);Pq=pontos(ba.data);dob=ruido_suave(Pq*[1,1,3],22,3)[:,0];cola(ba,Pq+normais(ba.data)*(.008+.0025*np.sin(Pq[:,2]*190+dob*3)*sm(zo.z-.06,zo.z-.12,Pq[:,2]))[:,None]);uv_caixa(ba,1);tinge(ba,CR);Wb=difunde(b.pesos_do_corpo(pontos(ba.data)),arestas(ba.data),8);b.veste(ba,Wb,.45,obra('0',90,0,'linho',12));engrossa(ba,.003);b.veste(ba,b.le_pesos(ba),.45,obra('0',90,0,'linho',12))
V=[];na,nz=91,54
for i in range(nz):
    t=i/(nz-1);z_=zt_+.022-(zt_-zn.z-.01)*max(0,(t-.22)/.78)
    for j in range(na):
        u=j/(na-1)*2-1;a_=u*(1.98-.75*sm(.40,.85,t));e=min(1,t/.22);rr=math.sin(e*math.pi/2);zz=z_-(.075*(1-math.cos(e*math.pi/2)) if t<=.22 else .075-.0);w=1+.30*sm(.45,1,t);V.append((math.sin(a_)*(rx+.024)*rr*w,cyh+math.cos(a_)*(ry+.024)*rr*(1+.35*sm(.45,1,t))+.004,zz+.004*math.sin(a_*7)*t))
F=[(i*na+j,i*na+j+1,(i+1)*na+j+1,(i+1)*na+j) for i in range(nz-1) for j in range(na-1)];ve=objeto('veu',V,F);solda(ve,1e-5);arruma_normais(ve)
for _ in range(2):fora_de(ve,[ba,ma,b.base],.012,.10)
Pv=pontos(ve.data);alto=sm(zo.z-.02,zo.z+.03,Pv[:,2]);W=np.zeros((len(Pv),len(b.nomes)),np.float32);k=sm(zn.z-.01,zo.z-.03,Pv[:,2]);W[:,b.nomes.index('head')]=k;W[:,b.nomes.index('spine_03')]=1-k;V=simula(b,ve,W,SEM,preso=alto.astype(float),massa=.18,tens=13,dobra=.9,quadros=40,entrada=16,corpos=[ma,co],folga=.007,auto=False);cola(ve,V);tinge(ve,CR);uv_caixa(ve,1);b.veste(ve,W,.4,obra('0',88,0,'linho',14));engrossa(ve,.002);b.veste(ve,b.le_pesos(ve),.4,obra('0',88,0,'linho',14));ve['dupla']=1
# ---------------- coroa de florões por cima do véu
zc_=zo.z+.066;r1,r2=rx+.034,ry+.034;na=320;a=np.linspace(0,2*np.pi,na,endpoint=False);f=(a/(2*np.pi)*8)%1;d=np.abs(f-.5)*2;alto=.026+.034*np.clip(1-(d/.42)**2,0,1)**.7;V=[np.stack([np.sin(a)*(r1+.010*t),cyh-np.cos(a)*(r2+.010*t),zc_+alto*t],1) for t in np.linspace(0,1,24)]
cr=grelha('coroa',V,True);tinge(cr,np.array(OURO)*1.05,0,.2);uv_caixa(cr,8);b.veste_osso(cr,'head',.6,obra('0',26,94,'lisa',2));engrossa(cr,.0035,1);b.veste(cr,b.le_pesos(cr),.6,obra('0',26,94,'lisa',2));g1=[];g2=[]
for k in range(16):
    x=2*np.pi*k/16;bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=10,radius=.0058 if k%2 else .0042);o=bpy.context.object;move(o,Matrix.Translation((math.sin(x)*(r1+.006),cyh-math.cos(x)*(r2+.006),zc_+.013)));tinge(o,((.55,.01,.02) if k%4==1 else (.01,.30,.12)) if k%2 else (.88,.86,.80),0,1);(g1 if k%2 else g2).append(o)
for l,m_ in((g1,obra('0',10)),(g2,obra('0',22))):o=junta_pecas('joias',l);[setattr(p,'use_smooth',True) for p in o.data.polygons];b.veste_osso(o,'head',.4,m_)
pl=Pelo(b,zn.z);B,c=sobrancelhas(b,pl,'eyebrow010',np.array((.022,.013,.009)),1700,(.004,.007));poe_fios(b,B,rng.uniform(.0001,.00016,len(B)),c,so_perto=1);poe_fios(b,B[::8][:,[0,2,4]],.0007,c[::8],so_longe=1);olhos(b)
acaba_pele(b,esc*.5,[co,sa,bo],[co,ba,sa],tira=lambda P:(P[:,2]<zn.z-.012)&(b.pesos_do_corpo(P)[:,[i for i,n in enumerate(b.nomes) if n.startswith(('hand','thumb','index','middle','ring_','pinky'))]].sum(1)<.35))
for o,l in((ma,[ma,co]),(ve,[ve,ba]),(ba,[ba,b.pele])):acrescenta_ao(o,b.sombra_propria(o,l,raios=8))
exporta(b,mov)
