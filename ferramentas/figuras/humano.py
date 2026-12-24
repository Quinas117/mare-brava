"""Monta pessoas a partir dos dados CC0 do MakeHuman (via vrm-avatar-maker), sem o editor."""
import json,gzip,math,os
import numpy as np, bpy, bmesh
from mathutils import Vector,Matrix,Quaternion
from PIL import Image,ImageFilter
A='/home/user/src/vrm-avatar-maker/web/assets/'
SAI='/home/user/amostra/bruto/'
KT={'f':'<f4','I':'<u4','h':'<i2','H':'<u2'}
def binario(p,layout):
    b=bytearray(gzip.open(A+p+'.gz').read());out={}
    for k,l in layout.items():
        off,n,kind=l[:3];flag=l[3] if len(l)>3 else None
        raw=np.frombuffer(bytes(b[off:off+n*(4 if kind in'fI' else 2)]),np.uint8)
        if flag in('planes','xyz'):
            v=(raw[:n].astype(np.uint16)|(raw[n:].astype(np.uint16)<<8)).view(KT[kind][1:])
            if flag=='xyz': v=v.reshape(3,-1).T.reshape(-1)
        else: v=raw.view(KT[kind])
        out[k]=v
    return out
J=lambda p:json.load(open(A+p))
bi,ma,rig,mo,idx=J('base.json'),J('macros.json'),J('rig.json'),J('modifiers.json'),J('index.json')
bb=binario('base.bin',bi['layout']);mb=binario('macros.bin',ma['layout']);mb.update(binario(ma['more']['file'],ma['more']['layout']));fb=binario('modifiers.bin',mo['layout']);sk=binario('skin.bin',rig['layout'])
REST=bb['positions'].reshape(-1,3).astype(float);JT=sk['joints'].reshape(-1,4);WT=sk['weights'].reshape(-1,4)
print('modificadores',[m['id'] for m in mo['modifiers']])
def partes(nome,v):
    o=[]
    for p in ma['macro']['macrotargets'][nome]['parts']:
        if p['lowest']<v<p['highest']:
            f=(v-p['lowest'])/(p['highest']-p['lowest'])
            if p.get('low'):o.append((p['low'],1-f))
            if p.get('high'):o.append((p['high'],f))
    return o
def corpo(c,rosto):
    P=REST.copy()
    def soma(fonte,nome,w):
        if nome+':g' not in fonte or abs(w)<.001:return
        i=np.cumsum(fonte[nome+':g'].astype(np.int64))-1
        P[i]+=fonte[nome+':d'].reshape(-1,3)*(w*ma['quant'])
    q={k:partes(k,c[k]) for k in('gender','age','muscle','weight')};S=sum(c['race'].values())
    for r,rw in c['race'].items():
        for a,aw in q['age']:
            for g,gw in q['gender']: soma(mb,f'{r}-{g}-{a}',rw/S*gw*aw)
    for g,gw in q['gender']:
        for a,aw in q['age']:
            for m,mw in q['muscle']:
                for w,ww in q['weight']: soma(mb,f'universal-{g}-{a}-{m}-{w}',gw*aw*mw*ww)
    for m in mo['modifiers']:
        v=rosto.get(m['id'],0)
        for t in (m.get('decr') if v<0 else m.get('incr')) or []: soma(fb,t,abs(v))
    return P
def bl(P): return np.stack([P[:,0],-P[:,2],P[:,1]],1)/10
def malha(nome,verts,fonte,uv,ind,jt,wt,arm,subdiv=1):
    tri=fonte[ind].reshape(-1,3);ok=(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])
    usa=np.unique(tri);mapa=-np.ones(len(verts),int);mapa[usa]=range(len(usa))
    me=bpy.data.meshes.new(nome);me.from_pydata(verts[usa].tolist(),[],mapa[tri[ok]].tolist());
    ul=me.uv_layers.new(name='UV');u=uv.reshape(-1,2)[ind.reshape(-1,3)[ok].reshape(-1)]
    if len(me.loops)==len(u): ul.data.foreach_set('uv',u.astype(np.float32).reshape(-1))
    ob=bpy.data.objects.new(nome,me);bpy.context.collection.objects.link(ob)
    gr=[ob.vertex_groups.new(name=b['name']) for b in rig['bones']]
    for n,v in enumerate(usa):
        for k in range(4):
            if wt[v,k]>0:gr[jt[v,k]].add([n],float(wt[v,k]),'ADD')
    ori=me.attributes.new('orig','INT','POINT');ori.data.foreach_set('value',usa.astype(np.int32))
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.join_triangles(bm,faces=bm.faces,angle_face_threshold=.6,angle_shape_threshold=1.2,cmp_uvs=True);bm.normal_update();bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    ob.parent=arm;a=ob.modifiers.new('arm','ARMATURE');a.object=arm
    if subdiv:
        m=ob.modifiers.new('sub','SUBSURF');m.levels=m.render_levels=subdiv
    return ob
