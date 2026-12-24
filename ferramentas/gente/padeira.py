"""A Padeira de Aljubarrota, com a pá do forno. O avental, o lenço e a saia têm a cor da equipa."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read())
from movimentos import *
b=Boneco('padeira',dict(gender=0,age=.62,muscle=.8,weight=.68,race=dict(african=.04,asian=0,caucasian=.96)),dict(noseWidth=.2,noseHump=.25,chinWidth=.4,chinProminent=.2,headWidth=.2,cheekbones=.3,lips=.1,noseSize=.1),['eyebrow006','short02','toigo_basic_tucked_t-shirt','toigo_long_full_skirt','toigo_ankle_boots_male'],.12)
pele_tex('padeira',.10,'middleage','female',tinta=(1.02,.93,.89))
PAR=dict(tl=-8,cl=12,tr=8,cr=8,pz=-10,sz=-8,hz=11,s1=5,az=100,elv=44,cx=-7,cy=36,cz=112,tyl=4,tyr=4)
def parado(t):
    g=dict(PAR);s=sen(t/2);g.update(s1=5+1.5*s,cz=112+.9*s,elv=44+1.5*s,hz=11+4*sen(t/2,.2));return g
def correr(t):
    f=t/.72;C=lambda d:cos_(f+d)
    return dict(px=5,s1=7,s2=4,pz=-8+6*C(0),sz=-6-4*C(0),hz=8+C(0),hx=-6,tl=-10-24*C(0),tr=-10-24*C(.5),cl=18+44*max(0,C(.31)),cr=18+44*max(0,C(.81)),az=96,elv=36+3*C(.2),cx=-6,cy=36,cz=108+1.6*sen(2*f),salto=3*abs(sen(f,.05)))
Z0={**PAR,'px':0,'hx':0,'salto':0}
atacar=chaves([(0,Z0),(.26,dict(px=4,pz=-30,sz=-20,hz=28,s1=6,tl=-24,cl=26,tr=12,cr=16,az=105,elv=16,cx=-9,cy=34,cz=122)),(.40,dict(pz=6,sz=2,hz=0,s1=11,tl=-26,cl=22,tr=20,cr=14,az=8,elv=-2,cx=0,cy=36,cz=114)),(.56,dict(pz=34,sz=20,hz=-22,s1=10,tl=-14,cl=18,tr=18,cr=22,az=-62,elv=2,cx=7,cy=34,cz=112)),(.75,dict(pz=12,sz=6,hz=-6,az=20,elv=26,cz=112)),(1.0,Z0)])
cair=chaves([(0,{**PAR,'px':0,'recua':0,'baixa':0,'solta':0,'al':10,'ar':10,'bl':-40,'br':-40,'el':-60,'er':-60}),(.2,dict(px=12,s1=18,tl=-34,cl=60,tr=-26,cr=64,recua=2,baixa=-11,hx=14,solta=.5)),(.55,dict(px=-46,pz=-8,sz=0,s1=12,tl=-50,cl=66,tr=-36,cr=60,al=0,ar=-6,bl=-30,br=-40,recua=30,baixa=-56,hx=18,solta=.85)),(.85,dict(px=-84,s1=4,tl=-18,cl=34,tr=-6,cr=18,al=-24,ar=-30,bl=4,br=8,recua=42,baixa=-74,hx=-2,solta=1)),(1.1,dict(px=-87,s1=0,tl=-12,cl=28,tr=0,cr=8,al=-22,ar=-30,bl=12,br=12,recua=42,baixa=-76,hx=-6,hz=16,solta=1))])
# a pá tem um osso próprio, que as duas mãos seguem
arm=b.arm;bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='EDIT');eb=arm.data.edit_bones.new('pa');eb.head=(0,0,0);eb.tail=(0,0,.5);eb.parent=arm.data.edit_bones['Root'];bpy.ops.object.mode_set(mode='OBJECT');b.nomes.append('pa');b.W0=np.c_[b.W0,np.zeros(len(b.W0),np.float32)]
MEM={}
def segura(g):
    pb=arm.pose.bones;k=g('solta',0)
    if k<.5:
        tau=math.radians(g('pz',0)+2*g('sz',0));T=Matrix.Rotation(tau,3,'Z');a,e=math.radians(g('az',100)),math.radians(g('elv',42));h=pb['spine_02'].head;h0=arm.data.bones['spine_02'].head_local
        ex=T@Vector((-math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)));C=Vector((h.x,h.y,0))+T@Vector((g('cx',-7)/100,-g('cy',37)/100,0))+Vector((0,0,g('cz',112)/100+h.z-h0.z));G1,G2=C-ex*.17,C+ex*.17;ob=set(bpy.data.objects)
        for l in 'lr':   # os braços partem do repouso
            for n in('upperarm','lowerarm','hand'):pb[n+'_'+l].matrix_basis=Matrix()
            for q in pb:
                if q.name.endswith('_'+l) and any(x in q.name for x in('index','middle','ring_','pinky','thumb')):q.matrix_basis=Matrix()
        bpy.context.view_layer.update();agarra(b.p,'l',G1,ex,tuple(h+T@Vector((.8,.25,-.35))));agarra(b.p,'r',G2,ex,tuple(h+T@Vector((-.8,.35,-.25))))
        for o in set(bpy.data.objects)-ob:bpy.data.objects.remove(o)
        M=Matrix.Translation(G1)@ex.to_track_quat('Z','Y').to_matrix().to_4x4();MEM['larga']=M
    else:
        u=(k-.5)*2;t1,q1,_=MEM['larga'].decompose();q2=Vector((-.95,-.3,0)).to_track_quat('Z','Y')@Quaternion((0,0,1),math.radians(25));w=u*u;M=Matrix.LocRotScale(t1.lerp(Vector((.25,-.55,.03)),w),q1.slerp(q2,min(1,u*1.2)),None)
    pb['pa'].matrix=M@arm.data.bones['pa'].matrix_local;bpy.context.view_layer.update()
mov=Movimentos(b,fecha,dict(parado=(parado,2.0),correr=(correr,.72),atacar=(atacar,1.0),cair=(cair,1.1)),segura)
zc=b.osso('head').head_local.z;zo=b.osso('eye_l').head_local;zs=b.osso('spine_03').head_local.z;zb=zs+.115
# ---------------- blusa de linho com colete de couro atacado à frente
bl_=item(b,'toigo_basic_tucked_t-shirt',obra('padeira_linho',90,0,'linho',9),1,.3);textura('toigo_basic_tucked_t-shirt.jpg','padeira_linho',1024,lambda x:.86+(x-np.median(x))*1.6)
P=pontos(bl_.data);N=normais(bl_.data);x,y,z=P.T;ax=np.abs(x);r=ruido_suave(P,45,2);man=sm(.17,.21,ax);P=P+N*(.007+.016*man*sm(.0,.05,z.max()-z)+.0035*np.sin(ax*160+r[:,0]*3)*man)[:,None]
bl_.data.vertices.foreach_set('co',P.astype(np.float32).ravel());W=b.le_pesos(bl_);tinge(bl_,(.80,.75,.64))
co=copia(bl_,'colete');Pc=pontos(co.data);x,y,z=Pc.T;ax=np.abs(x);dec=np.where(y<0,zb-.02-.055*np.clip(1-(ax/.10)**2,0,1),zb+.05);alca=np.minimum(np.minimum(ax-.080,.127-ax),zb+.22-z);corta_campo(co,np.maximum(np.minimum(z-dec,-alca),ax-.158));solda(co);maior_ilha(co);uniforme(co,.009,2);alisa(co,3);Pc=pontos(co.data)
W=difunde(b.pesos_do_corpo(Pc),arestas(co.data),6);co.data.vertices.foreach_set('co',(Pc+normais(co.data)*.006).astype(np.float32).ravel());m=co.modifiers.new('e','SOLIDIFY');m.thickness=.004;m.offset=1;co.modifiers.active=m;b.veste(co,W,.3,obra('0',58,0,'couro',7));aplica_=[m for m in co.modifiers if m.type!='ARMATURE'];aplica(co);W=b.le_pesos(co);uv_caixa(co,1);tinge(co,np.array((.20,.045,.025))*(1+.5*ruido_suave(pontos(co.data),30,2)[:,:1]));b.veste(co,W,.3,obra('0',58,0,'couro',7))
# atacador
tc=arvore(co);pts=[];z0,z1=zs-.12,zb-.085
def frente(x,z):h=tc.ray_cast(Vector((x,-.6,z)),Vector((0,1,0)));return np.array(h[0]) if h[0] else np.array((x,-.14,z))
la=[]
for s in(1,-1):
    pts=[]
    for k in range(8):
        zz=z0+(z1-z0)*k/7;xx=.021*s*(1 if k%2 else -1);p=frente(xx,zz);pts.append(p+np.array([0,-.004,0]))
    d=[];[d.extend([pts[i]+(pts[i+1]-pts[i])*t+np.array([0,-.004*math.sin(math.pi*t),0]) for t in(0,.25,.5,.75)]) for i in range(7)];la.append(tubo('atacador',d+[pts[-1]],.0026,6))
la=junta_pecas('atacador',la);tinge(la,(.75,.62,.40));b.veste(la,b.pesos_do_corpo(pontos(la.data)),.5,obra('0',80))
# ---------------- saia rodada, com dobras simuladas, e avental
sa=b.itens['toigo_long_full_skirt'];sa.modifiers.clear();subdiv(sa,1);P=pontos(sa.data);zt=P[:,2].max();zm=P[:,2].min();W=difunde(b.le_pesos(sa),arestas(sa.data),12);SG=dict(PAR);SG.update(sz=0,pz=0)
V=simula(b,sa,W,SG,preso=sm(zt-.10,zt-.05,P[:,2]),massa=.32,tens=15,dobra=1.6,quadros=46,entrada=20,folga=.006,auto=False);sa.data.vertices.foreach_set('co',V.astype(np.float32).ravel());z=P[:,2]
n=1024;v=1-np.arange(n)/(n-1.);zz=zm+v*(zt-zm);ba=np.zeros(n)
for a,c in((zm+.055,zm+.095),(zm+.115,zm+.124),(zm+.040,zm+.045)):ba=np.maximum(ba,(zz>a)&(zz<c))
im=np.where(ba[:,None,None]>0,(.88,.84,.74),(.10,.20,.86))*np.ones((1,1024,1));flor=(((np.arange(1024)[None]/1024*24)%1-.5)**2*9+((zz[:,None]-zm-.142)/.012)**2)<1;im=np.where(flor[...,None],(.88,.84,.74),im);textura(Image.fromarray((im*255).astype(np.uint8)),'padeira_saia_eq',1024)
ang=np.arctan2(P[:,0],-(P[:,1]-P[:,1].mean()));tinge(sa);por_uv(sa,np.stack([np.abs(ang)/np.pi*3,(z-zm)/(zt-zm)],1));b.veste(sa,W,.4,obra('padeira_saia_eq',92,0,'linho',5))
av=copia(sa,'avental');k=normais(av.data);av.data.vertices.foreach_set('co',(pontos(av.data)+k*.009).astype(np.float32).ravel());corta_campo(av,np.maximum(np.maximum(np.abs(ang)-.78,(zm+.17-z)*4),P[:,1]-P[:,1].mean()));av.modifiers.clear();uv_caixa(av,1);tinge(av,(.80,.77,.69));b.veste(av,pesos_perto(V,W,pontos(av.data)),.4,obra('0',92,0,'linho',6));engrossa(av,.003)
ci=copia(sa,'cinta');k=normais(ci.data);ci.data.vertices.foreach_set('co',(pontos(ci.data)+k*.012).astype(np.float32).ravel());corta_campo(ci,zt-.05-z);uv_caixa(ci,1);tinge(ci,(.80,.77,.69));b.veste(ci,pesos_perto(V,W,pontos(ci.data)),.5,obra('0',92,0,'linho',6));engrossa(ci,.005)
textura('toigo_ankle_boots_male.jpg','padeira_botas',1024);bo=item(b,'toigo_ankle_boots_male',obra('padeira_botas',55),1,.25)
# ---------------- cabelo e lenço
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
# trança que sai do lenço para o ombro
T=np.linspace(0,1,70);cen=np.stack([-.045-.050*T+0*T,yb-.035-.10*T+.02*np.sin(T*3)-.075*T**2,zc+.045-.30*T],1);FS=[]
for k in range(3):
    f=T*2*np.pi*5.5+k*2*np.pi/3;q=cen+np.stack([.014*np.sin(f),.007*np.sin(2*f),0*T],1)*(1-.35*T)[:,None];n=520;o=rng.normal(size=(n,3))*.0042;FS.append((q[None]*1+o[:,None]*(1-.3*T)[None,:,None])[:, ::3])
S=np.concatenate(FS);Wt=np.zeros((len(S),len(b.nomes)),np.float32);poe_fios(b,S,rng.uniform(.0005,.0007,len(S)),tons(len(S),base),'neck_01',so_perto=1);poe_fios(b,S[::12][:,::2],.0036,tons(len(S[::12]),base),'neck_01',so_longe=1)
B,c=sobrancelhas(b,pl,'eyebrow006',base*.6,1500);poe_fios(b,B,rng.uniform(.0001,.00014,len(B)),c,so_perto=1);poe_fios(b,B[::8][:,[0,2,4]],.0007,c[::8],so_longe=1);olhos(b)
# ---------------- pá de forno
L=1.72;ca=tubo('cabo',[(.0,.0012*math.sin(i*1.7),-.34+L*i/29) for i in range(30)],[.0165+.0008*math.sin(i*2.1) for i in range(30)],14,cima=(1,0,0));z0=L-.36;con=[]
for k in range(40):a=2*math.pi*k/40;x=.17*math.copysign(abs(math.cos(a))**.7,math.cos(a));zz=.24*math.copysign(abs(math.sin(a))**.8,math.sin(a));con.append((x*(1-.25*max(0,-zz/.24)),zz+z0+.22))
bm=bmesh.new();f=bm.faces.new([bm.verts.new((x,-.009,zz)) for x,zz in con]);r=bmesh.ops.extrude_face_region(bm,geom=[f]);[setattr(v,'co',v.co+Vector((0,.018,0))) for v in r['geom'] if isinstance(v,bmesh.types.BMVert)];me=bpy.data.meshes.new('lamina');bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();lm=bpy.data.objects.new('lamina',me);bpy.context.collection.objects.link(lm);bisela(lm,.005,3)
pa=junta_pecas('pa',[ca,lm]);P=pontos(pa.data);por_uv(pa,np.stack([P[:,0]*2.2+P[:,1],P[:,2]*.9],1));v=1+.35*ruido_suave(P*[1,1,.15],60,3)[:,0];far=sm(z0+.30,z0+.46,P[:,2]);tinge(pa,(np.array((.50,.29,.13))*v[:,None])*(1-.55*far[:,None]));move(pa,Matrix.Rotation(math.radians(65),4,'Z'));b.veste_osso(pa,'pa',.6,obra('0',62,0,'madeira',1))
acaba_pele(b,esc*.8,[bl_,sa,bo],[bl_,co,sa,le]);[acrescenta_ao(o,b.sombra_propria(o,[b.pele,co,sa,av],raios=10)) for o in(co,av,ci,le)]
_g=mov.grava;mov.grava=lambda:_g(('pa',));exporta(b,mov)
