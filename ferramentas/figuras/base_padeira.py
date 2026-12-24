# ------------------------------------------------ A Padeira
p=Pessoa('padeira',dict(gender=0,age=.66,muscle=.8,weight=.72,race=dict(african=.04,asian=0,caucasian=.96)),dict(noseWidth=.3,noseHump=.35,chinWidth=.55,chinProminent=.3,headWidth=.3,cheekbones=.25,lips=-.1,noseSize=.2),
  ['eyebrow006','toigo_basic_tucked_t-shirt','toigo_long_full_skirt','toigo_ankle_boots_male'],.2,olhos='brownlight')
comuns(p,(.12,.07,.04));zc=ossos(p,'head').head_local.z;zo=ossos(p,'eye_l').head_local;zs=ossos(p,'spine_03').head_local.z;print('olho',zo,'cabeca',zc,'peito',zs)
bl_=p.itens['toigo_basic_tucked_t-shirt'];afasta(bl_,.006);zb=zs+.115
def blusa(x,y,z):
    ax=np.abs(x);dec=np.where(y<0,zb-.045*np.clip(1-(ax/.10)**2,0,1),zb+.04);al=(ax>.082)&(ax<.122)&(z<zb+.2);col=((z<dec)&(ax<.165))|al;deb=((z<dec)&(z>dec-.007)&(ax<.082))
    c=np.where(col[:,None],[[.20,.055,.035]],[[.82,.77,.67]]);c=np.where(deb[:,None],[[.62,.42,.13]],c)
    zz=(z/.034)%1;at=(y<0)&(z<dec-.012)&(z>zs-.12)&(ax<.024)&((np.abs(ax/.024-zz)<.13)|(np.abs(ax/.024-(1-zz))<.13));return np.where(at[:,None],[[.80,.72,.55]],c)
pinta(bl_,S+'blusa.png',blusa,2048,'toigo_basic_tucked_t-shirt.jpg');poe(bl_,mat('linho_blusa',tex=S+'blusa.png',rug=.95))
sa=p.itens['toigo_long_full_skirt'];zmin=min(v.co.z for v in sa.data.vertices)
pinta(sa,S+'saia.png',lambda x,y,z:np.where(((z>zmin+.05)&(z<zmin+.085)|(z>zmin+.11)&(z<zmin+.122))[:,None],[[.78,.72,.58]],[[.62,.30,.045]]),1024);poe(sa,mat('linho_saia',tex=S+'saia.png',rug=.95))
av=copia(sa,'avental');corta(av,(0,-.02,0),(0,1,0));corta(av,(.12,0,.95),(1,0,.13));corta(av,(-.12,0,.95),(-1,0,.13));corta(av,(0,0,.33),(0,0,-1));afasta(av,.014);poe(av,mat('linho_avental',cor=(.80,.77,.70),rug=.95))
ci=copia(sa,'cinta');zt=max(v.co.z for v in sa.data.vertices);corta(ci,(0,0,zt-.05),(0,0,-1));afasta(ci,.02);poe(ci,mat('linho_cinta',cor=(.80,.77,.70),rug=.95))
for o in(av,ci):
    m=o.modifiers.new('esp','SOLIDIFY');m.thickness=.004;m.offset=1
poe(p.itens['toigo_ankle_boots_male'],mat('botas',tex=imagem('toigo_ankle_boots_male.jpg'),rug=.6))
le=copia(p.pele,'lenco');
te=copia(p.pele,'cabelo_testa')
for o,av_ in((le,0),(te,.022)):corta(o,(0,0,zc-.0),(0,0,-1));corta(o,(0,zo.y-av_,zo.z+.056),(0,-.95,-1))
corta(te,(0,zo.y+.02,zo.z+.056),(0,.95,1));afasta(te,.004)
def fios(x,y,z):
    a=np.arctan2(x,y-zo.y-.09)*60+z*40;t=.6+.4*np.sin(a*3.1+np.sin(z*90)*1.5)*np.sin(a*7.3);return np.array([[.17,.095,.05]])*t[:,None]
