"""Figuras sem corpo humano (Galo, Sardinhas, Caravela, Elétrico, Pastel). Correr depois de gente.py: exec(open('coisas.py').read())."""
class Coisa(Boneco):
    """ossos: nome -> (pai, início, fim). Eixos: -y é a frente, z é para cima, x é o lado esquerdo da figura."""
    def __init__(s,nome,ossos):
        s.nome=nome;s.pecas=[];s.fios=[];s.itens={};a=bpy.data.armatures.new(nome);s.arm=bpy.data.objects.new('Esqueleto',a);bpy.context.collection.objects.link(s.arm);bpy.context.view_layer.objects.active=s.arm;s.arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
        for n,(pai,h,t) in ossos.items():
            e=a.edit_bones.new(n);e.head=h;e.tail=t
            if pai:e.parent=a.edit_bones[pai]
        bpy.ops.object.mode_set(mode='OBJECT');s.nomes=list(ossos);s.seg=np.array([[ossos[n][1],ossos[n][2]] for n in ossos],float)
    def pesos_ossos(s,P,so=None,dur=4,raio=None):
        """cada ponto segue os ossos mais próximos"""
        P=np.asarray(P,float);D=np.full((len(P),len(s.nomes)),9e9)
        for i,n in enumerate(s.nomes):
            if so and n not in so:continue
            a,b_=s.seg[i];d=b_-a;t=np.clip((P-a)@d/(d@d),0,1);D[:,i]=np.linalg.norm(P-(a+t[:,None]*d),axis=1)/((raio or {}).get(n,1))
        W=1/(D+.01)**dur;return (W/W.sum(1,keepdims=True)).astype(np.float32)
class Passos:
    """anim: nome -> (função do tempo que dá {osso: (rx, ry, rz, dx, dy, dz, escala)}, duração), em graus e metros"""
    def __init__(s,b,anim,fps=30):s.b=b;s.anim=anim;s.fps=fps;bpy.context.scene.render.fps=fps;b.mov=s
    def grava(s):
        from mathutils import Euler
        ad=s.b.arm.animation_data_create();ac={};pb=s.b.arm.pose.bones
        for q in pb:q.rotation_mode='QUATERNION'
        for n,(f,dur) in s.anim.items():
            A=bpy.data.actions.new(n);ad.action=A;qd=round(dur*s.fps);ant={}
            for i in range(qd+1):
                t=dur*i/qd;d=f(t)
                for q in pb:
                    v=tuple(d.get(q.name,()))+(0,)*7;v=v[:6]+((d[q.name][6],) if len(d.get(q.name,()))>6 else (1,));L=s.b.osso(q.name).matrix_local;R=Euler([math.radians(x) for x in v[:3]]).to_matrix().to_4x4();h=s.b.osso(q.name).head_local
                    M=L.inverted()@Matrix.Translation(Vector(v[3:6])+h)@R@Matrix.Translation(-h)@L;q.location=M.to_translation();w=M.to_quaternion()
                    if q.name in ant and w.dot(ant[q.name])<0:w=-w
                    ant[q.name]=w.copy();q.rotation_quaternion=w;q.scale=(v[6],)*3
                    for c in('rotation_quaternion','location','scale'):q.keyframe_insert(c,frame=t*s.fps)
            ac[n]=A
        ad.action=ac['parado'];return ac
def massa(nome,bolas,voxel=.012,liso=8):
    """junta esferoides (centro, raios, rotação x) numa só superfície lisa"""
    l=[]
    for c,r,*g in bolas:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=18,radius=1);o=bpy.context.object;move(o,Matrix.Translation(Vector(c))@Matrix.Rotation(math.radians(g[0] if g else 0),4,'X')@Matrix.Diagonal((*r,1)));l.append(o)
    o=junta_pecas(nome,l);m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=voxel;aplica(o);alisa(o,liso,.6)
    for p in o.data.polygons:p.use_smooth=True
    return o
class Pele(Pelo):
    """Raízes sobre qualquer objeto"""
    def __init__(s,b,o):
        me=o.data;me.calc_loop_triangles();s.V=pontos(me);s.N=normais(me);s.T=np.array([t.vertices[:] for t in me.loop_triangles]);s.L=s.T;s.bv=arvore(o);s.b=b;s.kd=KDTree(len(s.V));[s.kd.insert(p,i) for i,p in enumerate(s.V)];s.kd.balance()
