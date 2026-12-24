"""Pessoas do jogo: corpo, cabelo fio a fio, roupa com dobras, esqueleto e animações.

Cada pessoa tem um ficheiro próprio (craque.py, ...) que usa as funções daqui e acaba em exporta().
Saem dois modelos com o mesmo aspeto: <nome>_perto.glb (menu e cartas) e <nome>.glb (partidas).
Caminhos: MB_FIGURAS (ferramentas/figuras), MB_TRABALHO (rascunhos), MB_SAIDA (modelos prontos).
"""
import os,sys,math,time
FIG=os.environ.get('MB_FIGURAS','/home/user/amostra/ferr');TRAB=os.environ.get('MB_TRABALHO','/home/user/max/');SAIDA=os.environ.get('MB_SAIDA','/home/user/max/out/')
sys.path.insert(0,FIG)
exec(open(FIG+'/base_comum.py').read())   # bpy, numpy, humano, mat(), roda(), fecha(), agarra()...
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
os.makedirs(SAIDA,exist_ok=True)
LEVE=int(os.environ.get('MB_LEVE','24000'));T0=time.time();rng=np.random.default_rng(7)
def log(*a):print('::',round(time.time()-T0),*a,flush=True)
norm=lambda x:x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-9)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def pontos(me):a=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',a);return a.reshape(-1,3).astype(float)
def normais(me):me.update();return np.array([v.normal[:] for v in me.vertices])
def arestas(me):a=np.empty(len(me.edges)*2,np.int32);me.edges.foreach_get('vertices',a);return a.reshape(-1,2)
def solda(o,d=.0002):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=d);bm.to_mesh(o.data);bm.free()
def aplica(o):
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True)
    for m in list(o.modifiers):bpy.ops.object.modifier_apply(modifier=m.name)
def subdiv(o,n=1,borda='ALL'):
    solda(o);m=o.modifiers.new('ss','SUBSURF');m.levels=m.render_levels=n;m.boundary_smooth='PRESERVE_CORNERS' if borda!='ALL' else 'ALL';bpy.ops.object.modifier_move_to_index({'object':o},modifier='ss',index=0) if False else None;aplica(o)
def difunde(x,ed,n,k=.6):
    gr=np.bincount(ed.ravel(),minlength=len(x)).clip(1);x=np.asarray(x,float);plano=x.ndim==1
    if plano:x=x[:,None]
    gr=gr[:,None]
    for _ in range(n):
        s=np.zeros_like(x)
        for c in range(x.shape[1]):s[:,c]=np.bincount(ed[:,0],x[ed[:,1],c],len(x))+np.bincount(ed[:,1],x[ed[:,0],c],len(x))
        x=(1-k)*x+k*s/gr
    return x[:,0] if plano else x
def apaga_faces(o,fora):
    """fora: máscara por vértice; sai a face com todos os vértices marcados"""
    bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(fora[v.index] for v in f.verts)],context='FACES');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(o.data);bm.free()
def corta_campo(o,val):
    """corta a malha na linha onde val (um valor por vértice) passa por zero e deita fora o lado positivo"""
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=bm.faces);bm.verts.ensure_lookup_table();vl={v:float(val[v.index]) for v in bm.verts};novos=set()
    for e in list(bm.edges):
        a,b=e.verts;x,y=vl[a],vl[b]
        if x*y<0:_,v=bmesh.utils.edge_split(e,a,x/(x-y));vl[v]=0;novos.add(v)
    for q in list(bm.faces):
        vs=[v for v in q.verts if v in novos]
        if len(vs)==2:
            try:bmesh.utils.face_split(q,vs[0],vs[1])
            except Exception:pass
    bmesh.ops.delete(bm,geom=[q for q in bm.faces if sum(vl[v] for v in q.verts)>1e-9],context='FACES');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bmesh.ops.triangulate(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    for p in o.data.polygons:p.use_smooth=True
def maior_ilha(o,quantas=1):
    bm=bmesh.new();bm.from_mesh(o.data);vis=set();il=[]
    for v in bm.verts:
        if v in vis:continue
        p=[v];vis.add(v);l=[v]
        while p:
            for e in p.pop().link_edges:
                for y in e.verts:
                    if y not in vis:vis.add(y);p.append(y);l.append(y)
        il.append(l)
    il.sort(key=len);bmesh.ops.delete(bm,geom=[v for i in il[:-quantas] for v in i],context='VERTS');bm.to_mesh(o.data);bm.free()
def pesos_perto(P0,W0,P,n=3):
    k=KDTree(len(P0));[k.insert(p,i) for i,p in enumerate(P0)];k.balance();W=np.zeros((len(P),W0.shape[1]),np.float32)
    for i,p in enumerate(P):
        v=k.find_n(Vector(p),n);d=np.array([1/(x[2]+1e-5)**2 for x in v]);W[i]=(W0[[x[1] for x in v]]*(d/d.sum())[:,None]).sum(0)
    return W
def engrossa(o,e,lado=1):m=o.modifiers.new('e','SOLIDIFY');m.thickness=e;m.offset=lado;[o.modifiers.remove(q) for q in list(o.modifiers) if q.type=='ARMATURE'];aplica(o)
def arvore(o):return BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
def cor_vertice(o,c):
    a=o.data.color_attributes.get('Col') or o.data.color_attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.asarray(c,np.float32).ravel());o.data.color_attributes.active_color=a
