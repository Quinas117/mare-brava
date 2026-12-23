import sys;sys.path.insert(0,'/home/user/amostra/ferr')
import bpy;bpy.ops.wm.read_factory_settings(use_empty=True)
from humano import *
import humano
_m=humano.malha
def _leve(n,v,f,u,i,j,w,a,s=1):return _m(n,v,f,u,i,j,w,a,0)
humano.malha=_leve
S=SAI
def recor(nome,cor,forca=1.0):
    im=np.asarray(Image.open(A+'textures/'+nome).convert('RGBA'),np.float32)/255;l=im[...,:3].mean(2,keepdims=True);m=im[...,3:]>.3
    l=l/np.median(l[m]);im=im.copy();im[...,:3]=(np.array(cor)*l.clip(.35,2.2)).clip(0,1);p=S+'cor_'+os.path.splitext(nome)[0]+'.png';Image.fromarray((im*255).astype(np.uint8)).save(p);return p
def comuns(p,cab):
    poe(p.pele,mat('pele_'+p.nome,tex=S+p.nome+'_pele.png',nor=S+p.nome+'_pele_n.png',rug=.48,relevo=.6,dupla=False))
    for k,o in p.itens.items():
        if k=='low-poly':poe(o,mat('olhos_'+p.nome,tex=imagem('eye_%s.jpg'%p.olhos),rug=.08))
        elif k in('teeth_front','tongue01'):poe(o,mat(k,tex=imagem(o['tex']),rug=.35))
        elif k.startswith('eyelash'):poe(o,mat('pestanas',tex=recor(o['tex'],(.02,.015,.01)),alfa=True,rug=.8))
        elif o['corte']:poe(o,mat('cabelo_'+k,tex=recor(o['tex'],cab),alfa=True,rug=.85))
def chao(p,ate=0.0):
    bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();z=9
    for o in p.arm.children:
        if o.hide_render:continue
        e=o.evaluated_get(d);m=e.to_mesh();z=min(z,min((e.matrix_world@v.co).z for v in m.vertices));e.to_mesh_clear()
    p.arm.location.z+=ate-z
def ossos(p,n):return p.arm.data.bones[n]
def fecha(p,l,quanto):
    s=1 if l=='l' else -1;b=lambda n:ossos(p,n+'_'+l).head_local.copy()
    h=b('hand');F0=((b('index_01')+b('pinky_01'))/2-h).normalized();K0=(b('index_01')-b('pinky_01'));K0=(K0-K0.dot(F0)*F0).normalized();N0=F0.cross(K0);
    if N0.dot(Vector((-.5*s,0,-.7)))<0:N0=-N0
    eixo=F0.cross(N0)
    hp=p.arm.pose.bones['hand_'+l];R=(hp.matrix.to_3x3()@ossos(p,'hand_'+l).matrix_local.to_3x3().inverted());ex=(R@eixo).normalized()
    for k,g in enumerate(quanto):
        for d in('index','middle','ring','pinky'):roda(p,f'{d}_0{k+1}_{l}',ex,g)
    ep=(R@(F0+N0*1.2)).normalized().cross((R@N0).normalized())
    roda(p,'thumb_01_'+l,ex,quanto[0]*.35);roda(p,'thumb_02_'+l,ex,quanto[1]*.4);return F0,K0,N0
def agarra(p,l,G,eixo,polo):
    s=1 if l=='l' else -1;b=lambda n:ossos(p,n+'_'+l).head_local.copy();h=b('hand')
    F0=((b('index_01')+b('pinky_01'))/2-h).normalized();K0=b('index_01')-b('pinky_01');K0=(K0-K0.dot(F0)*F0).normalized();N0=F0.cross(K0);sg=1
    if N0.dot(Vector((-.5*s,0,-.7)))<0:N0=-N0;sg=-1
    K=Vector(eixo).normalized();t=bpy.data.objects.new('t',None);q=bpy.data.objects.new('q',None)
    for o in(t,q):bpy.context.collection.objects.link(o)
    q.location=polo;c=p.arm.pose.bones['lowerarm_'+l].constraints.new('IK');c.target=t;c.pole_target=q;c.chain_count=2;c.pole_angle=0
    W=Vector(G)
    melhor=None
    for ang in(0,90,180,-90):   # o eixo do polo depende do osso: fica o que põe o cotovelo mais perto do polo
        c.pole_angle=math.radians(ang);t.location=W;bpy.context.view_layer.update();e=(p.arm.pose.bones['lowerarm_'+l].head-q.location).length
        if melhor is None or e<melhor[0]:melhor=(e,ang)
    c.pole_angle=math.radians(melhor[1])
    for _ in range(6):
        t.location=W;bpy.context.view_layer.update();D=(p.arm.pose.bones['lowerarm_'+l].tail-p.arm.pose.bones['lowerarm_'+l].head).normalized()
        F=(D-D.dot(K)*K).normalized();N=F.cross(K)*sg;W=Vector(G)-F*.082-N*.03
    ms={n:p.arm.pose.bones[n+'_'+l].matrix.copy() for n in('upperarm','lowerarm')}
    p.arm.pose.bones['lowerarm_'+l].constraints.remove(c)
    for n in('upperarm','lowerarm'):p.arm.pose.bones[n+'_'+l].matrix=ms[n];bpy.context.view_layer.update()
    M0=Matrix((F0,K0,N0)).transposed();M=Matrix((F,K,N)).transposed();R=M@M0.inverted();hb=p.arm.pose.bones['hand_'+l]
    hb.matrix=Matrix.Translation(hb.matrix.translation)@(R@ossos(p,'hand_'+l).matrix_local.to_3x3()).to_4x4();bpy.context.view_layer.update()
    fecha(p,l,(62,78,45))
