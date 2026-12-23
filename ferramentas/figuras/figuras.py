"""Figura completa com esqueleto e animações -> godot/<nome>.glb. Uso: figuras.py craque|padeira [ver]"""
import sys
Q=sys.argv[1];D='/home/user/amostra/ferr/'
exec(open(D+'base_comum.py').read());exec(open(D+f'base_{Q}.py').read())
X=(1,0,0);Y=(0,1,0);Z=(0,0,1);P=c if Q=='craque' else p
FPS=30;bpy.context.scene.render.fps=FPS
arm=P.arm
if Q=='padeira':
    bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='EDIT');eb=arm.data.edit_bones.new('pa');eb.head=(0,0,0);eb.tail=(0,0,.5);eb.parent=arm.data.edit_bones['Root'];bpy.ops.object.mode_set(mode='OBJECT')
    for o in pa():
        o.data.transform(Matrix.Rotation(math.radians(65),4,'Z'));g=o.vertex_groups.new(name='pa');g.add(range(len(o.data.vertices)),1,'REPLACE');o.parent=arm;m=o.modifiers.new('a','ARMATURE');m.object=arm
else:
    b.location=(0,0,0);bola_o=b
for o in arm.children:o.hide_viewport=True
PB=arm.pose.bones;REP={n:arm.data.bones[n].head_local.copy() for n in('foot_l','foot_r','ball_l','ball_r')}
def curva(ks,t,nome,pad):
    v=[(k[0],k[1][nome]) for k in ks if nome in k[1]]
    if not v:return pad
    if t<=v[0][0]:return v[0][1]
    if t>=v[-1][0]:return v[-1][1]
    i=max(j for j in range(len(v)) if v[j][0]<=t);i=min(i,len(v)-2);p0=v[max(0,i-1)];p1,p2=v[i],v[i+1];p3=v[min(len(v)-1,i+2)];h=p2[0]-p1[0];u=(t-p1[0])/h
    m1=(p2[1]-p0[1])/(p2[0]-p0[0]) if i>0 else 0;m2=(p3[1]-p1[1])/(p3[0]-p1[0]) if i+2<len(v) else 0
    if (p2[1]-p1[1])*(p1[1]-p0[1])<=0:m1=0
    if (p3[1]-p2[1])*(p2[1]-p1[1])<=0:m2=0
    return (2*u**3-3*u*u+1)*p1[1]+(u**3-2*u*u+u)*h*m1+(-2*u**3+3*u*u)*p2[1]+(u**3-u*u)*h*m2
def mudar(osso,v):
    b=PB[osso];M=b.matrix.copy();M.translation+=Vector(v);b.matrix=M;bpy.context.view_layer.update()
def limpa():
    for b in PB:b.matrix_basis=Matrix()
    bpy.context.view_layer.update()