def penas(nome,P,D,N,L,W,cor,K=6,curva=.12,concava=.18,ponta=1.0,raiz=.25,cor2=None,muda=.6):
    """penas de verdade: três pontos por fila, com a haste a meio. D direção, N para fora; curva: quanto a ponta dobra contra N"""
    n=len(P);t=np.linspace(0,1,K);D=norm(D);N=norm(N-D*(N*D).sum(1,keepdims=True));S=np.cross(D,N);L=np.broadcast_to(L,(n,));W=np.broadcast_to(W,(n,));curva=np.broadcast_to(curva,(n,));V=np.zeros((n,K,3,3))
    lw=np.minimum(1,(raiz+(1-raiz)*(t/.35)**.8))*np.sqrt(np.clip(1-((t-.45)/.55).clip(0)**(2.2*ponta),.004,1))
    for i in range(K):
        c=P+D*(L*t[i]*(1-.3*np.abs(curva)*t[i]))[:,None]-N*(L*curva*t[i]**2)[:,None]
        for j,s_ in enumerate((-1,0,1)):V[:,i,j]=c+S*(s_*W*.5*lw[i])[:,None]+N*(W*concava*(1-abs(s_))*lw[i])[:,None]
    V=V.reshape(-1,3);f=np.array([(i*3+j,i*3+j+1,i*3+j+4,i*3+j+3) for i in range(K-1) for j in(0,1)]);F=(np.arange(n)[:,None,None]*K*3+f[None]).reshape(-1,4)
    me=bpy.data.meshes.new(nome);me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype(np.float32).ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.astype(np.int32).ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,4,dtype=np.int32));me.polygons.foreach_set('loop_total',np.full(len(F),4,np.int32));me.polygons.foreach_set('use_smooth',np.ones(len(F),bool));me.update(calc_edges=True);o=bpy.data.objects.new(nome,me);bpy.context.collection.objects.link(o)
    por_uv(o,np.stack([np.tile([0,.5,1.],n*K),np.tile(np.repeat(t,3),n)],1));c=np.repeat(np.asarray(cor,float)[:,None],K,1)
    if cor2 is not None:c=c+(np.asarray(cor2)[:,None]-c)*sm(muda-.15,muda+.15,t)[None,:,None]
    o['K']=K;return o,np.repeat(c,3,1).reshape(-1,3)
def textura_pena(nome):
    n=512;x,y=np.meshgrid(np.abs(np.arange(n)/n*2-1),np.arange(n)/n);r=np.random.default_rng(2);f=(y*70-x*13);g=.80+.20*np.sin(f*2*np.pi)*(x>.05);g*=1-.25*sm(.75,1,x);fa=np.interp(f.ravel(),np.arange(-20,80,.5),.85+.3*r.random(200)).reshape(n,n);g*=fa;h=x<.045;im=np.repeat(g[...,None],3,2);im[h]=(1.0,.97,.9);textura(Image.fromarray((im*235).clip(0,255).astype(np.uint8)),nome,512,None,.05)
def coracao(x,y):   # <0 dentro
    x=np.abs(x);return (x**2+(y+.15*0)**2-.45)**3-x**2*y**3*1.6
def grelha(nome,V,fecha_u=False):
    """V[i][j] -> superfície. fecha_u: a última coluna liga à primeira"""
    V=np.asarray(V,float);n,m=V.shape[:2];q=m if fecha_u else m-1;return objeto(nome,V.reshape(-1,3),[(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n-1) for j in range(q)])
def pinta(o,cor,k=6.0,equipa=0.,sujo=.0,brilho=0.):
    v=pontos(o.data);c=np.broadcast_to(np.array(cor,float),(len(v),3))
    if sujo:c=c*(1+sujo*ruido_suave(v,30,3)[:,:1])
    tinge(o,c,equipa,brilho);uv_caixa(o,k);return o
def cruz_cristo(X_,Y_,cx,cy,s):
    dx=np.abs(X_-cx)/s;dy=np.abs(Y_-cy)/s;return ((dx<.16+.24*np.clip(dy-.35,0,1)**1.5)&(dy<1))|((dy<.16+.24*np.clip(dx-.35,0,1)**1.5)&(dx<1))