def le_cor(o):a=np.empty(len(o.data.vertices)*4,np.float32);o.data.color_attributes['Col'].data.foreach_get('color',a);return a.reshape(-1,4)
def por_uv(o,uv,nome='UV'):
    ul=o.data.uv_layers.get(nome) or o.data.uv_layers.new(name=nome);i=np.empty(len(o.data.loops),np.int32);o.data.loops.foreach_get('vertex_index',i);ul.data.foreach_set('uv',np.asarray(uv,np.float32)[i].ravel())
def objeto(nome,V,F):
    me=bpy.data.meshes.new(nome);me.from_pydata(np.asarray(V).tolist(),[],[tuple(map(int,f)) for f in F]);o=bpy.data.objects.new(nome,me);bpy.context.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=True
    return o
class Boneco:
    """O corpo, o esqueleto e as peças já vestidas."""
    def __init__(s,nome,corpo,rosto,itens,tom=.1,olhos='brown',subdiv_pele=1):
        s.nome=nome;s.p=Pessoa(nome,corpo,rosto,itens,tom,olhos=olhos);s.arm=s.p.arm;s.pecas=[];s.fios=[]
        f0,u0,i0=s.p.corpo_completo
        s.base=humano.malha('corpo',s.p.V,f0,u0,i0,JT,WT,s.arm,0);solda(s.base)
        s.nomes=[b['name'] for b in rig['bones']]
        s.W0=s.le_pesos(s.base);s.t_base=arvore(s.base);s.f_base=[p.vertices[:] for p in s.base.data.polygons];s.v_base=pontos(s.base.data)
        s.pele=humano.malha('pele',s.p.V,f0,u0,i0,JT,WT,s.arm,0);s.pele.modifiers.clear();solda(s.pele)
        m=s.pele.modifiers.new('ss','SUBSURF');m.levels=subdiv_pele;aplica(s.pele)
        bpy.data.objects.remove(s.p.pele)
        s.itens=s.p.itens
        for k in('teeth_front','tongue01'):bpy.data.objects.remove(s.itens.pop(k))
        log('corpo',len(s.pele.data.vertices))
    def osso(s,n):return s.arm.data.bones[n]
    def le_pesos(s,o):
        W=np.zeros((len(o.data.vertices),len(s.nomes)),np.float32);mapa={g.index:s.nomes.index(g.name) for g in o.vertex_groups if g.name in s.nomes}
        for v in o.data.vertices:
            for g in v.groups:
                if g.group in mapa:W[v.index,mapa[g.group]]=g.weight
        return W/np.maximum(W.sum(1,keepdims=True),1e-6)
    def pesos_do_corpo(s,P,sem=()):
        """pesos de cada ponto a partir da pele mais próxima"""
        W=np.zeros((len(P),len(s.nomes)),np.float32)
        for i,q in enumerate(P):
            c,_,f,_=s.t_base.find_nearest(Vector(q));vs=list(s.f_base[f]);d=np.linalg.norm(s.v_base[vs]-np.array(c),axis=1)+1e-5;k=1/d**2;W[i]=(s.W0[vs]*(k/k.sum())[:,None]).sum(0)
        for de,para in sem:
            for n in de:W[:,s.nomes.index(para)]+=W[:,s.nomes.index(n)];W[:,s.nomes.index(n)]=0
        return W
    def grava_pesos(s,o,W):
        o.vertex_groups.clear();ix=np.argsort(-W,1)[:,:4];w=np.take_along_axis(W,ix,1);w/=w.sum(1,keepdims=True);g=[o.vertex_groups.new(name=n) for n in s.nomes]
        for i in range(len(W)):
            for k in range(ix.shape[1]):
                if w[i,k]>.004:g[ix[i,k]].add([i],float(w[i,k]),'REPLACE')
    def matrizes(s):
        bpy.context.view_layer.update();return np.array([np.array(s.arm.pose.bones[n].matrix@s.osso(n).matrix_local.inverted()) for n in s.nomes])
    def dobra(s,P,W,inverso=False,M=None):
        """leva pontos do repouso para a pose atual, ou ao contrário"""
        M=s.matrizes() if M is None else M;T=np.einsum('ij,jkl->ikl',W,M);T=np.linalg.inv(T) if inverso else T
        return np.einsum('ikl,il->ik',T,np.c_[P,np.ones(len(P))])[:,:3]
    def veste(s,o,W,longe=1.0,material=None):
        """junta uma peça ao boneco. longe: parte dos triângulos que fica na versão das partidas"""
        s.grava_pesos(o,W);o.parent=s.arm;o['longe']=float(longe)
        if material:poe(o,mat(material))
        for p in o.data.polygons:p.use_smooth=True
        s.pecas.append(o);return o
    def veste_osso(s,o,osso,longe=1.0,material=None):
        W=np.zeros((len(o.data.vertices),len(s.nomes)),np.float32);W[:,s.nomes.index(osso)]=1;return s.veste(o,W,longe,material)
    def esconde_pele(s,roupas,folga=.05,borda=.035):
        """apaga a pele que nunca se vê, para não furar a roupa quando ele se mexe"""
        P=pontos(s.pele.data);N=normais(s.pele.data);fora=np.zeros(len(P),bool)
        for r in roupas:
            t=arvore(r);bm=bmesh.new();bm.from_mesh(r.data);bd=[v.co.copy() for v in bm.verts if v.is_boundary];bm.free();k=KDTree(max(1,len(bd)));[k.insert(c,i) for i,c in enumerate(bd)];k.balance()
            for i in np.where(~fora)[0]:
                h=t.ray_cast(Vector(P[i])-Vector(N[i])*.003,Vector(N[i]),folga)
                if h[0] is not None and (not bd or k.find(Vector(P[i]))[2]>borda):fora[i]=1
        apaga_faces(s.pele,fora);log('pele escondida',int(fora.sum()),'de',len(P))
    def sombra_propria(s,o,outros,alcance=.10,raios=20,sem=3):
        """quanto céu vê cada vértice: escurece dobras, golas e bainhas"""
        P=pontos(o.data);N=normais(o.data);ts=[arvore(x) for x in outros];r=np.random.default_rng(sem);D=norm(r.normal(size=(raios,3)));s_=np.zeros(len(P))
        for i in range(len(P)):
            n=Vector(N[i]);q=Vector(P[i])+n*.0025;c=0
            for d in D:
                v=(Vector(d)+n).normalized()
                for t in ts:
                    h=t.ray_cast(q,v,alcance)
                    if h[0] is not None:c+=1-h[3]/alcance*.8;break
            s_[i]=c/raios
        return difunde(1-s_*.9,arestas(o.data),2)