def pose(g):
    """g(nome,padrão) dá cada valor em graus"""
    limpa();r=lambda o,e,n,s=1,d=0:(lambda v:roda(P,o,e,v) if abs(v)>.01 else None)(s*g(n,d))
    r('pelvis',X,'px');r('pelvis',Z,'pz');r('spine_01',X,'s1');r('spine_02',X,'s2');r('spine_02',Z,'sz');r('spine_03',Z,'sz')
    r('neck_01',Z,'hz');r('head',X,'hx');r('head',Z,'hz')
    for l,s in(('l',1),('r',-1)):
        r('thigh_'+l,Y,'ty'+l,-s,2);r('thigh_'+l,X,'t'+l);r('calf_'+l,X,'c'+l);r('foot_'+l,X,'f'+l)
    if Q=='craque' or g('solta',0)>.5:
        for l,s in(('l',1),('r',-1)):
            r('upperarm_'+l,Y,'a'+l,s,34);r('upperarm_'+l,X,'b'+l);r('lowerarm_'+l,X,'e'+l,1,-20);k=g('mao',1);fecha(P,l,(26*k,34*k,22*k))
    dz=min(PB[n].head.z-REP[n].z for n in REP)
    if g('deita',0)<.01:mudar('pelvis',(0,0,-dz+g('salto',0)/100))
    else:mudar('pelvis',(0,g('recua',0)/100,g('baixa',0)/100))
    if Q=='padeira':
        if g('solta',0)<.5:
            tau=math.radians(g('pz',0)+2*g('sz',0));T=Matrix.Rotation(tau,3,'Z');a,e=math.radians(g('az',100)),math.radians(g('elv',42));h=PB['spine_02'].head;h0=arm.data.bones['spine_02'].head_local
            ex=T@Vector((-math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)));C=Vector((h.x,h.y,0))+T@Vector((g('cx',-7)/100,-g('cy',37)/100,0))+Vector((0,0,g('cz',112)/100+h.z-h0.z))
            G1,G2=C-ex*.17,C+ex*.17;ob=set(bpy.data.objects)
            agarra(P,'l',G1,ex,tuple(h+T@Vector((.8,.25,-.35))));agarra(P,'r',G2,ex,tuple(h+T@Vector((-.8,.35,-.25))))
            for o in set(bpy.data.objects)-ob:bpy.data.objects.remove(o)
            pose.pa=Matrix.Translation(G1)@ex.to_track_quat('Z','Y').to_matrix().to_4x4()
        k=g('solta',0)
        if k>.5:
            u=(k-.5)*2;A=pose.larga;t1,q1,_=A.decompose();t2=Vector((.25,-.55,.03));q2=Vector((-.95,-.3,0)).to_track_quat('Z','Y');q2=q2@Quaternion((0,0,1),math.radians(25));w=u*u;M=Matrix.LocRotScale(t1.lerp(t2,w),q1.slerp(q2,min(1,u*1.2)),None)
        else:M=pose.pa;pose.larga=M
        b=PB['pa'];b.matrix=M@arm.data.bones['pa'].matrix_local;bpy.context.view_layer.update()
sen=lambda t,f=0:math.sin(2*math.pi*(t+f))
if Q=='craque':
    PAR=dict(tl=-13,cl=24,tr=5,cr=16,al=38,ar=38,bl=6,br=6,el=-38,er=-38,s1=6,tyl=5,tyr=5,hx=-3)
    def parado(t):
        g=dict(PAR);s=sen(t/2);g.update(s1=6+1.6*s,al=38-2*s,ar=38-2*s,el=-38-3*s,sz=2*sen(t/2,.2),hz=5*sen(t/2,.1));return g
    def correr(t):
        f=t/.7;C=lambda d:math.cos(2*math.pi*(f+d))
        return dict(px=5,s1=6,s2=5,pz=7*C(0),sz=-8*C(0),hz=4*C(0),hx=-8,tl=-14-34*C(0),tr=-14-34*C(.5),cl=22+62*max(0,C(.31))**1.2,cr=22+62*max(0,C(.81))**1.2,fl=12*C(.4),fr=12*C(.9),al=30,ar=30,bl=4+38*C(0),br=4+38*C(.5),el=-78+12*C(0),er=-78+12*C(.5),salto=4.5*abs(sen(f,.05)),tyl=1,tyr=1)
    bat=dict(pz=0,sz=0);K=[(0,{**PAR,'pz':0,'sz':0,'px':0,'hz':0,'fr':0,'fl':0,'salto':0}),
     (.24,dict(px=8,pz=16,s1=8,sz=-14,hz=5,hx=12,tr=42,cr=80,fr=26,tl=-26,cl=24,fl=0,tyr=12,tyl=-3,al=-22,ar=-8,bl=-36,br=34,el=-28,er=-34)),
     (.40,dict(px=-6,pz=-6,s1=10,sz=4,hx=14,tr=-34,cr=16,fr=34,tl=-10,cl=16,al=-14,ar=6,bl=18,br=-14,el=-30,er=-36,tyr=3)),
     (.54,dict(px=-12,pz=-20,s1=16,sz=13,hx=4,tr=-84,cr=12,fr=26,tl=2,cl=8,al=4,ar=0,bl=36,br=-46,el=-34,er=-30,salto=3)),
     (.75,dict(px=-2,pz=-8,sz=5,tr=-40,cr=40,fr=8,tl=-6,cl=16,al=24,ar=20,salto=0)),(1.0,{**PAR,'pz':0,'sz':0,'px':0,'fr':0,'salto':0})]
    CAI=[(0,{**PAR,'px':0,'pz':0,'recua':0,'baixa':0,'mao':1}),(.22,dict(px=14,s1=20,tl=-40,cl=66,tr=-30,cr=72,recua=2,baixa=-14,hx=16)),(.55,dict(px=-46,pz=10,s1=14,tl=-64,cl=78,tr=-46,cr=70,al=0,ar=-6,bl=-30,br=-40,el=-22,er=-18,recua=34,baixa=-62,hx=20)),(.85,dict(px=-84,pz=16,s1=4,tl=-26,cl=44,tr=-8,cr=22,al=-26,ar=-34,bl=6,br=10,el=-14,er=-20,recua=48,baixa=-84,hx=-4,hz=14)),(1.1,dict(px=-87,pz=16,s1=0,tl=-20,cl=38,tr=0,cr=8,al=-24,ar=-34,bl=14,br=14,el=-10,er=-16,recua=48,baixa=-86,hx=-6,hz=20,mao=.6))]
