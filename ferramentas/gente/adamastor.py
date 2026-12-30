"""Adamastor, o Rei do Mar: blocos de rocha verde-mar, coroa de coral, cabelo e barba de espuma e a vela da equipa a tiracolo.
Cada parte do corpo é um bloco grande preso a um só osso, para se ler de cima. O esqueleto e os golpes vêm de dados/ossos_adamastor.glb.
Uso: adamastor.py (faz o modelo das partidas e o _perto em MB_SAIDA) e depois andar.py adamastor, já com eles em realista/gente/."""
import bpy,os,math,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
AQUI=os.path.dirname(os.path.abspath(__file__));ORIG=AQUI+'/dados/ossos_adamastor.glb';SAI=os.environ.get('MB_SAIDA',AQUI+'/../../realista/gente')
if len(sys.argv)<2:   # um processo para cada modelo
    import subprocess
    sys.exit(max(subprocess.call([sys.executable,__file__,q]) for q in('leve','perto')))
LEVE=sys.argv[1]=='leve'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=ORIG,bone_heuristic='BLENDER')
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for o in [o for o in bpy.data.objects if o.type=='MESH']:bpy.data.objects.remove(o)
H={b.name:np.array(b.head_local) for b in arm.data.bones};T={b.name:np.array(b.tail_local) for b in arm.data.bones}
norm=lambda x:x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-9)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
import bmesh
def esfera(n):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=n,radius=1);D=norm(np.array([v.co[:] for v in bm.verts]));F=np.array([[v.index for v in f.verts] for f in bm.faces]);bm.free();return D,F
ESF={n:esfera(n) for n in(1,2,3,4,5)};DIR,FAC=ESF[5];kd=KDTree(len(DIR));[kd.insert(p,i) for i,p in enumerate(DIR)];kd.balance()
DE_5={n:np.array([kd.find(p)[1] for p in ESF[n][0]]) for n in ESF}   # os mesmos pontos na esfera mais fina
def normais_de(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);N=np.zeros_like(V);[np.add.at(N,F[:,k],n) for k in range(3)];return norm(N)
def ruido(P,f,sem):
    r=np.random.default_rng(sem);s=np.zeros(len(P))
    for k in range(10):
        d=norm(r.normal(size=3))*f*r.uniform(.6,2.2);s+=np.sin(P@d*6.28+r.random()*6.28)/(1+.12*k)
    return s/4
G={}   # material -> lista de peças
def junta(mat,V,F,cor,osso,eq=0.,br=0.,uv=None,esc=2.2,N=None):
    V=np.asarray(V,float);n=len(V);c=np.broadcast_to(np.asarray(cor,float),(n,3)).copy();W=osso if isinstance(osso,dict) else {osso:np.ones(n)}
    G.setdefault(mat,[]).append(dict(V=V,F=[tuple(f) for f in F],c=c,W=W,eq=np.broadcast_to(eq,(n,)).copy(),br=np.broadcast_to(br,(n,)).copy(),uv=uv,esc=esc,N=N))
PEDRA='obra-adamastor_pedra-82-0'
PAL=dict(cor=(.075,.17,.20),claro=(.22,.40,.42),escuro=(.012,.03,.045),mat='obra-adamastor_pedra-45-0')
def eixos(e,x=(1,0,0)):
    e=norm(np.array(e,float));u=np.array(x,float);u=norm(u-e*(u@e));return np.stack([u,np.cross(e,u),e],1)