# ------------------------------------------------ roupa
def uniforme(o,L,n=4):
    """triângulos todos do mesmo tamanho, para o pano cair por igual"""
    solda(o,.0004);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.triangulate(bm,faces=bm.faces)
    for it in range(n):
        g=[e for e in bm.edges if e.calc_length()>1.33*L]
        if g:bmesh.ops.subdivide_edges(bm,edges=g,cuts=1);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
        usado=set();mapa={}
        for e in sorted(bm.edges,key=lambda e:e.calc_length()):
            if e.calc_length()>.68*L:break
            a,b=e.verts
            if a.is_boundary!=b.is_boundary:
                if a.is_boundary:a,b=b,a
            elif a.is_boundary and not e.is_boundary:continue
            viz={x.other_vert(v) for v in(a,b) for x in v.link_edges}|{a,b}
            if viz&usado:continue
            usado|=viz
            if not b.is_boundary:b.co=(a.co+b.co)/2
            mapa[a]=b
        if mapa:bmesh.ops.weld_verts(bm,targetmap=mapa)
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bmesh.ops.beautify_fill(bm,faces=bm.faces,edges=[e for e in bm.edges if not e.is_boundary],method='ANGLE')
        for _ in range(3):
            nv={}
            for v in bm.verts:
                if v.is_boundary or not v.link_edges:continue
                m=sum((x.other_vert(v).co for x in v.link_edges),Vector())/len(v.link_edges)-v.co;N=v.normal;nv[v]=v.co+(m-N*m.dot(N))*.6
            for v,p in nv.items():v.co=p
            bm.normal_update()
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
def alisa(o,n,fac=.5,borda=False):
    bm=bmesh.new();bm.from_mesh(o.data)
    for _ in range(n):bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if borda or not v.is_boundary],factor=fac,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.to_mesh(o.data);bm.free()
def simula(b,o,W,g,preso=None,massa=.18,tens=14,dobra=1.4,quadros=52,entrada=24,folga=.003,corpos=(),auto=True):
    """deixa o pano cair sobre o corpo na pose g e devolve os vértices já no repouso, com as dobras"""
    s=bpy.context.scene;s.frame_start=1;s.frame_end=quadros;ad=b.arm.animation_data_create();ant=ad.action;ad.action=bpy.data.actions.new('sim')
    def chave(f):
        for q in b.arm.pose.bones:q.rotation_mode='QUATERNION';q.keyframe_insert('rotation_quaternion',frame=f);q.keyframe_insert('location',frame=f)
    b.mov.limpa();chave(1);b.mov.pose(lambda n,d=0:g.get(n,d));chave(entrada);col=bpy.data.collections.new('col')
    base=copia(b.base,'col_corpo');cs=[base]+[copia(x,'col_x') for x in corpos]
    for x in cs:
        if not any(m.type=='ARMATURE' for m in x.modifiers):m=x.modifiers.new('a','ARMATURE');m.object=b.arm
        x.modifiers.new('col','COLLISION');k=x.collision;k.thickness_outer=folga;k.thickness_inner=.02;k.cloth_friction=3;k.damping=.6;col.objects.link(x)
    n=copia(o,'sim');n.parent=None;n.modifiers.clear()
    b.grava_pesos(n,W)
    if preso is not None:
        g_=n.vertex_groups.new(name='pino')
        for i,v in enumerate(preso):
            if v>.001:g_.add([i],float(v),'REPLACE')
        a=n.modifiers.new('a','ARMATURE');a.object=b.arm
    m=n.modifiers.new('pano','CLOTH');k=m.settings;k.quality=6;k.mass=massa;k.tension_stiffness=k.compression_stiffness=tens;k.shear_stiffness=tens*.35;k.bending_stiffness=dobra;k.tension_damping=k.compression_damping=k.shear_damping=5;k.bending_damping=1;k.air_damping=1.5
    if preso is not None:k.vertex_group_mass='pino';k.pin_stiffness=1
    c_=m.collision_settings;c_.collision_quality=3;c_.distance_min=.0025;c_.use_self_collision=auto;c_.self_distance_min=.0015;c_.self_friction=2;c_.collection=col;m.point_cache.frame_start=1;m.point_cache.frame_end=quadros
    for f in range(1,quadros+1):s.frame_set(f)
    e=n.evaluated_get(bpy.context.evaluated_depsgraph_get());me=e.to_mesh();V=pontos(me);e.to_mesh_clear();M=b.matrizes()
    for x in cs+[n]:bpy.data.objects.remove(x)
    bpy.data.actions.remove(ad.action);ad.action=ant;b.mov.limpa();mx=np.abs(V-pontos(o.data)).max();log('pano',o.name,len(V),'desvio',round(float(mx),3));return b.dobra(V,W,True,M)
