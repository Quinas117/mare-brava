"""Baleeiro dos Açores: camisa às riscas da cor da equipa, barrete de lã, corda à bandoleira e o arpão na mão direita."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read());exec(open(AQUI+'/coisas.py').read());exec(open(AQUI+'/povo.py').read())
from movimentos import *
from PIL import ImageDraw
NOME='baleeiro'
molda(0.,.7)
b=Boneco(NOME,dict(gender=1,age=.68,muscle=.82,weight=.58,race=dict(african=.03,asian=0,caucasian=.97)),dict(noseSize=.55,noseWidth=.55,noseHump=.15,noseTip=.1,chinWidth=.55,headWidth=.25,cheekbones=.35,lips=.0,mouthWidth=.35,earSize=.45,earWing=.4),['eyebrow009','short02','rehmanpolanski_beard_viking','rehmanpolanski_moustache_viking','male_casualsuit03','shoes01'],.14)
pele_tex(NOME,.13,'middleage',cor=1.12,tinta=(1.04,.87,.78))
zc=b.osso('head').head_local.z;zo,cyh,rxh,ryh,zth=medidas();zcin=b.osso('spine_01').head_local.z
def osso_novo(nome,pai):   # osso à parte, no sítio do pai, para a peça se poder soltar
    arm=b.arm;bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='EDIT');e=arm.data.edit_bones;p=e[pai];n=e.new(nome);n.head,n.tail,n.roll=p.head.copy(),p.tail.copy(),p.roll;n.parent=p;bpy.ops.object.mode_set(mode='OBJECT');b.nomes.append(nome);b.W0=np.c_[b.W0,np.zeros(len(b.W0),np.float32)]
def solta(nome,k,fim,arco):
    """leva a peça de onde está para a posição fim (matriz sobre o repouso), em arco. k de 0 a 1"""
    if k<.001:return
    q=b.arm.pose.bones[nome];r=b.osso(nome).matrix_local;M=q.matrix@r.inverted();c=r.translation;a=M@c;z=fim@c;p=a.lerp(z,k)+Vector((0,0,arco*4*k*(1-k)));R=M.to_quaternion().slerp(fim.to_quaternion(),min(1,k*1.2)).to_matrix().to_4x4();q.matrix=Matrix.Translation(p)@R@Matrix.Translation(-c)@r;bpy.context.view_layer.update()
osso_novo('arpao','hand_r')
# ---------------- animações: a mão direita segue o arpão (gx gy gz: punho, em centímetros sobre o peito em repouso; ex ey ez: para onde aponta, sem contar com a volta do tronco)
PAR=dict(tl=-8,cl=12,tr=6,cr=10,tyl=6,tyr=7,s1=-3,pz=-12,sz=-3,hz=12,hx=-1,al=26,ar=30,bl=-4,br=-6,el=-34,er=-60,ml=.6,mr=.6,punho=1,gx=-37,gy=-20,gz=113,ex=6,ey=-14,ez=100)
def depois(g):
    pb=b.arm.pose.bones;w=min(1,max(0,g('punho',0)))
    if w>.01:
        meus=[q for q in pb if q.name.endswith('_r') and q.name.startswith(('upperarm','lowerarm','hand','index','middle','ring_','pinky','thumb'))];antes={q.name:q.matrix_basis.to_quaternion() for q in meus}
        M=pb['spine_03'].matrix@b.osso('spine_03').matrix_local.inverted();pose_mao('r',M@Vector((g('gx')/100,g('gy')/100,g('gz')/100)),Vector((g('ex'),g('ey'),g('ez'))).normalized(),M@Vector((-.85,.55,.95)))
        if w<.99:
            for q in meus:
                a,c=antes[q.name],q.matrix_basis.to_quaternion();q.rotation_quaternion=a.slerp(-c if a.dot(c)<0 else c,w)
            bpy.context.view_layer.update()
    solta('arpao',g('voa',0),CHAO_@b.osso('hand_r').matrix_local.inverted(),.15)
CHAO_=Matrix.Translation((-.62,.75,.03))@Matrix.Rotation(math.radians(80),4,'Z')@Matrix.Rotation(math.radians(-90),4,'X')
def parado(t):
    a,s=sen(t/4),sen(t/2);return dict(PAR,s1=-3+1.6*s,s2=.7*sen(t/2,-.08),pz=-12+5*a,py=2*a,sz=-3-3*a,hz=12+12*sen(t/4,-.1),hx=-1+2.5*sen(t/2,.2),cl=12-5*a,tl=-8+3*a,cr=10+5*a,tr=6-3*a)
def correr(t):   # leva o arpão à altura da anca, com a ponta para a frente
    f=t/.8;C=lambda d:cos_(f+d)
    return dict(PAR,px=3,s1=3+2*cos_(2*f+.1),pz=9*C(0),py=3*sen(f),sz=-8*C(.03),hz=7*C(.05),hx=-3,tl=-10-26*C(0),tr=-10-26*C(.5),cl=14+50*max(0,C(.31))**1.2,cr=14+50*max(0,C(.81))**1.2,fl=9*C(.4),fr=9*C(.9),al=28,bl=-4+34*C(.02),el=-56+16*C(.08),ml=1.1,gx=-38,gy=-6-5*C(.5),gz=106,ex=4,ey=-80,ez=52,salto=3.5*abs(sen(f,.05)))
Z0=dict(PAR,px=0,py=0,s2=0,salto=0)
atacar=chaves([(0,Z0),(.21,dict(px=-4,pz=-32,sz=-16,hz=34,s1=-5,gx=-35,gy=16,gz=124,ex=14,ey=-100,ez=4,bl=-50,el=-40)),(.40,dict(px=7,pz=20,sz=12,hz=-16,s1=9,gx=-17,gy=-50,gz=126,ex=12,ey=-100,ez=-10,bl=16,el=-60)),(.54,dict(px=9,pz=24,sz=14,hz=-18,s1=12,gx=-16,gy=-52,gz=124,ex=12,ey=-100,ez=-12)),(.78,dict(px=1,pz=0,sz=2,hz=2,s1=0,gx=-34,gy=-16,gz=116,ex=8,ey=-60,ez=70)),(1.0,Z0)])   # estocada
arpao=chaves([(0,Z0),(.09,dict(gx=-39,gy=4,gz=136,ex=-10,ey=-100,ez=45)),(.15,dict(px=-6,pz=-36,sz=-18,hz=38,s1=-10,tl=-24,cl=26,tr=14,cr=26,gx=-40,gy=16,gz=146,ex=-14,ey=-100,ez=5,al=20,bl=-78,el=-14)),(.27,dict(px=8,pz=22,sz=14,hz=-18,s1=12,tl=-36,cl=38,tr=16,cr=14,gx=-15,gy=-46,gz=152,ex=8,ey=-100,ez=-4,al=34,bl=20,el=-50)),(.40,dict(px=8,pz=22,sz=12,s1=12,gx=-14,gy=-48,gz=138,ex=8,ey=-100,ez=-10,al=30,bl=-20,el=-60)),(.56,dict(px=-6,pz=-20,sz=-10,hz=20,s1=-8,tl=-34,cl=44,tr=-4,cr=40,gx=-30,gy=2,gz=114,ex=10,ey=-100,ez=10,al=18,bl=-74,el=-10,ml=1.2)),(.74,dict(px=-2,pz=16,sz=8,hz=-12,s1=2,gx=-14,gy=-46,gz=124,ex=8,ey=-100,ez=0,bl=-14,el=-84)),(.92,dict(px=-7,pz=-20,sz=-10,hz=20,s1=-9,gx=-30,gy=2,gz=114,ex=10,ey=-100,ez=10,bl=-74,el=-10)),(1.2,dict(px=-2,pz=4,sz=2,hz=0,s1=0,tl=-20,cl=30,tr=2,cr=26,gx=-20,gy=-34,gz=120,bl=-30,el=-60))])   # lança e puxa a corda à mão, uma e outra vez
tomba=queda(PAR);bracos=chaves([(0,dict(bl=PAR['bl'],br=PAR['br'])),(.5,dict(bl=-34,br=-44)),(.85,dict(bl=30,br=24)),(1.1,dict(bl=44,br=40))])
mov=Movimentos(b,fecha,dict(parado=(parado,4.0),correr=(correr,.8),atacar=(atacar,1.0),arpao=(arpao,1.2),cair=(lambda t:dict(tomba(t),punho=max(0,1-t/.2),voa=float(sm(.12,.75,t)),**bracos(t)),1.1)),depois)
# ---------------- camisa e calças: tecido novo sobre o molde
r_=np.random.default_rng(5);N_=2048
def trama(s,k=1.2):return np.asarray(Image.fromarray(np.random.default_rng(s).integers(0,255,(N_,N_),np.uint8)).filter(ImageFilter.GaussianBlur(k)),np.float32)[...,None]/255-.5
Y_,X_=np.mgrid[0:N_,0:N_]/N_
def pano(x):
    gan=(((x[...,2]-x[...,0])>.05)*(Y_<.60)*255).astype(np.uint8);gan=np.asarray(Image.fromarray(gan).filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.MinFilter(15)).filter(ImageFilter.GaussianBlur(1)),np.float32)[...,None]/255;l=x.mean(2,keepdims=True)
    k=((Y_*34)%1<.5)[...,None];cam=np.where(k,(.10,.20,.86),(.90,.88,.82))*(1+.15*trama(1))   # riscas da cor da equipa
    cor=np.array((.17,.20,.26));cal=cor*(.62+.38*(l/np.median(l[gan[...,0]>.5])).clip(.5,1.25))*(1+.28*trama(3,1.0)+.02*np.sin(X_*N_*.9)[...,None]);im=cam*(1-gan)+cal*gan
    I=Image.fromarray((im.clip(0,1)*255).astype(np.uint8))
    return np.asarray(I,np.float32)/255
textura('male_casualsuit03.jpg',NOME+'_pano_eq',2048,pano,.05)
fa=b.itens['male_casualsuit03'];fa.modifiers.clear();P=pontos(fa.data);ax=np.abs(P[:,0]);h=np.array(b.osso('lowerarm_l').head_local);t_=np.array(b.osso('lowerarm_l').tail_local)
fa=item(b,'male_casualsuit03',obra(NOME+'_pano_eq',88,0,'linho',18),1,.5);P=pontos(fa.data);N=normais(fa.data);r=ruido_suave(P,26,4);x,y,z=P.T;j=lambda n,l,ra:np.exp(-((P-np.array(b.osso(n+'_'+l).head_local))**2).sum(1)/ra**2)
dob=sum(j(n,l,.12) for n in('lowerarm','calf') for l in 'lr')+1.0*np.exp(-((z-.11)/.10)**2)+.6*sum(j('upperarm',l,.12) for l in 'lr')+.35
cola(fa,P+N*(.005+.0055*dob*np.sin(z*120+r[:,0]*7+x*50)+.0035*r[:,1]+.010*sm(.75,.3,z)+.008*sm(.26,.34,np.abs(x)))[:,None])
sa=item(b,'shoes01',obra(NOME+'_sapatos',60),1,.3);textura('shoes01.jpg',NOME+'_sapatos',1024,lambda x:x.mean(2,keepdims=True)*np.array((.85,.60,.40))*1.15)
# ---------------- cinta e lenço ao pescoço
LIN=obra('0',90,0,'linho',9)
ci,R,cy=cintura([fa],zcin-.118,zcin+.035,(.045,.040,.045),obra('0',88,0,'malha',7),0,.009,5)
# lenço ao pescoço
n=120;zn=b.osso('neck_01').head_local.z;V=[]
for i,t in enumerate(np.linspace(0,1,9)):
    a=np.linspace(0,2*np.pi,n,endpoint=False);V.append(np.stack([np.sin(a)*(.078+.030*t),-.012-np.cos(a)*(.082+.040*t),zn+.060-.055*t-.03*t*np.cos(a)+.006*np.sin(a*7+t*4)+.012*math.sin(t*9)],1))
le=grelha('lenco',V,True);tinge(le,(.70,.42,.10));uv_caixa(le,2);b.veste_osso(le,'spine_03',.4,LIN);engrossa(le,.004);no=torno('no',[(0,.016),(.013,.012),(.018,0),(.013,-.012),(0,-.016)],16);q=V[-1][0];move(no,Matrix.Translation(Vector(q)+Vector((0,-.004,.012))));pp=[no]
for s in(1,-1):pp.append(grelha('pt',[[q+np.array((s*(.006+.05*t)+u*.026*t,-.006-.012*math.sin(t*3)+.004*u*u,-.09*t-.010*u*s)) for u in np.linspace(-1,1,7)] for t in np.linspace(0,1,14)]))
no=junta_pecas('no',pp);tinge(no,(.70,.42,.10));uv_caixa(no,2);b.veste_osso(no,'spine_03',.5,LIN)
# ---------------- chapéu
zb=zo.z+.046;rx,ry=rxh+.012,ryh+.012;n=110;V=[];pf=[(1.0,-.004),(1.075,.0),(1.085,.022),(1.08,.046),(1.02,.050),(1.04,.060),(1.03,.085),(.96,.115),(.80,.145),(.55,.165),(.28,.176),(.03,.180)];tt=np.linspace(0,1,70);pf=np.stack([np.interp(tt,np.linspace(0,1,len(pf)),[p[i] for p in pf]) for i in(0,1)],1)
for q,h in pf:a=np.linspace(0,2*np.pi,n,endpoint=False);w=1+.020*np.sin(a*36);V.append(np.stack([np.sin(a)*q*rx*w,cyh-np.cos(a)*q*ry*w,zb+h+0*a],1))
o=grelha('barrete',V,True);v=pontos(o.data);v+=ruido_suave(v,20,3)*.005;cola(o,v);move(o,Matrix.Translation((0,cyh,zb))@Matrix.Rotation(math.radians(-8),4,'X')@Matrix.Translation((0,-cyh,-zb)));tinge(o,(.030,.045,.080));uv_caixa(o,3);b.veste_osso(o,'head',.6,obra('0',95,0,'malha',6));ch=[o]
# ---------------- cabelo e barba
base=np.array((.10,.085,.07));corf=lambda S:base*rng.lognormal(0,.22,(len(S),1))*1+np.array((.07,.068,.065))*(rng.random((len(S),1))<.03)
esc=cabelo_zona(b,'short02',1.40,.03,4);bb=cabelo_zona(b,'rehmanpolanski_beard_viking',b.osso('neck_01').head_local.z,.022,3);mo_=cabelo_zona(b,'rehmanpolanski_moustache_viking',zc,.018,2);P=pontos(b.pele.data);x,y,z=P.T;ax=np.abs(x);bb=bb*(y<cyh+.012);pl=Pelo(b,zc-.09)
esc=esc*sm(zb+.035,zb+.010,z)*sm(cyh-.050,cyh-.030,y);mo_=sm(zo.z-.079,zo.z-.072,z)*sm(zo.z-.049,zo.z-.054,z)*sm(.040,.030,ax)*(y<cyh-.05)
pelos(pl,esc,5200,lambda g:.030+.02*sm(cyh,cyh+.06,g[:,1]),lambda g,n:np.array([0,.35,-.9])+n*.3,lambda g,n:np.array([0,.2,-1.])+n*.1,corf,solto=.0025,afasta=(.001,.008))
# bigode farto
pelos(pl,np.maximum(bb,mo_),15000,lambda g:.013+.020*sm(zo.z-.055,zo.z-.115,g[:,2]),lambda g,n:np.array([0,-.1,-.5])+n*.7,lambda g,n:np.array([0,-.15,-1.])+n*.35,lambda S:np.array((.16,.14,.12))*rng.lognormal(0,.45,(len(S),1)),ruido=.5,rebelde=.08)
B,c=sobrancelhas(b,pl,'eyebrow009',base*.8,1150,(.004,.008));poe_fios(b,B,rng.uniform(.00015,.00024,len(B)),c,so_perto=1);poe_fios(b,B[::8][:,[0,2,4]],.0009,c[::8],so_longe=1);olhos(b)
# ---------------- arpão, com um osso próprio dentro da mão direita: o jogo esconde-o enquanto ele vai no ar
def no_arpao(o,m):
    v=b.veste_osso;b.veste_osso=lambda o,osso,longe=1.,material=None:v(o,'arpao',longe,material);na_mao(b,'r',o,m,.6);b.veste_osso=v
s=np.linspace(-.72,.62,40);ca=tubo('pau',np.stack([0*s,0*s,s],1),.0175+.0006*np.sin(s*23),14);v=pontos(ca.data);por_uv(ca,np.stack([v[:,0]*3+v[:,1]*2,v[:,2]*.8],1));tinge(ca,np.array((.42,.25,.12))*(1+.4*ruido_suave(v,25,3)[:,:1]));no_arpao(ca,obra('0',62,0,'madeira',1))
Z=(0,0,1);L=[tubo('f1',[(0,0,.52),(0,0,.60),(0,0,.67)],[.026,.024,.012],14),tubo('f2',[(0,0,.65),(0,0,1.06)],.0095,12)]
V=np.array([(0,y,1.04+x) for x,y in((.17,0),(.02,.060),(-.055,.078),(-.012,.022),(-.03,0),(-.012,-.022),(-.055,-.078),(.02,-.060))]);bm=bmesh.new();vs=[bm.verts.new(tuple(q-np.array((.004,0,0)))) for q in V];f_=bm.faces.new(vs);r_e=bmesh.ops.extrude_face_region(bm,geom=[f_]);[setattr(x,'co',x.co+Vector((.008,0,0))) for x in r_e['geom'] if isinstance(x,bmesh.types.BMVert)];bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new('pt');bm.to_mesh(me);bm.free();po=bpy.data.objects.new('pt',me);bpy.context.collection.objects.link(po);bisela(po,.002,2);L.append(po)
o=junta_pecas('ferro',L);tinge(o,(.50,.50,.52));uv_caixa(o,5);no_arpao(o,obra('0',32,88,'lisa',2))
CO=(.72,.58,.36);a=np.linspace(0,6.283*7,200);k_=[tubo('v',np.stack([np.cos(a)*.024,np.sin(a)*.024,.50-.018*a/6.283],1),.0085,8,cima=(1,0,0)),tubo('v',[(.024,0,.375),(.040,.004,.33),(.046,.006,.27),(.040,.004,.20),(.044,.0,.14)],[.0085,.0085,.0085,.0085,.011],8,cima=(0,1,0))]
cd=junta_pecas('corda',k_);tinge(cd,CO);uv_caixa(cd,6);no_arpao(cd,obra('0',92,0,'linho',14))
# ---------------- rolo de corda à bandoleira, do ombro esquerdo à anca direita
a=np.linspace(0,2*np.pi,150);RR=[]
tr=[arvore(fa),arvore(ci)]   # passa por cima da cinta
for i in range(6):
    ei=norm(np.array((-.62,0,-1.)));Q=[]
    c_=np.array((0,b.osso('spine_03').head_local.y,b.osso('spine_03').head_local.z-.02+.017*i))
    for x in a:
        d_=ei*math.cos(x)+np.array((0,-1,0))*math.sin(x);r_i=max([.6-h_[3] for h_ in(t.ray_cast(Vector(c_+d_*.6),-Vector(d_),.6) for t in tr) if h_[0] is not None] or [.16]);Q.append(r_i)
    Q=np.array(Q).clip(.09,.36)
    for _ in range(10):Q=.5*Q+.25*(np.roll(Q,1)+np.roll(Q,-1))
    RR.append(tubo('v',[c_+(ei*math.cos(x)+np.array((0,-1,0))*math.sin(x))*(r_i+.012+.004*math.sin(i*2+x*3)) for x,r_i in zip(a,Q)],.0095,8,cima=(.3,.2,1)))
rl=junta_pecas('rolo',RR);tinge(rl,CO);uv_caixa(rl,6);b.veste(rl,difunde(b.pesos_do_corpo(pontos(rl.data),[(('upperarm_l','upperarm_r','lowerarm_l','lowerarm_r','hand_l','hand_r'),'spine_03')]),arestas(rl.data),4),.4,obra('0',92,0,'linho',14))
acaba_pele(b,np.maximum(esc,np.maximum(bb,mo_)*.7),[fa,sa],[fa]+ch,longe=.2,tira=lambda P:P[:,2]<.10);acrescenta_ao(ch[0],b.sombra_propria(ch[0],[b.pele,fa,ci],raios=10));acrescenta_ao(fa,b.sombra_propria(fa,[ci,rl],raios=10))
_g=mov.grava;mov.grava=lambda:_g(('arpao',));exporta(b,mov)