def rocha(osso,c,r,R=None,sem=0,planos=15,duro=26,tinta=1.,musgo=0.):
    """bloco lascado: esfera cortada por planos ao acaso, com as arestas um pouco gastas"""
    g=np.random.default_rng(100+sem);n=norm(g.normal(size=(planos*6,3)));esc=[n[0]]
    for q in n[1:]:
        if len(esc)<planos and min(np.linalg.norm(q-e) for e in esc)>.62:esc.append(q)
    N=np.array(esc);h=g.uniform(.74,.95,len(N));k=np.maximum(DIR@N.T,1e-3)/h
    s=(k**duro).sum(1)**(1/duro);raio=1/np.maximum(s,.80);o=np.sort(k,1);ar=1-sm(0,.10,(o[:,-1]-o[:,-2])/o[:,-1])   # arestas entre dois planos
    P=DIR*raio[:,None];P*=(1+.020*ruido(P,1.3,sem)+.011*ruido(P,4,sem+9)+.006*np.abs(ruido(P,9,sem+5)))[:,None]
    R=np.eye(3) if R is None else R;V=P*np.asarray(r);V=V@R.T+np.asarray(c);Nn=norm((DIR/np.asarray(r))@R.T)
    f=ruido(V,2.2,7+sem);tom=(.92+.16*g.random())*tinta;cor=np.array(PAL['cor'])*tom*(1+.13*f)[:,None]
    a=ar*(.35+.35*sm(-.4,.5,f));cor=cor*(1-a[:,None])+np.array(PAL['claro'])*a[:,None]
    baixo=sm(.05,-.75,Nn[:,2])*.62;cor=cor*(1-baixo[:,None])+np.array(PAL['escuro'])*baixo[:,None]
    man=ruido(V,7,3);cor=cor*(1+.16*man+.10*ruido(V,17,4))[:,None]
    if musgo:
        m=sm(.62,.80,Nn[:,2]+.16*f+.16*man+.10*ruido(V,16,8))*musgo;cor=cor*(1-m[:,None])+np.array((.10,.17,.035))*(1+.25*f)[:,None]*m[:,None]
    t=max(r)
    if not LEVE:q=DE_5[5 if t>.12 else 4 if t>.07 else 3];junta(PAL['mat'],V[q],ESF[5 if t>.12 else 4 if t>.07 else 3][1],cor[q],osso);return
    # a versão leve: a mesma pedra com poucos triângulos, escolhidos ao longo das arestas, e cada face com a luz do seu plano
    b=5 if t>.12 else 4;q=DE_5[b];me=bpy.data.meshes.new('p');me.from_pydata(P[q].tolist(),[],ESF[b][1].tolist());ob=bpy.data.objects.new('p',me);bpy.context.collection.objects.link(ob)
    m=ob.modifiers.new('d','DECIMATE');m.ratio=(430 if t>.20 else 300 if t>.12 else 150 if t>.074 else 64)/len(ESF[b][1]);me2=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));me2.calc_loop_triangles()
    p=np.array([v.co[:] for v in me2.vertices]);F=np.array([x.vertices[:] for x in me2.loop_triangles]);bpy.data.objects.remove(ob);q=np.array([kd.find(Vector(norm(x)))[1] for x in p])
    pl=np.argmax(norm(p[F].mean(1))@N.T/h,1);NF=normais_de(V,FAC)[q];NP=norm((N/np.asarray(r))@R.T);par,inv=np.unique(np.c_[F.ravel(),np.repeat(pl,3)],axis=0,return_inverse=True);v=par[:,0]
    junta(PAL['mat'],(p*np.asarray(r)@R.T+np.asarray(c))[v],inv.reshape(-1,3),cor[q][v],osso,N=norm(NF[v]*.3+NP[par[:,1]]*.7))
def entre(a,b,t):return np.array(a)*(1-t)+np.array(b)*t
def tubo(mat,C,R,cor,osso,lados=9,achata=1.,cima=(0,1,0),eq=0.,br=0.,esc=6):
    C=np.asarray(C,float);n=len(C);R=np.broadcast_to(R,(n,))
    if LEVE:
        lados=min(lados,4 if n<30 else 5);q=np.unique(np.r_[np.arange(0,n,2),n-1]) if n>4 else np.arange(n);C=C[q];R=R[q];n=len(C);cor=np.asarray(cor,float);cor=cor[q] if cor.ndim==2 else cor
    t=norm(np.gradient(C,axis=0));u=norm(np.cross(t,np.array(cima)+1e-3));v=np.cross(t,u);a=np.linspace(0,2*math.pi,lados,endpoint=False)
    V=(C[:,None]+u[:,None]*(np.cos(a)[None,:,None]*R[:,None,None])+v[:,None]*(np.sin(a)[None,:,None]*R[:,None,None]*achata)).reshape(-1,3)
    F=[(i*lados+j,i*lados+(j+1)%lados,(i+1)*lados+(j+1)%lados,(i+1)*lados+j) for i in range(n-1) for j in range(lados)]+[tuple(range(lados))[::-1],tuple((n-1)*lados+j for j in range(lados))]
    c=np.asarray(cor,float);c=np.repeat(c,lados,0) if c.ndim==2 else c
    junta(mat,V,F,c,osso,eq,br,None,esc);return V