# ------------------------------------------------ cabelo
class Pelo:
    """Fios sobre a pele do boneco, em posição de repouso."""
    def __init__(s,b,zmin):
        me=b.pele.data;me.calc_loop_triangles();s.V=pontos(me);s.N=normais(me);s.T=np.array([t.vertices[:] for t in me.loop_triangles]);s.L=np.array([t.loops[:] for t in me.loop_triangles]);s.U=np.empty(len(me.loops)*2,np.float32);me.uv_layers[0].data.foreach_get('uv',s.U);s.U=s.U.reshape(-1,2)
        k=s.V[s.T][:,:,2].min(1)>zmin;s.T,s.L=s.T[k],s.L[k];s.bv=BVHTree.FromPolygons([Vector(p) for p in s.V],[t.tolist() for t in s.T]);s.b=b;s.kd=KDTree(len(s.V));[s.kd.insert(p,i) for i,p in enumerate(s.V)];s.kd.balance()
    def raizes(s,n,peso):
        t,tl=s.T,s.L;a=np.linalg.norm(np.cross(s.V[t[:,1]]-s.V[t[:,0]],s.V[t[:,2]]-s.V[t[:,0]]),axis=1)*peso(t,tl);i=rng.choice(len(t),n,p=a/a.sum());u=rng.random((n,2));f=u.sum(1)>1;u[f]=1-u[f];w=np.stack([1-u.sum(1),u[:,0],u[:,1]],1)[...,None]
        return (s.V[t[i]]*w).sum(1),norm((s.N[t[i]]*w).sum(1))
    def valor(s,x,P):return np.array([x[s.kd.find(Vector(q))[1]] for q in P])
    def cresce(s,p,n,comp,d0,d1,K=6,curva=1.4,afasta=(.0006,.0025)):
        P=[p-n*.0008]
        for k in range(1,K):
            t=k/(K-1);d=norm(d0*(1-t)**curva+d1*(1-(1-t)**curva));q=P[-1]+d*(comp/(K-1))[:,None]
            for i in range(len(q)):
                h=s.bv.find_nearest(Vector(q[i]),.03)
                if h[0] is not None:
                    dd=(Vector(q[i])-h[0]).dot(h[1]);m=afasta[0]+afasta[1]*t
                    if dd<m:q[i]+=np.array(h[1])*(m-dd)
            P.append(q)
        return np.stack(P,1)
    def enche(s,gp,G,n,peso,junta=(.15,.62),solto=.0011,rebelde=.035):
        """n fios entre as guias G, com madeixas"""
        K=G.shape[1];T=np.linspace(0,1,K);p,nn=s.raizes(n,peso);kd=KDTree(len(gp));[kd.insert(q,i) for i,q in enumerate(gp)];kd.balance();viz=np.array([[x[1] for x in kd.find_n(Vector(q),3)] for q in p]);w=rng.dirichlet((1.2,.7,.4),n)
        S=((G[viz]-G[viz][:,:,:1])*w[...,None,None]).sum(1)*rng.uniform(.72,1.12,n)[:,None,None]+p[:,None]-nn[:,None]*.0008
        A=G[viz[:,0]];S+=(A-S)*(T**1.3*rng.uniform(*junta,n)[:,None])[...,None]*np.minimum(1,.004/np.maximum(np.linalg.norm(gp[viz[:,0]]-p,axis=1),1e-6))[:,None,None]
        S+=rng.normal(size=(n,1,3))*(T**1.5)[None,:,None]*solto;return S+(rng.random(n)<rebelde)[:,None,None]*rng.normal(size=(n,1,3))*(T**1.2)[None,:,None]*solto*3.6
def ruido_suave(P,esc_,sem):
    r=np.random.default_rng(sem);s=np.zeros((len(P),3))
    for k in range(6):s+=np.sin(P@(r.normal(size=(3,3))*esc_).T+r.random(3)*6.28)
    return s/6
