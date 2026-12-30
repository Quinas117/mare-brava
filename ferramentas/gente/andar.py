"""Andar com os pés presos ao chão, à velocidade a que cada carta anda no jogo (VEL tem de ser igual a scripts/cartas.gd).
Uso: andar.py <carta>, depois de gerar a figura. Troca a animação "correr" de realista/gente/<carta>.glb e <carta>_perto.glb, sem tocar no resto do ficheiro.
Braços e mãos partem da corrida feita por <carta>.py, por isso não correr duas vezes sobre o mesmo modelo: a corrida de origem fica em ferramentas/gente/dados/corrida_<carta>.glb. Depois de refazer uma figura, apagar daí corrida_ e golpe_ dela, para se fazerem de novo."""
import bpy,sys,math,os,json,struct
from mathutils import Vector,Matrix,Quaternion
Q=sys.argv[1];AQUI=os.path.dirname(os.path.abspath(__file__));GENTE=AQUI+'/../../realista/gente/';BASE=AQUI+('/dados/ossos_adamastor.glb' if Q=='adamastor' else f'/dados/corrida_{Q}.glb');SAI=os.environ.get('MB_TRABALHO','/tmp/')
VEL=dict(craque=1.25,padeira=1.1,viriato=1.1,mister=1.1,caretos=1.7,fadista=1.05,sebastiao=1.25,adamastor=.75,varina=1.05,baleeiro=1.1);ESC=dict(adamastor=1.28,caretos=.9)
# T duração de dois passos, d parte do tempo com o pé no chão, desce bacia (m), bal sobe e desce, lado anca para o lado, roda bacia, incl tronco para a frente, alto pé no ar, br quanto balançam os braços, larg afastamento dos pés
base=dict(T=.84,d=.60,desce=.022,bal=.018,lado=.022,roda=7,rol=3,incl=3,alto=.10,br=.55,larg=0,joelho=0,cab=0)
P={**base,**dict(
 craque=dict(T=.74,d=.52,desce=.032,bal=.030,lado=.012,roda=9,incl=6,alto=.15,br=.75),
 padeira=dict(T=.86,lado=.034,roda=9,rol=5,incl=4,br=.5),
 viriato=dict(T=.92,desce=.034,bal=.022,lado=.034,roda=11,rol=4,incl=7,alto=.13,larg=.03,br=.6),
 mister=dict(T=.76,bal=.012,lado=.012,roda=5,incl=2,alto=.08,br=.5),
 fadista=dict(T=.94,d=.64,bal=.008,lado=.026,roda=6,incl=0,alto=.06,br=.4),
 sebastiao=dict(T=.90,desce=.018,bal=.012,lado=.018,roda=8,incl=-2,alto=.13,br=.5),
 caretos=dict(T=.58,d=.46,desce=.075,bal=.050,lado=.03,roda=14,rol=6,incl=14,alto=.20,larg=.04,br=.9),
 varina=dict(T=.84,desce=.020,bal=.012,lado=.036,roda=11,rol=6,incl=1,alto=.08,br=.6),
 baleeiro=dict(T=.90,desce=.028,bal=.020,lado=.030,roda=9,rol=4,incl=5,alto=.12,larg=.02,br=.7),
 adamastor=dict(T=1.70,d=.66,desce=.045,bal=.030,lado=.075,roda=13,rol=7,incl=6,alto=.13,larg=.055,br=.7))[Q]}
bpy.ops.wm.read_factory_settings(use_empty=True);C=bpy.context;C.scene.render.fps=30
if not os.path.exists(BASE):   # primeira vez depois de refazer a figura: guarda a corrida e a pose de origem, sem as malhas
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=GENTE+Q+'.glb',bone_heuristic='BLENDER');bpy.context.scene.render.fps=30
    for o in [o for o in bpy.data.objects if o.type=='MESH']:bpy.data.objects.remove(o)
    o=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    for t in list(o.animation_data.nla_tracks):o.animation_data.nla_tracks.remove(t)
    for a in list(bpy.data.actions):
        if a.name.split('_')[0] not in('correr','parado'):bpy.data.actions.remove(a)
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.gltf(filepath=BASE,use_selection=True,export_yup=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=False,export_rest_position_armature=True);bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=BASE,bone_heuristic='BLENDER');C.scene.render.fps=30
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for o in [o for o in bpy.data.objects if o.type=='MESH']:bpy.data.objects.remove(o)
pb=arm.pose.bones;B=arm.data.bones;ac={a.name.split('_')[0]:a for a in bpy.data.actions};ad=arm.animation_data or arm.animation_data_create()
for t in list(ad.nla_tracks):ad.nla_tracks.remove(t)
def le(a,fr):
    ad.action=a
    if hasattr(ad,'action_slot') and a.slots:ad.action_slot=a.slots[0]
    C.scene.frame_set(int(fr),subframe=fr%1);C.view_layer.update();return {q.name:q.matrix_basis.copy() for q in pb}