def curva(p0,p1,p2,k):t=np.linspace(0,1,k)[:,None];return (1-t)**2*np.array(p0)+2*t*(1-t)*np.array(p1)+t*t*np.array(p2)
# ------------------------------------------------ corpo
rocha('pelvis',(0,.02,.92),(.25,.20,.17),sem=1);rocha('spine_01',(0,.0,1.10),(.24,.21,.16),sem=2,tinta=.85)
rocha('spine_03',(0,.02,1.36),(.37,.29,.27),eixos((0,.25,1)),sem=3)
rocha('spine_03',(.15,-.17,1.38),(.18,.12,.16),sem=4);rocha('spine_03',(-.15,-.17,1.38),(.18,.12,.16),sem=5)
rocha('spine_03',(0,.17,1.52),(.27,.17,.17),sem=6)
for l,s in(('l',1),('r',-1)):
    d=0 if s>0 else 20;U,L_,M=H['upperarm_'+l],H['lowerarm_'+l],H['hand_'+l];ea=T['upperarm_'+l]-U;ef=T['lowerarm_'+l]-L_
    rocha('upperarm_'+l,U+np.array((s*.055,.0,.05)),(.205,.21,.18),eixos((s*.35,0,1)),sem=11+d)
    rocha('upperarm_'+l,entre(U,L_,.72),(.125,.125,.17),eixos(ea),sem=12+d,tinta=.9)
    rocha('lowerarm_'+l,entre(L_,M,.55),(.165,.155,.215),eixos(ef),sem=13+d);rocha('lowerarm_'+l,entre(L_,M,.02),(.115,.115,.11),sem=14+d,tinta=.85)
    eh=T['hand_'+l]-M;ce=M+norm(eh)*.09;Rh=eixos(eh,(s*.3,-.2,1));rocha('hand_'+l,ce,(.125,.15,.13),Rh,sem=15+d)
    for j in range(4):rocha('hand_'+l,ce+Rh@np.array((-.035,-.105+.07*j,.125)),(.052,.041,.07),Rh,sem=16+d+j,planos=11)
    rocha('hand_'+l,ce+Rh@np.array((.10,.07*s,.05)),(.05,.05,.075),Rh,sem=21+d,planos=11)
    A,B,C_=H['thigh_'+l],H['calf_'+l],H['foot_'+l]
    rocha('thigh_'+l,entre(A,B,.45)+np.array((s*.03,0,0)),(.165,.165,.25),eixos(B-A),sem=30+d);rocha('calf_'+l,entre(B,C_,.52),(.145,.15,.25),eixos(C_-B),sem=31+d);rocha('calf_'+l,B+np.array((0,-.05,0)),(.105,.10,.10),sem=32+d,tinta=1.05)
    rocha('foot_'+l,C_+np.array((s*.01,-.07,.035)),(.13,.20,.085),sem=33+d,planos=12)
gg=np.random.default_rng(77)
def lascas(osso,c,rr,n,tam,sem):
    for i in range(n):
        d=norm(gg.normal(size=3));t=tam*gg.uniform(.6,1.3);rocha(osso,np.array(c)+d*np.array(rr),(t,t*gg.uniform(.7,1),t*gg.uniform(.7,1.2)),eixos(gg.normal(size=3)),sem=sem+i,planos=10,tinta=gg.uniform(.75,1.05))