else:
    PAR=dict(tl=-8,cl=12,tr=8,cr=8,pz=-10,sz=-8,hz=11,s1=5,az=100,elv=44,cx=-7,cy=36,cz=112,tyl=4,tyr=4)
    def parado(t):
        g=dict(PAR);s=sen(t/2);g.update(s1=5+1.5*s,cz=112+.9*s,elv=44+1.5*s,hz=11+4*sen(t/2,.2));return g
    def correr(t):
        f=t/.72;C=lambda d:math.cos(2*math.pi*(f+d))
        return dict(px=5,s1=7,s2=4,pz=-8+6*C(0),sz=-6-4*C(0),hz=8+C(0),hx=-6,tl=-10-24*C(0),tr=-10-24*C(.5),cl=18+44*max(0,C(.31)),cr=18+44*max(0,C(.81)),az=96,elv=36+3*C(.2),cx=-6,cy=36,cz=108+1.6*sen(2*f),salto=3*abs(sen(f,.05)))
    N={**PAR,'px':0,'hx':0,'salto':0}
    K=[(0,N),(.26,dict(px=4,pz=-30,sz=-20,hz=28,s1=6,tl=-24,cl=26,tr=12,cr=16,az=105,elv=16,cx=-9,cy=34,cz=122)),(.40,dict(pz=6,sz=2,hz=0,s1=11,tl=-26,cl=22,tr=20,cr=14,az=8,elv=-2,cx=0,cy=36,cz=114)),(.56,dict(pz=34,sz=20,hz=-22,s1=10,tl=-14,cl=18,tr=18,cr=22,az=-62,elv=2,cx=7,cy=34,cz=112)),(.75,dict(pz=12,sz=6,hz=-6,az=20,elv=26,cz=112)),(1.0,N)]
    CAI=[(0,{**PAR,'px':0,'recua':0,'baixa':0,'solta':0,'al':10,'ar':10,'bl':-40,'br':-40,'el':-60,'er':-60}),(.2,dict(px=12,s1=18,tl=-34,cl=60,tr=-26,cr=64,recua=2,baixa=-11,hx=14,solta=.5)),(.55,dict(px=-46,pz=-8,sz=0,s1=12,tl=-50,cl=66,tr=-36,cr=60,al=0,ar=-6,bl=-30,br=-40,recua=30,baixa=-56,hx=18,solta=.85)),(.85,dict(px=-84,s1=4,tl=-18,cl=34,tr=-6,cr=18,al=-24,ar=-30,bl=4,br=8,recua=42,baixa=-74,hx=-2,solta=1)),(1.1,dict(px=-87,s1=0,tl=-12,cl=28,tr=0,cr=8,al=-22,ar=-30,bl=12,br=12,recua=42,baixa=-76,hx=-6,hz=16,solta=1))]
