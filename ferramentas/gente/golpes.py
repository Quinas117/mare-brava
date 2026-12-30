"""Golpes com o peso do corpo e aterragem, com os pés presos ao chão por cinemática inversa. Correr depois de gerar a figura e de andar.py.
Uso: golpes.py <carta>. Troca a animação "atacar" e junta "aterrar" nos dois .glb de realista/gente/, sem tocar no resto do ficheiro.
Parte sempre dos ossos e do golpe de origem guardados em dados/golpe_<carta>.glb (feito na primeira vez), por isso pode correr as vezes que for preciso.
O golpe acerta aos 0,4 s (CONTACTO, em scripts/realista.gd); a aterragem toca no chão em CHAO (o mesmo número está em realista.gd)."""
import bpy,sys,math,os,json,struct
from mathutils import Vector,Matrix
AQUI=os.path.dirname(os.path.abspath(__file__));Q=sys.argv[1];sys.path[:0]=[AQUI,os.environ.get('MB_FIGURAS',AQUI+'/../figuras')]
GENTE=AQUI+'/../../realista/gente/';BASE=AQUI+('/dados/ossos_adamastor.glb' if Q=='adamastor' else f'/dados/golpe_{Q}.glb');SAI=os.environ.get('MB_TRABALHO','/tmp/');CHAO=.72
sen=lambda t:math.sin(2*math.pi*t)
def le_glb(f):
    d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];return json.loads(d[20:20+n]),d[20+n+8:]
def grava_glb(f,j,b):
    b+=b'\0'*(-len(b)%4);j['buffers'][0]['byteLength']=len(b);t=json.dumps(j,separators=(',',':')).encode();t+=b' '*(-len(t)%4)
    open(f,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(t)+len(b))+struct.pack('<I4s',len(t),b'JSON')+t+struct.pack('<I4s',len(b),b'BIN\0')+b)