def tons(n,base,var=.28,claros=.12,k=1.7):return np.array(base)*rng.lognormal(0,var,n)[:,None]*np.where(rng.random((n,1))<claros,k,1)
def fita(nome,P,larg,cor,brilho=1.0):
    """fios -> fitas viradas para a câmara pelo sombreador fio.gdshader.
    A normal guarda a direção do fio; UV = (lado, ao longo); UV2 = (largura em mm, brilho); cor vezes 4."""
    n,K=P.shape[:2];T=norm(np.gradient(P,axis=1));V=np.repeat(P.reshape(-1,3),2,0);b=(np.arange(n)[:,None,None]*K*2+np.arange(K-1)[None,:,None]*2+np.array([0,1,2,2,1,3])[None,None]).reshape(-1,3)
    me=bpy.data.meshes.new(nome);me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype(np.float32).ravel());me.loops.add(b.size);me.loops.foreach_set('vertex_index',b.astype(np.int32).ravel());me.polygons.add(len(b));me.polygons.foreach_set('loop_start',np.arange(0,b.size,3,dtype=np.int32));me.polygons.foreach_set('loop_total',np.full(len(b),3,np.int32));me.update(calc_edges=True)
    o=bpy.data.objects.new(nome,me);bpy.context.collection.objects.link(o)
    larg=np.broadcast_to(np.asarray(larg,float),(n,));por_uv(o,np.stack([np.tile([0.,1.],n*K),np.tile(np.repeat(np.linspace(0,1,K),2),n)],1));por_uv(o,np.stack([np.repeat(larg*1000,K*2),np.full(len(V),brilho)],1),'UV2')
    cor_vertice(o,np.c_[np.repeat((np.asarray(cor)*4).clip(0,1),K*2,0),np.ones(len(V))]);tn=np.repeat(T.reshape(-1,3),2,0);me.polygons.foreach_set('use_smooth',np.ones(len(b),bool));me.normals_split_custom_set_from_vertices(tn.tolist());return o