fim=ac['correr'].frame_range[1];T=P['T'];n=round(T*30);v=VEL[Q]/(1.85*ESC.get(Q,1));d=P['d'];S=v*T*d
corre=[le(ac['correr'],fim*i/n) for i in range(n+1)];par=le(ac['parado'],0)
meio={k:corre[0][k].to_quaternion() for k in par}
R0={b.name:b.matrix_local.copy() for b in B};PER=[x+'_'+l for x in('thigh','calf','foot','ball') for l in 'lr']
cos=lambda x:math.cos(2*math.pi*x);sen=lambda x:math.sin(2*math.pi*x)
def aponta(M0,h0,t0,h,t):   # roda a matriz de repouso para o osso ir de h a t
    q=(t0-h0).rotation_difference(t-h);return Matrix.Translation(h)@q.to_matrix().to_4x4()@M0.to_3x3().to_4x4()
A=bpy.data.actions.new('andar');ant={};A.use_fake_user=True;poses=[]
for i in range(n+1):
    f=i/n   # 0: o pé esquerdo assenta à frente
    # braços: posição de repouso com parte do balanço da corrida
    M={}
    for q in pb:
        a,b=par[q.name],corre[i][q.name];k=P['br'] if any(x in q.name for x in('arm','hand','clavicle')) else (0 if q.name in PER or q.name in('pelvis','Root') else .35)
        l1,q1,s1=a.decompose();l2,q2,_=b.decompose();M[q.name]=Matrix.LocRotScale(l1.lerp(l2,k),q1.slerp(q2,k),s1)
    if 'pa' in M:M['pa']=par['pa'].copy()
    ad.action=None
    for q in pb:q.matrix_basis=M[q.name]
    C.view_layer.update();pa0=pb['pa'].matrix.copy() if 'pa' in M else None;pel0=pb['pelvis'].matrix.copy()
    apoio=d/2;x=P['lado']*cos(f-apoio);z=-P['desce']-P['bal']*cos(2*(f-.03));h=R0['pelvis'].translation+Vector((x,0,z))
    if P['d']<.55:z=-P['desce']-P['bal']*cos(2*(f-.16));h.z=R0['pelvis'].translation.z+z   # quem corre desce a meio do apoio
    rot=Matrix.Rotation(math.radians(P['roda']*-cos(f)),4,'Z')@Matrix.Rotation(math.radians(P['rol']*cos(f-apoio)),4,'Y')@Matrix.Rotation(math.radians(P['incl']*.5),4,'X')
    pb['pelvis'].matrix=Matrix.Translation(h)@rot@R0['pelvis'].to_3x3().to_4x4();C.view_layer.update()
    if pa0:
        pb['pa'].matrix=pb['pelvis'].matrix@pel0.inverted()@pa0;C.view_layer.update()
        # a pá segue as mãos: o corpo de cima roda com a bacia
    for nome,g,e in(('spine_01',P['roda']*.6*cos(f),'Z'),('spine_02',P['roda']*.9*cos(f),'Z'),('spine_01',-P['rol']*.7*cos(f-apoio),'Y'),('spine_02',P['incl']*.5,'X'),('head',-P['roda']*.5*cos(f),'Z'),('head',-P['incl']*.6,'X')):
        if pa0 and e=='Z':continue
        q=pb[nome];m=q.matrix.copy();c=m.translation.copy();q.matrix=Matrix.Translation(c)@Matrix.Rotation(math.radians(g),4,e)@Matrix.Translation(-c)@m;C.view_layer.update()
    for l,s,fa in(('l',1,f%1),('r',-1,(f+.5)%1)):
        an0,ba0=B['foot_'+l].head_local,B['ball_'+l].head_local;lx=s*P['larg']-s*.05
        if fa<d:   # no chão: recua à velocidade da figura, sem escorregar
            u=fa/d;yb=-S/2+S*u;zb=0;bico=-14*(1-min(1,u/.18)) if u<.18 else 34*max(0,(u-.62)/.38)**1.5
        else:
            u=(fa-d)/(1-d);w=u*u*(3-2*u);ve=(1-d)/d*S   # sai e chega já à velocidade do chão
            yb=S/2+ve*(u*(1-u)**2)-S*w-ve*(-u*u*(1-u))*-1*0-0;yb=(2*u**3-3*u*u+1)*(S/2)+(u**3-2*u*u+u)*ve+(-2*u**3+3*u*u)*(-S/2)+(u**3-u*u)*ve
            zb=P['alto']*math.sin(math.pi*u)**1.2*(1-.25*u);bico=34*(1-min(1,u/.55))-14*max(0,(u-.55)/.45)
        rx=Matrix.Rotation(math.radians(bico),3,'X');ba=Vector((ba0.x+lx,ba0.y+.03+yb,ba0.z+zb));an=ba+rx@(an0-ba0)
        if bico<0:an.z=max(an.z,an0.z+zb);
        hip=pb['thigh_'+l].matrix.translation.copy();L1=(B['calf_'+l].head_local-B['thigh_'+l].head_local).length;L2=(an0-B['calf_'+l].head_local).length;D=an-hip;L=min(D.length,(L1+L2)*.997)
        if D.length>L:an=hip+D.normalized()*L;D=an-hip
        a=(L1*L1-L2*L2+L*L)/(2*L);al=math.sqrt(max(0,L1*L1-a*a));fr=Vector((s*.12,-1,0));e=D.normalized();fr=(fr-e*fr.dot(e)).normalized();kn=hip+e*a+fr*al
        for nome,m in(('thigh_'+l,aponta(R0['thigh_'+l],B['thigh_'+l].head_local,B['calf_'+l].head_local,hip,kn)),('calf_'+l,aponta(R0['calf_'+l],B['calf_'+l].head_local,an0,kn,an)),('foot_'+l,Matrix.Translation(an)@rx.to_4x4()@R0['foot_'+l].to_3x3().to_4x4())):pb[nome].matrix=m;C.view_layer.update()
        dob=-max(0,bico)*.8;m=pb['ball_'+l].matrix.copy();c=m.translation.copy();pb['ball_'+l].matrix=Matrix.Translation(c)@Matrix.Rotation(math.radians(dob),4,'X')@Matrix.Translation(-c)@m;C.view_layer.update()
    poses.append({q.name:q.matrix_basis.copy() for q in pb})