pinta(te,S+'testa.png',fios,2048);poe(te,mat('cabelo_testa_m',tex=S+'testa.png',rug=.8))
bm=bmesh.new();bm.from_mesh(le.data)
bmesh.ops.triangulate(bm,faces=bm.faces)
for _ in range(14):bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.6,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bm.normal_update();yc=zo.y+.09
for v in bm.verts:
    d=(v.co-Vector((0,yc,zo.z+.01))).normalized();a=math.atan2(v.co.x,v.co.z-zo.z+.05)
    v.co+=d*(.016+.022*max(0,(v.co.y-yc)/.1)+.0022*math.sin(a*17+v.co.y*38))
bm.to_mesh(le.data);bm.free();m=le.modifiers.new('esp','SOLIDIFY');m.thickness=.004;m.offset=1
def pintas(x,y,z):
    u=np.arctan2(x,y-yc)*.09;q=((u/.022)%1-.5)**2+((z/.022)%1-.5)**2;return np.where((q<.035)[:,None],[[.88,.84,.76]],[[.55,.05,.035]])
pinta(le,S+'lenco.png',pintas,2048);poe(le,mat('linho_lenco',tex=S+'lenco.png',rug=.9))
rec=[f for f in p.pele.data.polygons]
def malha_simples(nome,vs,fs,m,pai=None,osso=None):
    me=bpy.data.meshes.new(nome);me.from_pydata(vs,[],fs);o=bpy.data.objects.new(nome,me);bpy.context.collection.objects.link(o);poe(o,m)
    for f in me.polygons:f.use_smooth=True
    return o
# nó e pontas do lenço
yb=max(v.co.y for v in le.data.vertices);bpy.ops.mesh.primitive_uv_sphere_add(radius=.021,location=(0,yb-.018,zc+.035));no=bpy.context.object;no.scale=(1.2,.8,.8)
pon=[no]
for s in(-1,1):
    vs=[];fs=[]
    for i in range(9):
        t=i/8;w=.008+.03*math.sin(t*2.2)
        for k in range(5):
            r=(k-2)/2;vs.append((s*(.01+.045*t)+r*w,yb-.01+.012*math.sin(t*6+r*2)+.02*t,zc+.03-.13*t+.004*r*r))
    for i in range(8):
        for k in range(4):a=i*5+k;fs.append((a,a+1,a+6,a+5))
    pon.append(malha_simples('ponta',vs,fs,le.data.materials[0]))
for o in pon:
    poe(o,mat('linho_lenco2',cor=(.27,.004,.003),rug=.9));bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.transform_apply();o.select_set(False)
    for f in o.data.polygons:f.use_smooth=True
    g=o.vertex_groups.new(name='head');g.add(range(len(o.data.vertices)),1,'REPLACE');a=o.modifiers.new('a','ARMATURE');a.object=p.arm;o.parent=p.arm
# pá de forno em madeira
def pa():
    L=1.72;vs=[];fs=[];n=14
    for i in range(20):
        z=-.34+L*i/19;r=.0165+.0012*math.sin(i*1.7)
        for k in range(n):a=2*math.pi*k/n;vs.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(19):
        for k in range(n):fs.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    o=malha_simples('pa_cabo',vs,fs,mat('madeira_pa',cor=(.5,.3,.14),rug=.6));vs=[];fs=[];z0=L-.36
    N=40;con=[]
    for k in range(N):
        a=2*math.pi*k/N;x=.17*math.copysign(abs(math.cos(a))**.7,math.cos(a));z=.24*math.copysign(abs(math.sin(a))**.8,math.sin(a));x*=1-.25*max(0,-z/.24);con.append((x,z+z0+.22))
    for e,y in((.93,-.013),(1,-.007),(1,.007),(.93,.013)):
        for x,z in con:vs.append((x*e,y,(z-z0-.22)*e+z0+.22))
    for j in range(3):
        for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
    fs.append(tuple(range(N))[::-1]);fs.append(tuple(range(3*N,4*N)));q=malha_simples('pa_lamina',vs,fs,o.data.materials[0])
    for u in(o,q):
        ul=u.data.uv_layers.new(name='UV')
        for l in u.data.loops:v=u.data.vertices[l.vertex_index].co;ul.data[l.index].uv=(v.x*2.2+v.y,v.z*.9)
    q.data.polygons[-1].use_smooth=q.data.polygons[-2].use_smooth=False
    return[o,q]