def troca(f,novo,nb,nome):
    """põe a animação do ficheiro novo no lugar da que tem este nome, ou junta-a; no fim deita fora os dados que já ninguém usa"""
    j,b=le_glb(f);b=bytearray(b[:j['buffers'][0]['byteLength']]);nos={n.get('name'):i for i,n in enumerate(j['nodes'])};an=novo['animations'][0];mapa={}
    def acc(i):
        if i not in mapa:
            a=dict(novo['accessors'][i]);v=novo['bufferViews'][a['bufferView']];b.extend(b'\0'*(-len(b)%4));o=v.get('byteOffset',0);j['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=v['byteLength']));b.extend(nb[o:o+v['byteLength']]);a['bufferView']=len(j['bufferViews'])-1;j['accessors'].append(a);mapa[i]=len(j['accessors'])-1
        return mapa[i]
    A=dict(name=nome,samplers=[dict(s,input=acc(s['input']),output=acc(s['output'])) for s in an['samplers']],channels=[dict(sampler=c['sampler'],target=dict(c['target'],node=nos[novo['nodes'][c['target']['node']]['name']])) for c in an['channels'] if novo['nodes'][c['target']['node']].get('name') in nos])
    k=[i for i,x in enumerate(j['animations']) if x['name']==nome]
    if k:j['animations'][k[0]]=A
    else:j['animations'].append(A)
    arruma(f,j,bytes(b))
def arruma(f,j,b):
    usa=set()
    for m in j.get('meshes',[]):
        for p in m['primitives']:usa|=set(p['attributes'].values())|({p['indices']} if 'indices' in p else set())
    for s in j.get('skins',[]):usa.add(s['inverseBindMatrices'])
    for a in j['animations']:
        for s in a['samplers']:usa|={s['input'],s['output']}
    usa=sorted(usa);na={i:k for k,i in enumerate(usa)};nv={};views=[];nb=bytearray();acs=[]
    for i in usa:
        a=dict(j['accessors'][i]);v=a['bufferView']
        if v not in nv:
            w=dict(j['bufferViews'][v]);o=w.get('byteOffset',0);nb.extend(b'\0'*(-len(nb)%4));w['byteOffset']=len(nb);nb.extend(b[o:o+w['byteLength']]);nv[v]=len(views);views.append(w)
        a['bufferView']=nv[v];acs.append(a)
    j['accessors'],j['bufferViews']=acs,views
    for m in j.get('meshes',[]):
        for p in m['primitives']:
            p['attributes']={k:na[x] for k,x in p['attributes'].items()}
            if 'indices' in p:p['indices']=na[p['indices']]
    for s in j.get('skins',[]):s['inverseBindMatrices']=na[s['inverseBindMatrices']]
    for a in j['animations']:
        for s in a['samplers']:s['input'],s['output']=na[s['input']],na[s['output']]
    grava_glb(f,j,bytes(nb))
# ---------------- ossos e golpe de origem, sem as malhas
def abre(f):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.render.fps=30;bpy.ops.import_scene.gltf(filepath=f,bone_heuristic='BLENDER');bpy.context.scene.render.fps=30
    for o in [o for o in bpy.data.objects if o.type=='MESH']:bpy.data.objects.remove(o)
    return [o for o in bpy.data.objects if o.type=='ARMATURE'][0]
def exporta(f):
    bpy.ops.object.select_all(action='DESELECT');arm.select_set(True);bpy.context.view_layer.objects.active=arm
    bpy.ops.export_scene.gltf(filepath=f,use_selection=True,export_yup=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=False,export_rest_position_armature=True)
if not os.path.exists(BASE):
    arm=abre(GENTE+Q+'.glb')
    for t in list(arm.animation_data.nla_tracks):arm.animation_data.nla_tracks.remove(t)
    for a in list(bpy.data.actions):
        if a.name.split('_')[0] not in('atacar','parado'):bpy.data.actions.remove(a)
    exporta(BASE)
arm=abre(BASE);C=bpy.context
from movimentos import Movimentos,chaves
pb=arm.pose.bones;B=arm.data.bones;ac={a.name.split('_')[0]:a for a in bpy.data.actions};ad=arm.animation_data
for t in list(ad.nla_tracks):ad.nla_tracks.remove(t)
def le(a,fr):
    ad.action=a
    if a.slots:ad.action_slot=a.slots[0]
    C.scene.frame_set(int(fr),subframe=fr%1);C.view_layer.update();return {q.name:q.matrix_basis.copy() for q in pb}
R0={b.name:b.matrix_local.copy() for b in B};par=le(ac['parado'],0);N=30;orig=[le(ac['atacar'],i/2) for i in range(61)];ad.action=None
DEDOS=[q.name for q in pb if any(x in q.name for x in('index','middle','ring_','pinky','thumb'))]
class P_:pass
b_=P_();b_.arm=arm;b_.p=P_();b_.p.arm=arm;mov=Movimentos(b_,lambda *a:None)
def poe(p):
    for q in pb:q.matrix_basis=p[q.name]
    C.view_layer.update()
def gira(o,eixo,g):
    if abs(g)<.01:return
    q=pb[o];m=q.matrix.copy();c=m.translation.copy();q.matrix=Matrix.Translation(c)@Matrix.Rotation(math.radians(g),4,eixo)@Matrix.Translation(-c)@m;C.view_layer.update()
def aponta(M0,h0,t0,h,t):
    q=(t0-h0).rotation_difference(t-h);return Matrix.Translation(h)@q.to_matrix().to_4x4()@M0.to_3x3().to_4x4()
def perna(l,g):
    """pé em (f para a frente, x para fora, z altura, b bico levantado do calcanhar), em metros e graus"""
    s=1 if l=='l' else -1;an0,ba0=B['foot_'+l].head_local,B['ball_'+l].head_local;b=g(l+'b')
    rx=Matrix.Rotation(math.radians(b),3,'X');ba=Vector((ba0.x+s*g(l+'x'),ba0.y-g(l+'f'),ba0.z+g(l+'z')));an=ba+rx@(an0-ba0);hip=pb['thigh_'+l].matrix.translation.copy()
    L1=(B['calf_'+l].head_local-B['thigh_'+l].head_local).length;L2=(an0-B['calf_'+l].head_local).length;D=an-hip;L=min(D.length,(L1+L2)*.997)
    if D.length>L:an=hip+D.normalized()*L;D=an-hip
    a=(L1*L1-L2*L2+L*L)/(2*L);al=math.sqrt(max(0,L1*L1-a*a));fr=Vector((s*.18,-1,0));e=D.normalized();fr=(fr-e*fr.dot(e)).normalized();kn=hip+e*a+fr*al
    for nome,m in(('thigh_'+l,aponta(R0['thigh_'+l],B['thigh_'+l].head_local,B['calf_'+l].head_local,hip,kn)),('calf_'+l,aponta(R0['calf_'+l],B['calf_'+l].head_local,an0,kn,an)),('foot_'+l,Matrix.Translation(an)@rx.to_4x4()@R0['foot_'+l].to_3x3().to_4x4())):pb[nome].matrix=m;C.view_layer.update()
    pb['ball_'+l].matrix_basis=Matrix();C.view_layer.update();gira('ball_'+l,'X',-max(0,b)*.8)
def pulso(rol,ali):
    """mão direita com arma: rol roda o punho sobre o antebraço; ali leva a lâmina para o prolongamento do braço"""
    e=(pb['hand_r'].matrix.translation-pb['lowerarm_r'].matrix.translation).normalized();gira('lowerarm_r',e,rol*.45);gira('hand_r',e,rol*.55)
    k=(pb['index_01_r'].matrix.translation-pb['pinky_01_r'].matrix.translation).normalized();gira('hand_r',k.cross(e).normalized(),ali)
def corpo(g):
    """desce e avança a bacia, dobra o tronco e volta a pousar os pés. O que vai na mão acompanha."""
    pa=pb.get('pa');p0=pb['pelvis'].matrix.copy();pa0=pa.matrix.copy() if pa else None
    pb['pelvis'].matrix=Matrix.Translation(Vector((g('dx'),-g('df'),g('dz'))))@p0;C.view_layer.update()
    for o,e,n in(('pelvis','X','ox'),('pelvis','Z','oz'),('spine_01','X','ts'),('spine_02','Z','tz'),('head','X','th')):gira(o,e,g(n))
    for l,s in(('l',1),('r',-1)):gira('upperarm_'+l,'Y',s*g('a'+l+'_'));gira('upperarm_'+l,'X',g('b'+l+'_'));gira('lowerarm_'+l,'X',g('e'+l+'_'))
    if pa:pa.matrix=pb['pelvis'].matrix@p0.inverted()@pa0;C.view_layer.update()
    if g('livre')<.5:perna('l',g);perna('r',g)
# ---------------- golpes: cada um com armar, passo em frente, embate seguro uns instantes e recuperar
def passada(arma=.10,passo=.34,fundo=.13,avanca=.20,larg=.03,atras=.14,tronco=10,volta=.95,alto=.10):
    """passo do pé esquerdo para dentro do golpe; assenta no instante em que acerta"""
    e=dict(dz=-.02,df=0,ts=0,lf=.05,lz=0,lb=0,rf=-atras,rz=0,rb=8,lx=larg,rx=larg)
    return [(0,e),(.20,dict(dz=-.05,df=-arma,ts=-tronco*.7,lf=.05,lz=.01,lb=6,rf=-atras,rb=0)),(.31,dict(df=-arma*.2,dz=-.03,lf=passo*.62,lz=alto,lb=-10)),(.39,dict(lf=passo,lz=0,lb=-4)),(.42,dict(dz=-fundo,df=avanca,ts=tronco,lb=0,rb=26)),(.54,dict(dz=-fundo*1.12,df=avanca*1.06,ts=tronco*1.15,rb=30,lf=passo,lz=0)),(.76,dict(dz=-fundo*.5,df=avanca*.4,ts=tronco*.3,lf=passo*.7,lz=.05,rb=14)),(volta,dict(lf=.05,lz=0,lb=0)),(1.0,e)]
def par_de(f):   # a pose de repouso de cada figura vem do ficheiro dela
    s=open(f'{AQUI}/{f}.py').read();i=s.index('PAR=dict(');return eval(s[i+4:s.index('\n',i)])
def z0(f):return {**par_de(f),'px':0,'pz':par_de(f).get('pz',0),'sz':par_de(f).get('sz',0),'hz':par_de(f).get('hz',0),'salto':0,'dr':0}
BRACOS=None;TEMPO=lambda t:t;G=passada()
if Q=='viriato':   # falcata de cima para baixo, com as duas pernas a empurrar e o escudo a abrir caminho
    Z={**z0(Q),'ali':0};BRACOS=chaves([(0,Z),(.23,dict(px=-8,pz=-26,sz=-16,hz=20,s1=-6,ali=-10,ar=40,br=-168,er=-74,al=34,bl=-40,el=-84,hx=2)),(.40,dict(px=8,pz=16,sz=12,hz=-12,s1=20,ali=48,ar=26,br=-58,er=-8,al=58,bl=12,el=-60,hx=-12)),(.52,dict(px=12,pz=26,sz=16,hz=-18,s1=26,ali=44,ar=16,br=-22,er=-6,al=60,bl=18,el=-58,hx=-14)),(.76,dict(px=4,pz=20,sz=4,s1=12,ar=22,br=0,er=-34,hx=-4)),(1.0,Z)]);G=passada(.12,.42,.17,.24,.05,.18,7)
elif Q=='sebastiao':   # revés largo, à altura do peito, com o corpo todo a rodar
    Z={**z0(Q),'rol':0,'ali':0};BRACOS=chaves([(0,Z),(.24,dict(px=-2,pz=42,sz=24,hz=-46,s1=2,rol=-40,ali=20,ar=30,br=-74,er=-96,dr=-50,al=44,bl=10,el=-40)),(.40,dict(px=5,pz=20,sz=10,hz=-18,s1=9,rol=-75,ali=62,ar=10,br=-84,er=-14,dr=0,al=62,bl=26,el=-30)),(.53,dict(px=6,pz=-18,sz=-12,hz=16,s1=10,rol=-80,ali=60,ar=-18,br=-58,er=-8,dr=0,al=66,bl=30,el=-34)),(.76,dict(pz=-16,sz=-8,hz=10,ar=10,br=-10,er=-40)),(1.0,Z)]);G=passada(.06,.30,.10,.14,.04,.20,3,alto=.07)
elif Q=='caretos':   # salta para dentro do golpe com o cajado
    Z=z0(Q);BRACOS=chaves([(0,Z),(.24,dict(px=-10,pz=-30,sz=-18,hz=22,s1=-4,ar=50,br=-160,er=-86,al=60,bl=-60,el=-40)),(.40,dict(px=10,pz=22,sz=16,hz=-14,s1=26,ar=26,br=-54,er=-8,al=50,bl=20,el=-50)),(.54,dict(px=14,pz=34,sz=20,hz=-20,s1=32,ar=6,br=-12,er=-10,al=56,bl=30)),(.78,dict(pz=10,sz=4,ar=40,br=-4,er=-50)),(1.0,Z)])
    G=[(0,dict(dz=-.05,df=0,ts=0,lf=.12,lz=0,lb=0,rf=-.16,rz=0,rb=12,lx=.06,rx=.06)),(.16,dict(dz=-.17,df=-.06,rz=0,lz=0,rb=20)),(.29,dict(dz=.13,df=.08,lz=.26,rz=.24,lb=20,rb=34,lf=.16,rf=-.10)),(.40,dict(dz=-.17,df=.20,lz=0,rz=0,lb=0,rb=26,lf=.40,rf=-.14)),(.54,dict(dz=-.22,df=.22,lf=.40,rf=-.14)),(.78,dict(dz=-.10,df=.10,lf=.28,lz=.05)),(1.0,dict(dz=-.05,df=0,lf=.12,lz=0,rf=-.16,rb=12))]
elif Q=='mister':   # manda avançar com o braço todo e um passo firme
    Z=z0(Q);BRACOS=chaves([(0,Z),(.23,dict(px=-6,pz=-20,sz=-14,hz=16,s1=-5,ar=64,br=-120,er=-104,mr=.9)),(.40,dict(px=5,pz=18,sz=14,hz=-14,s1=9,ar=20,br=-84,er=-4,mr=.1)),(.60,dict(px=6,pz=20,sz=15,hz=-14,s1=10,ar=18,br=-82,er=-2,mr=.1,hx=-6)),(.82,dict(ar=34,br=-34,er=-40,pz=8)),(1.0,Z)]);G=passada(.06,.28,.07,.14,.02,.10,4,alto=.07)
elif Q=='craque':   # remate: mais balanço atrás e o corpo a sair do chão no fim
    Z=z0(Q);BRACOS=chaves([(0,{**Z,'fr':0,'fl':0}),(.24,dict(px=10,pz=24,s1=8,sz=-20,hz=8,hx=12,tr=54,cr=98,fr=30,tl=-30,cl=32,fl=0,tyr=14,tyl=-4,al=-34,ar=-4,bl=-52,br=42,el=-20,er=-34)),(.40,dict(px=-6,pz=-8,s1=12,sz=6,hx=14,tr=-34,cr=14,fr=34,tl=-14,cl=22,al=-18,ar=6,bl=18,br=-14,el=-30,er=-36,tyr=3,salto=0)),(.54,dict(px=-16,pz=-28,s1=22,sz=18,hx=4,tr=-98,cr=8,fr=26,tl=4,cl=6,al=6,ar=-6,bl=48,br=-64,el=-30,er=-24,salto=9)),(.72,dict(px=-2,pz=-8,sz=5,tr=-40,cr=44,fr=8,tl=-12,cl=26,al=24,ar=20,salto=0)),(1.0,{**Z,'fr':0,'fl':0})]);G=[(0,dict(livre=1)),(1.0,dict(livre=1))]
elif Q=='padeira':G=passada(.08,.26,.10,.14,.05,.16,8,alto=.06);G=[(t,{**d,**({'oz':x} if x is not None else {})}) for (t,d),x in zip(G,(0,-14,None,None,10,20,None,None,0))]   # a pá leva o corpo atrás
elif Q=='fadista':G=[(0,dict(dz=-.01,df=0,ts=0,th=0,lf=.03,rf=-.04,lz=0,rz=0,rb=0)),(.22,dict(dz=.0,df=-.05,ts=-9,th=-6)),(.32,dict(lf=.10,lz=.04)),(.41,dict(dz=-.07,df=.09,ts=11,th=6,lf=.17,lz=0,rb=14)),(.58,dict(dz=-.075,df=.10,ts=12,th=4,rb=16)),(.80,dict(lf=.12,lz=.03,ts=3)),(1.0,dict(dz=-.01,df=0,ts=0,th=0,lf=.03,lz=0,rb=0))]
elif Q=='zepovinho':G=passada(.08,.30,.10,.16,.04,.14,7)
elif Q=='forcados':G=passada(.10,.40,.16,.24,.05,.18,5)
elif Q=='varina':G=passada(.06,.22,.06,.10,.04,.12,3,alto=.05)
elif Q=='baleeiro':G=passada(.10,.40,.13,.22,.04,.18,6)
elif Q=='adamastor':   # sobe em bicos dos pés, cai com o corpo todo e fica com os punhos no chão
    TEMPO=lambda t:t if t<.40 else (.40+(t-.40)*.62 if t<.62 else .5364+(t-.62)*1.22)
    G=[(0,dict(dz=-.03,df=0,ts=0,lf=.06,rf=-.06,lz=0,rz=0,lb=0,rb=0,lx=.05,rx=.05,bl_=0,br_=0,th=0)),(.24,dict(dz=.05,df=-.09,ts=-12,lb=16,rb=22,bl_=-14,br_=-14)),(.32,dict(lz=.09,lf=.20)),(.40,dict(dz=-.22,df=.20,ts=24,th=-22,lf=.32,lz=0,lb=0,rb=18,bl_=12,br_=12)),(.56,dict(dz=-.27,df=.22,ts=29,th=-26,lf=.32,rb=22,bl_=16,br_=16)),(.80,dict(dz=-.10,df=.08,ts=8,th=-8,lf=.18,lz=.05,rb=8,bl_=4,br_=4)),(1.0,dict(dz=-.03,df=0,ts=0,th=0,lf=.06,lz=0,rb=0,bl_=0,br_=0))]
# ---------------- aterragem: cai com os joelhos encolhidos, toca no chão aos CHAO segundos e amortece
pesa={'adamastor':1.25,'fadista':.55,'mister':.7,'padeira':.8,'varina':.75}.get(Q,1.);br=0 if Q in('padeira','fadista','varina','baleeiro') else 1
H=[(0,dict(dz=0,df=0,ts=4,lz=.20*pesa,rz=.13*pesa,lb=30,rb=38,lf=.12,rf=-.05,lx=.04,rx=.04,al_=-44*br,ar_=-34*br)),(CHAO-.16,dict(dz=.02,ts=8,lz=.12*pesa,rz=.08*pesa,lb=26,rb=30,al_=-52*br,ar_=-42*br)),(CHAO,dict(dz=.0,ts=8,lz=0,rz=0,lb=8,rb=10,lf=.12,rf=-.08)),(CHAO+.10,dict(dz=-.27*pesa,df=.04,ts=26*pesa,th=-14*pesa,lb=0,rb=16,al_=8*br,ar_=8*br)),(CHAO+.16,dict(dz=-.24*pesa,ts=22*pesa,al_=6*br,ar_=6*br)),(1.0,dict(dz=-.05,df=0,ts=3,th=0,lf=.08,rf=-.06,lb=0,rb=4,al_=0,ar_=0))]
def grava(nome,base,ks):
    f=chaves(ks);A=bpy.data.actions.new(nome);A.use_fake_user=True;poses=[]
    for i in range(N+1):
        t=i/N;ad.action=None;base(t);d=f(t);corpo(lambda k:d.get(k,0));poses.append({q.name:q.matrix_basis.copy() for q in pb})
    ad.action=A;ant={}
    for i,p in enumerate(poses):
        for q in pb:
            q.rotation_mode='QUATERNION';l,w,s=p[q.name].decompose()
            if q.name in ant and w.dot(ant[q.name])<0:w=-w
            ant[q.name]=w;q.location=l;q.rotation_quaternion=w;q.keyframe_insert('rotation_quaternion',frame=i)
            if q.name in('pelvis','pa'):q.keyframe_insert('location',frame=i)
    return A
def golpe(t):
    if BRACOS:
        d=BRACOS(t);mov.pose(lambda k,pad=0:d.get(k,pad))
        for n in DEDOS:pb[n].matrix_basis=par[n]
        C.view_layer.update()
        if 'ali' in d:pulso(d.get('rol',0),d['ali'])
        if Q=='mister':   # a mão da prancheta não larga o que tem
            for n in('upperarm_l','lowerarm_l','hand_l'):pb[n].matrix_basis=par[n]
            C.view_layer.update()
    else:
        x=max(0,min(60,TEMPO(t)*60));i=min(59,int(x));k=x-i;poe({n:orig[i][n].lerp(orig[i+1][n],k) for n in par})
feitas=[('atacar',grava('atacar_n',golpe,G)),('aterrar',grava('aterrar_n',lambda t:poe(par),H))]
for nome,A in feitas:
    f=f'{SAI}/golpe_{Q}_{nome}.glb';ad.action=A;ad.action_slot=A.slots[0]
    bpy.ops.object.select_all(action='DESELECT');arm.select_set(True);C.view_layer.objects.active=arm
    bpy.ops.export_scene.gltf(filepath=f,use_selection=True,export_yup=True,export_animations=True,export_animation_mode='ACTIVE_ACTIONS',export_force_sampling=True,export_optimize_animation_size=False,export_rest_position_armature=True)
    nj,nb=le_glb(f);assert len(nj['animations'])==1,[a['name'] for a in nj['animations']]
    for su in('','_perto'):troca(GENTE+Q+su+'.glb',nj,nb,nome)
print('guardado',Q)