ad.action=A
for i,p in enumerate(poses):
    for q in pb:
        q.rotation_mode='QUATERNION';l,w,s=p[q.name].decompose()
        if q.name in ant and w.dot(ant[q.name])<0:w=-w
        ant[q.name]=w;q.location=l;q.rotation_quaternion=w;q.keyframe_insert('rotation_quaternion',frame=i);q.keyframe_insert('location',frame=i)
for x in list(bpy.data.actions):
    if x!=A:bpy.data.actions.remove(x)
bpy.ops.object.select_all(action='DESELECT');arm.select_set(True);C.view_layer.objects.active=arm
bpy.ops.export_scene.gltf(filepath=f'{SAI}/andar_{Q}.glb',use_selection=True,export_yup=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=False,export_rest_position_armature=True)
def le_glb(f):
    d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];return json.loads(d[20:20+n]),d[20+n+8:]
def grava_glb(f,j,b):
    b+=b'\0'*(-len(b)%4);j['buffers'][0]['byteLength']=len(b);t=json.dumps(j,separators=(',',':')).encode();t+=b' '*(-len(t)%4)
    open(f,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(t)+len(b))+struct.pack('<I4s',len(t),b'JSON')+t+struct.pack('<I4s',len(b),b'BIN\0')+b)
def troca(f,novo,nb,nome='correr'):
    """põe a animação do ficheiro novo no lugar da que tem este nome"""
    j,b=le_glb(f);b=bytearray(b[:j['buffers'][0]['byteLength']]);nos={n.get('name'):i for i,n in enumerate(j['nodes'])};an=novo['animations'][0];mapa={}
    def acc(i):
        if i not in mapa:
            a=dict(novo['accessors'][i]);v=novo['bufferViews'][a['bufferView']];b.extend(b'\0'*(-len(b)%4));o=v.get('byteOffset',0);j['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=v['byteLength']));b.extend(nb[o:o+v['byteLength']]);a['bufferView']=len(j['bufferViews'])-1;j['accessors'].append(a);mapa[i]=len(j['accessors'])-1
        return mapa[i]
    A=dict(name=nome,samplers=[dict(s,input=acc(s['input']),output=acc(s['output'])) for s in an['samplers']],channels=[dict(sampler=c['sampler'],target=dict(c['target'],node=nos[novo['nodes'][c['target']['node']]['name']])) for c in an['channels'] if novo['nodes'][c['target']['node']].get('name') in nos])
    k=[i for i,x in enumerate(j['animations']) if x['name']==nome][0];j['animations'][k]=A;grava_glb(f,j,bytes(b))
nj,nb=le_glb(f'{SAI}/andar_{Q}.glb')
for su in('','_perto'):troca(GENTE+Q+su+'.glb',nj,nb)
print('guardado',Q,'T',T,'passo',round(v*T/2*1.85*ESC.get(Q,1),2))