lascas('spine_01',(0,0,1.16),(.22,.19,.09),12,.075,200);lascas('spine_03',(0,.05,1.42),(.32,.24,.16),12,.085,220);lascas('pelvis',(0,.02,.88),(.20,.16,.10),8,.07,240)
for l,s in(('l',1),('r',-1)):
    d=0 if s>0 else 40;lascas('upperarm_'+l,H['upperarm_'+l]+np.array((s*.05,0,.03)),(.17,.17,.15),6,.07,260+d);lascas('lowerarm_'+l,H['lowerarm_'+l],(.09,.09,.09),5,.055,270+d);lascas('calf_'+l,H['calf_'+l],(.10,.10,.08),6,.055,280+d);lascas('foot_'+l,H['foot_'+l]+np.array((0,0,.04)),(.09,.10,.05),5,.055,290+d);lascas('thigh_'+l,H['thigh_'+l],(.11,.12,.08),4,.07,295+d)
# ------------------------------------------------ cabeça: grande, para a frente dos ombros
hc=np.array((0,-.17,1.70));rocha('head',hc,(.165,.175,.185),sem=41);rocha('head',hc+(0,-.115,-.105),(.125,.10,.085),sem=42)   # queixo
rocha('head',hc+(0,-.135,.060),(.165,.075,.048),eixos((0,-.35,1)),sem=43,planos=12,tinta=1.15)   # testa carregada
rocha('head',hc+(0,-.195,-.012),(.038,.050,.062),sem=44,planos=10,tinta=1.1)
for s in(1,-1):
    rocha('head',hc+(s*.105,-.10,-.045),(.062,.075,.05),sem=45+s,planos=10);D_,F_=ESF[2 if LEVE else 4];P=D_*np.array((.034,.022,.020))+hc+(s*.068,-.178,.012)
    junta('obra-0-30-0-brasa-3',P,F_,(.10,1.,.85),'head')
def barba(n,comp,cor,cor2,raio,larg=.13,mat='obra-0-78-0',achata=.8):
    g=np.random.default_rng(5)
    if LEVE:n=int(n*.62);raio*=1.35
    for i in range(n):
        u=(i+.5)/n*2-1;fila=i%3;p=hc+np.array((u*larg,-.150-.045*(1-u*u)+.018*fila,-.115-.015*fila+.05*u*u));c=comp*(1-.45*abs(u)**1.5)*g.uniform(.85,1.12);k=9
        raio_=raio*g.uniform(.55,1.15);p=p+g.normal(size=3)*.012;q=p+np.array((u*.06,-.10-.03*fila+.03*g.normal(),-.35*c));e=p+np.array((u*.10+g.normal()*.025,-.065+.02*g.normal(),-c));C=curva(p,q,e,k);t=np.linspace(0,1,k);C[:,0]+=.022*np.sin(t*g.uniform(5,11)+i*2)*t;tubo(mat,C,raio_*(np.sin(np.clip(t*.86+.14,0,1)*math.pi)**.6+.05),(np.array(cor)*(1-t)[:,None]+np.array(cor2)*t[:,None])*g.uniform(.7,1.15),'head',7,achata)
def pano(nome_osso,X0,X1,topo,meio,fundo,nx=34,ny=26,rasga=.10,ondas=5,mat='obra-adamastor_vela_eq-90-0-linho-5',pesos=None,sem=3,prega=.022):
    """vela presa nos ombros: três linhas-guia (topo, meio, fundo), cada uma f(u) -> ponto, u de -1 a 1"""
    r=np.random.default_rng(sem);dn=np.interp(np.linspace(0,1,nx),np.linspace(0,1,14),r.uniform(-1,1,14));V=[];U=[];tt=[]
    for i in range(ny):
        t=i/(ny-1)
        for j in range(nx):
            u=j/(nx-1)*2-1;a,b,c=map(np.array,(topo(u),meio(u),fundo(u)));t2=t*(1+rasga*dn[j]);p=(1-t2)**2*a+2*t2*(1-t2)*b+t2*t2*c;d=norm(p-np.array((0,.0,p[2])));p=p+d*prega*math.sin(u*ondas*math.pi)*(.25+t);V.append(p);U.append((X0+(X1-X0)*(u+1)/2,1-t*.97));tt.append(t)
    V=np.array(V);tt=np.array(tt);F=[(i*nx+j,i*nx+j+1,(i+1)*nx+j+1,(i+1)*nx+j) for i in range(ny-1) for j in range(nx-1)]
    junta(mat,V,F,np.ones(3),pesos(tt,V) if pesos else nome_osso,0,0,np.array(U))