def olhos(b,olhar=(0,-1,-.02),nph=40,na=22):
    """dois globos com a córnea saliente; UV em volta da pupila, cor R = sombra das pálpebras"""
    O=pontos(b.itens['low-poly'].data);V=[];U=[];F=[];C=[]
    for l in(1,-1):
        P=O[O[:,0]*l>0];x=np.linalg.lstsq(np.c_[2*P,np.ones(len(P))],(P**2).sum(1),rcond=None)[0];ce=x[:3];r=math.sqrt(x[3]+(ce**2).sum());gz=norm(np.array(olhar,float)+[.03*l,0,0]);dx=norm(np.cross(gz,[0,0,1]));dy=np.cross(dx,gz);i0=len(V);th=np.concatenate([np.linspace(0,.62,na//2),np.linspace(.66,1.8,na-na//2)])
        for a in th:
            for j in range(nph):
                f=2*math.pi*j/nph;v=ce+r*(1+.055*math.exp(-(a/.40)**4))*(gz*math.cos(a)+(dx*math.cos(f)+dy*math.sin(f))*math.sin(a));q=math.sin(a)/math.sin(.49) if a<1.4 else 3+a;V.append(v);U.append((.5+q*math.cos(f)*.1,.5+q*math.sin(f)*.1));al=v[2]-ce[2];C.append(((1-.7*float(sm(.0005,.0065,al)))*(1-.4*float(sm(.002,.007,-al))),0,0,1))
        F+=[(i0+i*nph+j,i0+(i+1)*nph+j,i0+(i+1)*nph+(j+1)%nph,i0+i*nph+(j+1)%nph) for i in range(len(th)-1) for j in range(nph)]
    o=objeto('olhos',V,F);bm=bmesh.new();bm.from_mesh(o.data)
    c=sum((v.co for v in bm.verts if v.co.x>0),Vector())/(len(bm.verts)/2)
    if bm.faces[:][5].normal.dot(bm.faces[:][5].calc_center_median()-c)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.to_mesh(o.data);bm.free();por_uv(o,U);cor_vertice(o,C);b.veste_osso(o,'head',.35,'olho')
    e=b.itens['eyelashes01'];e.modifiers.clear();b.veste_osso(e,'head',1,'pestana');bpy.data.objects.remove(b.itens['low-poly']);return o
def sobrancelhas(b,pl,item,base,n=2200,comp=(.0045,.0085),K=5):
    """pelos onde o desenho original tem sobrancelha"""
    ob=b.itens[item];tx=np.asarray(Image.open(A+'textures/'+ob['tex']).convert('RGBA'),np.float32)[...,3]/255;ms=ob.data;ms.calc_loop_triangles();u0=ms.uv_layers[0].data;PT=[]
    for t in ms.loop_triangles:
        q=np.array([ms.vertices[i].co[:] for i in t.vertices]);u=np.array([u0[l].uv[:] for l in t.loops]);m=int(np.linalg.norm(np.cross(q[1]-q[0],q[2]-q[0]))/2*5e7)
        if m<1:continue
        r=rng.random((m,2));f=r.sum(1)>1;r[f]=1-r[f];w=np.stack([1-r.sum(1),r[:,0],r[:,1]],1);uv=w@u;al=tx[((1-uv[:,1])*(tx.shape[0]-1)).astype(int)%tx.shape[0],(uv[:,0]*(tx.shape[1]-1)).astype(int)%tx.shape[1]];PT.append((w@q)[rng.random(m)<al*.9])
    S=np.concatenate(PT);S=S[rng.choice(len(S),min(n,len(S)),False)];H=[pl.bv.find_nearest(Vector(p)) for p in S];S=np.array([h[0][:] for h in H]);N=np.array([h[1][:] for h in H]);sx=np.sign(S[:,0]);k=sm(.012,.05,np.abs(S[:,0]))
    d=np.stack([sx*(.35+.75*k),0*k,.95-1.05*k],1)+rng.normal(size=(len(S),3))*.16;d-=N*(d*N).sum(1,keepdims=True);d=norm(d);L=rng.uniform(*comp,len(S))*(1-.3*k);t=np.linspace(0,1,K)[None,:,None];bpy.data.objects.remove(ob)
    return S[:,None]-N[:,None]*.0004+d[:,None]*L[:,None,None]*t+N[:,None]*(.0012*np.sin(t*2.4))+np.array([0,0,-1])*(t**2)*.0012*k[:,None,None],np.array(base)*rng.lognormal(0,.2,len(S))[:,None]
# ------------------------------------------------ texturas e materiais
def relevo(im,cam,f=.045,fino=1.0,largo=8,tam=None):
    c=im.convert('L');h=np.asarray(c.filter(ImageFilter.GaussianBlur(fino)),np.float32)-np.asarray(c.filter(ImageFilter.GaussianBlur(largo)),np.float32);gx=(np.roll(h,-1,1)-np.roll(h,1,1))*f;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*f;n=np.stack([-gx,gy,np.ones_like(gx)],2);n/=np.linalg.norm(n,axis=2,keepdims=True);n=Image.fromarray(((n*.5+.5)*255).astype(np.uint8));(n.resize((tam,tam),Image.LANCZOS) if tam else n).save(cam,quality=92)
def textura(item_ou_im,nome,tam=1024,muda=None,f=.045):
    """grava <nome>.jpg e <nome>_n.jpg. muda: função sobre os valores de 0 a 1"""
    im=item_ou_im if isinstance(item_ou_im,Image.Image) else Image.open(A+'textures/'+item_ou_im).convert('RGB')
    if muda:im=Image.fromarray((muda(np.asarray(im,np.float32)/255).clip(0,1)*255).astype(np.uint8))
    relevo(im,f'{SAIDA}/{nome}_n.jpg',f,tam=tam);im.resize((tam,tam),Image.LANCZOS).save(f'{SAIDA}/{nome}.jpg',quality=90)
def pele_tex(nome,tom,idade='young',sexo='male',cor=1.05,tinta=(1,.965,.95),f=.035):
    ab=lambda n:np.asarray(Image.open(f'{A}textures/skin_{idade}_{n}_{sexo}.jpg').convert('RGB').resize((4096,4096),Image.LANCZOS),np.float32)/255
    x=ab('caucasian')*(1-tom)+ab('african')*tom;g=x.mean(2,keepdims=True);x=(g+(x-g)*cor)*np.array(tinta,np.float32);im=Image.fromarray((x.clip(0,1)*255).astype(np.uint8));relevo(im,f'{SAIDA}/{nome}_pele_n.jpg',f,1.2,9,2048);im.resize((2048,2048),Image.LANCZOS).save(f'{SAIDA}/{nome}_pele.jpg',quality=92)
def obra(tex='0',rug=80,metal=0,fio='',escala=0):return f'obra-{tex}-{rug}-{metal}'+(f'-{fio}-{escala}' if fio else '')
def tinge(o,cor=(1,1,1),equipa=0.,brilho=0.,ao=None):
    """cor por vértice (linear), parte com a cor da equipa e brilho; cada um pode ser um valor ou um vetor"""
    if not o.data.uv_layers:o.data.uv_layers.new(name='UV')   # a UV tem de ser a primeira camada: é essa a ordem no .glb
    n=len(o.data.vertices);c=np.broadcast_to(np.asarray(cor,float),(n,3));a=np.ones(n) if ao is None else ao;cor_vertice(o,np.c_[np.sqrt(c.clip(0,1)),a]);por_uv(o,np.stack([np.broadcast_to(equipa,(n,)),np.broadcast_to(brilho,(n,))],1),'UV2')
def acrescenta_ao(o,ao):c=le_cor(o);c[:,3]*=ao;cor_vertice(o,c)
def uv_caixa(o,k=1.0):
    P=pontos(o.data);N=np.abs(normais(o.data));e=N.argmax(1);uv=np.where((e==0)[:,None],P[:,[1,2]],np.where((e==1)[:,None],P[:,[0,2]],P[:,[0,1]]))*k
    if o.data.uv_layers and o.data.uv_layers[0].name!='UV':o.data.uv_layers[0].name='UV'
    por_uv(o,uv)
# ------------------------------------------------ peças feitas à mão
def torno(nome,perfil,n=24,eixo='z',fecha_=True):
    """perfil: [(raio, altura), ...] rodado à volta do eixo"""
    V=[];F=[]
    for r,h in perfil:
        for k in range(n):a=2*math.pi*k/n;V.append((r*math.cos(a),r*math.sin(a),h))
    for i in range(len(perfil)-1):
        for k in range(n):F.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    V=np.array(V,float)
    if eixo=='y':V=V[:,[0,2,1]]*[1,-1,1]
    o=objeto(nome,V,F);solda(o,1e-5);arruma_normais(o);return o
def arruma_normais(o):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
    for p in o.data.polygons:p.use_smooth=True
def tubo(nome,P,raios,n=10,achata=1.0,cima=(0,0,1)):
    P=np.asarray(P,float);T=norm(np.gradient(P,axis=0));R=np.broadcast_to(raios,(len(P),));V=[];F=[]
    for i,(p,t) in enumerate(zip(P,T)):
        u=np.cross(t,cima);u=np.array([1.,0,0]) if np.linalg.norm(u)<.05 else norm(u);v=np.cross(u,t)
        for k in range(n):a=2*math.pi*k/n;V.append(p+R[i]*(u*math.cos(a)*achata+v*math.sin(a)))
    for i in range(len(P)-1):
        for k in range(n):F.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    F.append(tuple(range(n))[::-1]);F.append(tuple(range((len(P)-1)*n,len(P)*n)));o=objeto(nome,V,F);arruma_normais(o);return o
def bisela(o,l,seg=2,ang=30):
    m=o.modifiers.new('b','BEVEL');m.width=l;m.segments=seg;m.limit_method='ANGLE';m.angle_limit=math.radians(ang);aplica(o)
    for p in o.data.polygons:p.use_smooth=True
def caixa(nome,t,c=(0,0,0),bis=.004):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=nome;o.data.transform(Matrix.Diagonal((*t,1)));o.data.transform(Matrix.Translation(c))
    if bis:bisela(o,bis)
    return o
def move(o,M):o.data.transform(M);o.data.update();return o
def junta_pecas(nome,l):
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in l];bpy.context.view_layer.objects.active=l[0]
    if len(l)>1:bpy.ops.object.join()
    o=bpy.context.object;o.name=nome;return o
def palma(b,l):
    """referencial da mão em repouso: dedos, polegar, palma"""
    s=1 if l=='l' else -1;q=lambda n:b.osso(n+'_'+l).head_local.copy();h=q('hand');F0=((q('index_01')+q('pinky_01'))/2-h).normalized();K0=q('index_01')-q('pinky_01');K0=(K0-K0.dot(F0)*F0).normalized();N0=F0.cross(K0)
    if N0.dot(Vector((-.5*s,0,-.7)))<0:N0=-N0
    return h,F0,K0,N0
def na_mao(b,l,o,material=None,longe=1.0,vira=0,sobe=0.):
    """objeto feito com o punho na origem e a apontar para +z: fica preso na mão, a sair do lado do polegar. +y fica virado para os dedos"""
    h,F0,K0,N0=palma(b,l);R=Matrix((K0.cross(F0)*-1,F0,K0)).transposed()
    if R.determinant()<0:R=Matrix((K0.cross(F0),F0,K0)).transposed()
    move(o,(Matrix.Translation(h+F0*.082+N0*.03+K0*sobe))@R.to_4x4()@Matrix.Rotation(math.radians(vira),4,'Z'));return b.veste_osso(o,'hand_'+l,longe,material)
# ------------------------------------------------ roupa do MakeHuman
def item(b,nome,material,sub=1,longe=.3,suaviza=0,pes=None):
    o=b.itens[nome];o.modifiers.clear();solda(o,.0001)
    if sub:subdiv(o,sub)
    W=b.le_pesos(o)
    if suaviza:W=difunde(W,arestas(o.data),suaviza)
    if pes:pes(W,pontos(o.data))
    tinge(o);return b.veste(o,W,longe,material)
def cabelo_zona(b,nome,zmin=1.5,alcance=.03,suave=5,apaga=True):
    t=arvore(b.itens[nome]);P=pontos(b.pele.data);N=normais(b.pele.data);e=np.zeros(len(P))
    for i in np.where(P[:,2]>zmin)[0]:
        if t.ray_cast(Vector(P[i])-Vector(N[i])*.004,Vector(N[i]),alcance)[0] is not None:e[i]=1
    if apaga:bpy.data.objects.remove(b.itens.pop(nome))
    return difunde(e,arestas(b.pele.data),suave)
def poe_fios(b,P,l,c,osso='head',brilho=1.0,W=None,**k):
    if W is None:o=b.veste_osso(fita('fio',P,l,c,brilho),osso,1,'fio')
    else:o=fita('fio',P,l,c,brilho);b.veste(o,np.repeat(W,P.shape[1]*2,0),1,'fio')
    for a,v in k.items():o[a]=v
    return o
def acaba_pele(b,esc,roupas,tapa=None,longe=.14,cara=True,tira=None):
    """esconde o que a roupa cobre, calcula as sombras próprias e pinta as zonas da pele"""
    P0=pontos(b.pele.data);k=KDTree(len(P0));[k.insert(p,i) for i,p in enumerate(P0)];k.balance();b.esconde_pele(roupas)
    if tira is not None:apaga_faces(b.pele,tira(pontos(b.pele.data)))
    P=pontos(b.pele.data);esc=np.array([esc[k.find(Vector(p))[1]] for p in P]);tapa=[b.pele]+(tapa if tapa is not None else roupas);zo=b.osso('eye_l').head_local.z
    ao=b.sombra_propria(b.pele,tapa);cor_vertice(b.pele,np.stack([esc,sm(zo-.15,zo-.13,P[:,2]) if cara else 0*esc,sm(.045,0,np.abs(P[:,0]))*sm(zo-.05,zo-.01,P[:,2]),ao],1));b.veste(b.pele,b.le_pesos(b.pele),longe,'pele')
    for o in roupas:acrescenta_ao(o,b.sombra_propria(o,tapa,raios=12))
    log('sombras')
# ------------------------------------------------ saída
def simplifica(o,k):
    if k>=.999:return
    aplica(o);cheio=copia(o,'cheio');m=o.modifiers.new('d','DECIMATE');m.ratio=k;m.use_collapse_triangulate=True;aplica(o)
    d=o.modifiers.new('n','DATA_TRANSFER');d.object=cheio;d.use_loop_data=True;d.data_types_loops={'CUSTOM_NORMAL'};d.loop_mapping='POLYINTERP_NEAREST';aplica(o);bpy.data.objects.remove(cheio)   # as dobras finas ficam na luz
def exporta(b,mov,nome=None):
    """um .glb detalhado e um leve, ambos com o mesmo esqueleto e as mesmas animações"""
    nome=nome or b.nome;mov.grava();bpy.context.scene.frame_set(0);b.arm.data.pose_position='REST';bpy.context.view_layer.update()
    for x in list(b.arm.children):
        if x not in b.pecas:bpy.data.objects.remove(x)
    for sufixo in('_perto',''):
        tri=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons);teto=min(1,LEVE/max(1,sum(tri(o)*o['longe'] for o in b.pecas if not o.get('so_perto') and not o.get('so_longe'))))   # as partidas têm um limite por figura
        juntos=[];unicos={};nomes_={}
        for o in b.pecas:
            if (sufixo and o.get('so_longe')) or (not sufixo and o.get('so_perto')):continue
            c=copia(o,'t_'+o.name);c.modifiers.clear()
            if not sufixo:simplifica(c,1 if o.get('so_longe') else o['longe']*teto)
            n=c.data.materials[0].name.split('.')[0]   # um só material por nome; ao longe os metais e os lisos não se distinguem
            if not sufixo and n.startswith('obra-0-') and 'brasa' not in n:n='obra-0-36-90' if int(n.split('-')[3])>50 else 'obra-0-78-0'
            unicos[n]=unicos.get(n) or c.data.materials[0];c.data.materials[0]=unicos[n];nomes_[unicos[n]]=n;juntos.append(c)
        for m in nomes_:m.name='t_'+m.name
        for m,n in nomes_.items():
            if n in bpy.data.materials:bpy.data.materials[n].name='x_'+n
            m.name=n
        grupos={}
        for c in juntos:grupos.setdefault('fios' if c.data.materials[0].name.startswith('fio') else 'corpo',[]).append(c)
        fora=[]
        for g,l in grupos.items():
            for c in l:
                if not c.data.uv_layers:c.data.uv_layers.new(name='UV')
                c.data.uv_layers[0].name='UV'
                for u in list(c.data.uv_layers)[2:]:c.data.uv_layers.remove(u)
                if len(c.data.uv_layers)<2:c.data.uv_layers.new(name='UV2')
                c.data.uv_layers[1].name='UV2'
                if 'Col' not in c.data.color_attributes:cor_vertice(c,np.ones((len(c.data.vertices),4)))
                for a in [a.name for a in c.data.color_attributes if a.name!='Col']:c.data.color_attributes.remove(c.data.color_attributes[a])
            bpy.ops.object.select_all(action='DESELECT');[c.select_set(True) for c in l];bpy.context.view_layer.objects.active=l[0]
            if len(l)>1:bpy.ops.object.join()
            o=bpy.context.object;o.name=o.data.name=g+sufixo;o.parent=b.arm;m=o.modifiers.new('arm','ARMATURE');m.object=b.arm;fora.append(o);log(nome+sufixo,g,'triângulos',sum(len(p.vertices)-2 for p in o.data.polygons),'materiais',[m.name for m in o.data.materials])
        b.arm.data.pose_position='POSE';bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in fora+[b.arm]];bpy.context.view_layer.objects.active=b.arm
        bpy.ops.export_scene.gltf(filepath=f'{SAIDA}/{nome}{sufixo}.glb',use_selection=True,export_yup=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=False,export_rest_position_armature=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_image_format='NONE',export_tangents=False)
        b.arm.data.pose_position='REST'
        for o in fora:bpy.data.objects.remove(o)
    log('guardado',nome)