class Pessoa:
    def __init__(s,nome,c,rosto,itens,tom,escondidos=True,olhos='brown',cabelo=(.05,.03,.02),barba=0):
        s.nome=nome;s.P=corpo(c,rosto);s.V=bl(s.P);s.itens={}
        sol=min(s.V[bb['source']][:,2]);s.V[:,2]-=sol
        def ponto(e):
            l=rig['cubes'][e['cube']] if 'cube' in e else e['mean'];return Vector(s.V[l].mean(0))
        ad=bpy.data.armatures.new(nome+'_esq');s.arm=bpy.data.objects.new(nome,ad);bpy.context.collection.objects.link(s.arm)
        bpy.context.view_layer.objects.active=s.arm;bpy.ops.object.mode_set(mode='EDIT')
        for b in rig['bones']:
            e=ad.edit_bones.new(b['name']);e.head=ponto(b['head']);e.tail=ponto(b['tail'])
            if (e.tail-e.head).length<.005:e.tail=e.head+Vector((0,0,.03))
            if b['parent']>=0:e.parent=ad.edit_bones[rig['bones'][b['parent']]['name']]
        bpy.ops.object.mode_set(mode='OBJECT')
        esconde=np.zeros(len(s.V),bool)
        for i in ['low-poly','eyelashes01','teeth_front','tongue01']+itens:
            inf=J(f'items/{i}.json');d=binario(f'items/{i}.bin',inf['layout']);n=inf['vertexCount'];sc=inf['scale']
            esc=np.array([abs(s.P[sc[a][0],k]-s.P[sc[a][1],k])/sc[a][2] if sc.get(a) else 1 for k,a in enumerate('xyz')])
            R=d['refs'].reshape(-1,3);W=d['weights'].reshape(-1,3)
            Q=(s.P[R]*W[...,None]).sum(1)+d['offsets'].reshape(-1,3)*esc
            Q=bl(Q);Q[:,2]-=sol
            jj=np.zeros((n,4),int);ww=np.zeros((n,4))
            for v in range(n):
                ac={}
                for r in range(3):
                    for k in range(4):
                        w=WT[R[v,r],k]*W[v,r]
                        if w:ac[JT[R[v,r],k]]=ac.get(JT[R[v,r],k],0)+w
                t=sorted([x for x in ac.items() if x[1]>.001],key=lambda x:-x[1])[:4];T=sum(x[1] for x in t) or 1
                for k,(a,b) in enumerate(t):jj[v,k]=a;ww[v,k]=b/T
                if not t:ww[v,0]=1
            corte=inf['cutout'];cab=corte and i!='eyelashes01'
            s.itens[i]=malha(i,Q,d['source'],d['uv'],d['indices'],jj,ww,s.arm,0 if corte or i in('low-poly','teeth_front','tongue01') else 1)
            s.itens[i]['tex']=inf.get('texture') or '';s.itens[i]['corte']=bool(corte)
            if i in itens and not cab and escondidos: esconde[d['delete']]=True
        f=bb['source'];ii=bb['indices'].reshape(-1,3);vis=~esconde[f[ii]].any(1)
        s.corpo_completo=(f,bb['uv'],bb['indices'])
        s.pele=malha('pele',s.V,f,bb['uv'],ii[vis].reshape(-1),JT,WT,s.arm,1)
        s.cor_pele(c,tom,barba,cabelo);s.olhos=olhos
    def cor_pele(s,c,tom,barba,cabelo):
        id=c['age'];anos=25+(id-.5)/.5*65 if id>=.5 else 20
        b='young' if anos<38 else 'middleage' if anos<60 else 'old';g='male' if c['gender']>=.5 else 'female'
        l=np.asarray(Image.open(f'{A}textures/skin_{b}_caucasian_{g}.jpg').convert('RGB').resize((2048,2048)),np.float32)/255
        e=np.asarray(Image.open(f'{A}textures/skin_{b}_african_{g}.jpg').convert('RGB').resize((2048,2048)),np.float32)/255
        x=l*(1-tom)+e*tom;q=math.sin(math.pi*tom)*.45;cor=np.array([.753,.459,.282],np.float32)
        sl=np.where(cor<=.5,x-(1-2*cor)*x*(1-x),x+(2*cor-1)*(np.sqrt(x)-x));x=x*(1-q)+sl*q
        if barba:
            m=np.asarray(Image.open(A+'masks/mask_beard.png').convert('L').resize((2048,2048)),np.float32)[...,None]/255*barba
            x=x*(1-m)+np.array(cabelo,np.float32)*1.6*m
        Image.fromarray((x.clip(0,1)*255).astype(np.uint8)).save(SAI+s.nome+'_pele.png')
        # rugosidade e relevo a partir do detalhe da própria pele
        cinz=Image.fromarray((x.mean(2)*255).clip(0,255).astype(np.uint8));fino=np.asarray(cinz,np.float32)-np.asarray(cinz.filter(ImageFilter.GaussianBlur(6)),np.float32)
        rng=np.random.default_rng(3);poro=np.asarray(Image.fromarray(rng.integers(0,255,(2048,2048),np.uint8)).filter(ImageFilter.GaussianBlur(1.1)),np.float32)-127
        normal(fino*.45+poro*.10,SAI+s.nome+'_pele_n.png',.045)