desce=lambda t,V:{'spine_03':1-sm(.35,.95,t)*.75,'pelvis':sm(.35,.95,t)*.75}
FERRO='obra-0-58-60';MAD='obra-0-78-0'
def corda(C,r,osso,cor=(.36,.25,.13)):
    C=np.asarray(C);t=norm(np.gradient(C,axis=0));u=norm(np.cross(t,(0,.1,1.)));v=np.cross(t,u);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
    for k in range(3):f=L/r*.7+k*2.094;tubo(MAD,C+(u*np.cos(f)[:,None]+v*np.sin(f)[:,None])*r*.55,r*.62,np.array(cor),osso,6)
def anel(z,rx,ry,cy,n=90,a0=0,a1=2*math.pi,ond=.008):a=np.linspace(a0,a1,n);return np.stack([np.sin(a)*rx,cy-np.cos(a)*ry,z+ond*np.sin(a*5)],1)
# ------------------------------------------------ espuma, coral e vela
barba(60,.52,(.36,.62,.66),(.93,.97,.96),.024)
g_=np.random.default_rng(8)
MC=36 if LEVE else 56
for i in range(MC):
    a=(i/(MC-1)*2-1)*1.9;f=(i%3)*.7;p=hc+np.array((math.sin(a)*.14,.05+.10*math.cos(a),.10-.05*f));e=p+np.array((math.sin(a)*(.20+.05*f),.16+.12*math.cos(a),-.34-.10*f+.05*g_.normal()));C=curva(p,p+np.array((math.sin(a)*.12,.20,.07)),e,9);t=np.linspace(0,1,9);C[:,0]+=.02*np.sin(t*6+i);tubo(MAD,C,(.031 if LEVE else .024)*g_.uniform(.7,1.25)*(np.sin(np.clip(t*.86+.14,0,1)*math.pi)**.6+.05),np.array((.45,.70,.73))*(1-t)[:,None]+np.array((.93,.97,.96))*t[:,None],'head',9,.8)
def coral(osso,p,d,c,r,n,g_):
    d=norm(np.array(d,float));e=p+d*c;m=p+d*c*.5+g_.normal(size=3)*c*.10;C=curva(p,m,e,7);t=np.linspace(0,1,7);tubo(MAD,C,r*(1-.45*t),np.array((.80,.10,.035))*(1-t)[:,None]+np.array((1.,.42,.22))*t[:,None],osso,8)
    if n:
        for q in(-1,1):coral(osso,C[4],d+norm(np.cross(d,(0,1,.2)))*q*.75+g_.normal(size=3)*.12,c*.62,r*.62,n-1,g_)
for i in range(9):
    a=(i/8*2-1)*2.1;coral('head',hc+np.array((math.sin(a)*.135,-.03-.115*math.cos(a),.115)),(math.sin(a)*.6,-.45*math.cos(a),1),.15+.04*(i%2==0),.021,2,g_)
for s,l in((1,'l'),(-1,'r')):
    for i in range(5):coral('upperarm_'+l,H['upperarm_'+l]+np.array((s*(.05+.05*g_.normal()),.05*g_.normal(),.19)),(s*.5+.3*g_.normal(),.4*g_.normal(),1),.10,.018,1,g_)