def chaves(ks):return lambda t:{n:curva(ks,t,n,0) for n in {n for k in ks for n in k[1]}}
def cai(t):g=chaves(CAI)(t);g['deita']=1;return g
AN=dict(parado=(parado,2.0),correr=(correr,.7 if Q=='craque' else .72),atacar=(chaves(K),1.0),cair=(cai,1.1))
ad=arm.animation_data_create();ac={}
for n,(f,dur) in AN.items():
    A=bpy.data.actions.new(n);ad.action=A;q=round(dur*FPS);ant={}
    for i in range(q+1):
        t=dur*i/q;d=f(t);d.setdefault('deita',0);pose(lambda k,pad=0:d.get(k,pad))
        for b in PB:
            w=b.rotation_quaternion.copy()
            if b.name in ant and w.dot(ant[b.name])<0:b.rotation_quaternion=-w
            ant[b.name]=b.rotation_quaternion.copy();b.keyframe_insert('rotation_quaternion',frame=t*FPS)
            if b.name in('pelvis','pa'):b.keyframe_insert('location',frame=t*FPS)
    ac[n]=A
for o in arm.children:o.hide_viewport=False
if 'ver' in sys.argv:
    s=bpy.context.scene;s.render.engine='BLENDER_WORKBENCH';s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.use_denoising=False;s.cycles.max_bounces=1;s.render.resolution_x=260;s.render.resolution_y=260
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.7,.8,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.2
    L=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));L.data.energy=3;L.rotation_euler=(.7,.3,0);s.collection.objects.link(L)
    k=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(k);s.camera=k;k.location=(-3.6,-4.2,2.0);k.rotation_euler=(Vector((0,-.1,.85))-k.location).to_track_quat('-Z','Y').to_euler();k.data.lens=62
    if Q=='craque':bola_o.hide_render=True
    W=Image.new('RGB',(260*8,260*4))
    for r,(n,(f,dur)) in enumerate(AN.items()):
        ad.action=ac[n]
        for i in range(8):
            s.frame_set(int(dur*FPS*(i/8 if r<2 else i/7)));s.render.filepath=f'/tmp/an_{Q}.png';bpy.ops.render.render(write_still=True);W.paste(Image.open(s.render.filepath).convert('RGB'),(i*260,r*260))
    W.save(f'/tmp/anim_{Q}.png')
ad.action=ac['parado'];bpy.context.scene.frame_set(0)
def exporta(nome,objs,an):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'/home/user/amostra/figuras/{nome}.glb',use_selection=True,export_apply=True,export_yup=True,export_animations=an,export_animation_mode='ACTIONS',export_force_sampling=False,export_rest_position_armature=True,export_image_format='AUTO')
os.makedirs('/home/user/amostra/figuras',exist_ok=True)
def junta():
    """Uma só malha por figura (cada malha à parte custa mais uma deformação e mais desenhos por sombra)."""
    ms=[]
    for o in list(arm.children):
        if o.name.startswith(('teeth','tongue')):bpy.data.objects.remove(o);continue   # nunca se veem: a boca está fechada
        for m in [m for m in o.modifiers if m.type=='ARMATURE']:o.modifiers.remove(m)
        for u in o.data.uv_layers[1:]:o.data.uv_layers.remove(u)
        if not o.data.uv_layers:o.data.uv_layers.new(name='UV')
        o.data.uv_layers[0].name='UV'
        if o.name.startswith('pele') and len(o.data.polygons)>5000:   # mãos, braços e pernas com menos detalhe; a cabeça fica inteira
            hz=arm.data.bones['neck_01'].head_local.z;g=o.vertex_groups.new(name='simplifica');g.add([v.index for v in o.data.vertices if v.co.z<hz],1,'REPLACE');d=o.modifiers.new('d','DECIMATE');d.ratio=.62;d.vertex_group='simplifica';d.vertex_group_factor=1
        ms.append(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms:o.select_set(True)
    bpy.context.view_layer.objects.active=ms[0];bpy.ops.object.convert(target='MESH');bpy.ops.object.join();o=bpy.context.object;o.name=o.data.name=Q
    m=o.modifiers.new('arm','ARMATURE');m.object=arm;print('triângulos',sum(len(p.vertices)-2 for p in o.data.polygons),'materiais',len(o.data.materials));return o
exporta(Q,[arm,junta()],True)
if Q=='craque':exporta('bola',[bola_o],False)