def normal(h,cam,f):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*f;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*f
    n=np.stack([-gx,gy,np.ones_like(gx)],2);n/=np.linalg.norm(n,axis=2,keepdims=True)
    Image.fromarray(((n*.5+.5)*255).astype(np.uint8)).save(cam)
def pinta(ob,cam,fun,tam=1024,base=None):
    """Pinta a textura pela posição do corpo: fun(x,y,z)->cor."""
    me=ob.data;me.calc_loop_triangles();P=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',P);P=P.reshape(-1,3)
    im=np.zeros((tam,tam,3),np.float32);ch=np.zeros((tam,tam),bool);uv=me.uv_layers[0].data
    for t in me.loop_triangles:
        u=np.array([uv[l].uv[:] for l in t.loops])*[tam,-tam]+[0,tam];p=P[list(t.vertices)]
        a=np.floor(u.min(0)-1.5).astype(int).clip(0,tam-1);b=np.ceil(u.max(0)+1.5).astype(int).clip(0,tam-1)
        X,Y=np.meshgrid(np.arange(a[0],b[0]+1),np.arange(a[1],b[1]+1));d=(u[1,1]-u[2,1])*(u[0,0]-u[2,0])+(u[2,0]-u[1,0])*(u[0,1]-u[2,1])
        if abs(d)<1e-9:continue
        l0=((u[1,1]-u[2,1])*(X+.5-u[2,0])+(u[2,0]-u[1,0])*(Y+.5-u[2,1]))/d;l1=((u[2,1]-u[0,1])*(X+.5-u[2,0])+(u[0,0]-u[2,0])*(Y+.5-u[2,1]))/d;l2=1-l0-l1
        e=2.0/max(1,np.sqrt(abs(d)));m=(l0>-e)&(l1>-e)&(l2>-e)
        if not m.any():continue
        q=l0[m][:,None]*p[0]+l1[m][:,None]*p[1]+l2[m][:,None]*p[2];im[Y[m],X[m]]=fun(q[:,0],q[:,1],q[:,2]);ch[Y[m],X[m]]=1
    med=im[ch].mean(0);im[~ch]=med
    if base:
        b=np.asarray(Image.open(A+'textures/'+base).convert('L').resize((tam,tam)),np.float32);b=b/np.median(b[ch]);im*=b.clip(.45,1.25)[...,None]
    Image.fromarray((im.clip(0,1)*255).astype(np.uint8)).save(cam)
def mat(nome,cor=None,tex=None,nor=None,rug=.7,alfa=False,relevo=1,dupla=True):
    m=bpy.data.materials.new(nome);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rug
    if cor:b.inputs['Base Color'].default_value=(*cor,1)
    if tex:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(tex);nt.links.new(t.outputs[0],b.inputs['Base Color'])
        if alfa:nt.links.new(t.outputs[1],b.inputs['Alpha'])
    if nor:
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(nor);t.image.colorspace_settings.name='Non-Color';k=nt.nodes.new('ShaderNodeNormalMap');k.inputs[0].default_value=relevo
        nt.links.new(t.outputs[0],k.inputs[1]);nt.links.new(k.outputs[0],b.inputs['Normal'])
    m.use_backface_culling=not dupla
    return m
def poe(ob,m):ob.data.materials.clear();ob.data.materials.append(m)
def roda(p,osso,eixo,graus):
    """Roda um osso à volta de um eixo do mundo (x: direita dele -, y: para trás, z: cima)."""
    bpy.context.view_layer.update();b=p.arm.pose.bones[osso];M=b.matrix.copy();h=M.translation.copy()
    b.matrix=Matrix.Translation(h)@Matrix.Rotation(math.radians(graus),4,Vector(eixo))@Matrix.Translation(-h)@M;bpy.context.view_layer.update()
def recorta(ob,fica):
    bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if not fica(f.calc_center_median(),f)],context='FACES');bm.to_mesh(ob.data);bm.free()
def corta(ob,co,no):
    bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=Vector(co),plane_no=Vector(no).normalized(),clear_outer=True);bm.to_mesh(ob.data);bm.free()
def copia(ob,nome):
    o=ob.copy();o.data=ob.data.copy();o.name=nome;bpy.context.collection.objects.link(o);return o
def afasta(ob,d):
    ob.data.update();n=[v.normal.copy() for v in ob.data.vertices]
    for v,k in zip(ob.data.vertices,n):v.co+=k*(d(v.co) if callable(d) else d)
def imagem(nome):
    im=Image.open(A+'textures/'+nome);p=SAI+os.path.splitext(nome)[0]+'.png';im.save(p);return p