pano('spine_03',-.30,.30,lambda u:(.30-.10*u,-.02+.0*u,1.66+.03*u),lambda u:(.10-.14*u,-.52,1.62+.02*u),lambda u:(-.18-.16*u,-.27,1.02+.12*u),nx=22,ondas=3,rasga=.05,prega=.012)
pano('spine_03',-.30,.30,lambda u:(.30+.10*u,.0,1.66+.03*u),lambda u:(.08+.16*u,.52,1.66),lambda u:(-.10+.26*u,.36,.62),nx=24,ondas=4,pesos=desce)
corda(anel(1.0,.265,.235,.015),.022,'pelvis')
# ------------------------------------------------ sombra própria, malha e saída
pecas=[(m,p) for m,l in G.items() for p in l];VV=np.concatenate([p['V'] for _,p in pecas]);FF=[];k=0
for _,p in pecas:FF+=[tuple(i+k for i in f) for f in p['F']];k+=len(p['V'])
tr=BVHTree.FromPolygons(VV.tolist(),FF);rg=np.random.default_rng(1);D=norm(rg.normal(size=(9,3)));fora=[];me=bpy.data.meshes.new('corpo');me.from_pydata(VV.tolist(),[],FF);me.polygons.foreach_set('use_smooth',np.ones(len(FF),bool));me.update();N=np.empty(len(VV)*3,np.float32);me.vertices.foreach_get('normal',N);N=N.reshape(-1,3).astype(float);k=0
for _,p in pecas:
    if p['N'] is not None:N[k:k+len(p['V'])]=p['N']
    k+=len(p['V'])
ao=np.ones(len(VV))
for i in range(len(VV)):
    n=Vector(N[i]);q=Vector(VV[i])+n*.004;c=0
    for d in D:
        h=tr.ray_cast(q,(Vector(d)*.95+n).normalized(),.22)
        if h[0] is not None:c+=1-h[3]/.22*.7
    ao[i]=1-c/9*.88
cor=np.concatenate([p['c'] for _,p in pecas]);a=me.color_attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[np.sqrt(cor.clip(0,1)),ao].astype(np.float32).ravel());me.color_attributes.active_color=a
uv=[]
for _,p in pecas:
    if p['uv'] is not None:uv.append(p['uv'])
    else:
        n=np.abs(N[len(np.concatenate(uv)) if uv else 0:][:len(p['V'])]);e=n.argmax(1);P=p['V'];uv.append(np.where((e==0)[:,None],P[:,[1,2]],np.where((e==1)[:,None],P[:,[0,2]],P[:,[0,1]]))*p['esc'])
uv=np.concatenate(uv);li=np.empty(len(me.loops),np.int32);me.loops.foreach_get('vertex_index',li)
for nome,x in(('UV',uv),('UV2',np.stack([np.concatenate([p['eq'] for _,p in pecas]),np.concatenate([p['br'] for _,p in pecas])],1))):me.uv_layers.new(name=nome).data.foreach_set('uv',x[li].astype(np.float32).ravel())
mats=list(G);[me.materials.append(bpy.data.materials.new(m)) for m in mats];me.polygons.foreach_set('material_index',np.concatenate([np.full(len(p['F']),mats.index(m),np.int32) for m,p in pecas]))
me.normals_split_custom_set_from_vertices(N.tolist());o=bpy.data.objects.new('corpo',me);bpy.context.collection.objects.link(o);k=0;vg={}
for _,p in pecas:
    n=len(p['V'])
    for b,w in p['W'].items():
        q=vg.setdefault(b,o.vertex_groups.get(b) or o.vertex_groups.new(name=b))
        if np.ptp(w)<1e-6:q.add(list(range(k,k+n)),float(w[0]),'REPLACE')
        else:[q.add([k+i],float(w[i]),'REPLACE') for i in range(n)]
    k+=n
o.parent=arm;m=o.modifiers.new('a','ARMATURE');m.object=arm;print('triângulos',sum(len(f)-2 for f in FF),mats)
bpy.ops.object.select_all(action='DESELECT');o.select_set(True);arm.select_set(True);bpy.context.view_layer.objects.active=arm
bpy.ops.export_scene.gltf(filepath=f'{SAI}/adamastor{"" if LEVE else "_perto"}.glb',use_selection=True,export_yup=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=False,export_rest_position_armature=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_image_format='NONE',export_tangents=False)
print('guardado',sys.argv[1])
