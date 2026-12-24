"""Poses e animações do esqueleto. Cada pose é um dicionário de ângulos em graus.
px pz: bacia; s1 s2 sz: tronco; hx hz: cabeça; por lado (l esquerdo, r direito): t coxa, c joelho, f pé, ty afastar a perna,
a braço ao lado, b braço para a frente, e cotovelo, m mão fechada (0 a 1). salto, recua e baixa em centímetros."""
import math,bpy
from mathutils import Vector,Matrix
from humano import roda
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
sen=lambda t,f=0:math.sin(2*math.pi*(t+f))
cos_=lambda t:math.cos(2*math.pi*t)
def curva(ks,t,nome,pad=0):
    v=[(k[0],k[1][nome]) for k in ks if nome in k[1]]
    if not v:return pad
    if t<=v[0][0]:return v[0][1]
    if t>=v[-1][0]:return v[-1][1]
    i=min(max(j for j in range(len(v)) if v[j][0]<=t),len(v)-2);p0=v[max(0,i-1)];p1,p2=v[i],v[i+1];p3=v[min(len(v)-1,i+2)];h=p2[0]-p1[0];u=(t-p1[0])/h
    m1=(p2[1]-p0[1])/(p2[0]-p0[0]) if i>0 else 0;m2=(p3[1]-p1[1])/(p3[0]-p1[0]) if i+2<len(v) else 0
    if (p2[1]-p1[1])*(p1[1]-p0[1])<=0:m1=0
    if (p3[1]-p2[1])*(p2[1]-p1[1])<=0:m2=0
    return (2*u**3-3*u*u+1)*p1[1]+(u**3-2*u*u+u)*h*m1+(-2*u**3+3*u*u)*p2[1]+(u**3-u*u)*h*m2
def chaves(ks):
    nomes={n for k in ks for n in k[1]};return lambda t:{n:curva(ks,t,n) for n in nomes}
class Movimentos:
    """anim: nome -> (função do tempo que dá a pose, duração). depois(g): acertos próprios da figura, como agarrar um objeto."""
    def __init__(s,b,fecha,anim=None,depois=None,fps=30):
        s.b=b;s.p=b.p;s.pb=b.arm.pose.bones;s.fecha=fecha;s.anim=anim or {};s.depois=depois;s.fps=fps;s.rep={n:b.arm.data.bones[n].head_local.copy() for n in('foot_l','foot_r','ball_l','ball_r')};b.mov=s;bpy.context.scene.render.fps=fps   # sem isto o .glb sai com os tempos errados
        for q in s.pb:q.rotation_mode='QUATERNION'
    def limpa(s):
        for q in s.pb:q.matrix_basis=Matrix()
        bpy.context.view_layer.update()
    def mudar(s,osso,v):
        q=s.pb[osso];M=q.matrix.copy();M.translation+=Vector(v);q.matrix=M;bpy.context.view_layer.update()
    def pose(s,g):
        s.limpa()
        def r(o,e,n,k=1,d=0):
            v=k*g(n,d)
            if abs(v)>.01:roda(s.p,o,e,v)
        r('pelvis',X,'px');r('pelvis',Z,'pz');r('pelvis',Y,'py');r('spine_01',X,'s1');r('spine_02',X,'s2');r('spine_02',Z,'sz');r('spine_03',Z,'sz');r('neck_01',Z,'hz');r('head',X,'hx');r('head',Z,'hz')
        for l,k in(('l',1),('r',-1)):
            r('thigh_'+l,Y,'ty'+l,-k,2);r('thigh_'+l,X,'t'+l);r('calf_'+l,X,'c'+l);r('foot_'+l,X,'f'+l)
            r('upperarm_'+l,Y,'a'+l,k,34);r('upperarm_'+l,X,'b'+l);r('lowerarm_'+l,X,'e'+l,1,-20);r('lowerarm_'+l,Z,'d'+l,k);q=g('m'+l,.45);s.fecha(s.p,l,(62*q,78*q,48*q))
        dz=min(s.pb[n].head.z-s.rep[n].z for n in s.rep)
        if g('deita',0)<.01:s.mudar('pelvis',(0,0,-dz+g('salto',0)/100))
        else:s.mudar('pelvis',(0,g('recua',0)/100,g('baixa',0)/100))
        if s.depois:s.depois(g)
    def grava(s,extra=()):
        ad=s.b.arm.animation_data_create();moveis=('pelvis',)+tuple(extra);ac={}
        for n,(f,dur) in s.anim.items():
            A=bpy.data.actions.new(n);ad.action=A;q=round(dur*s.fps);ant={}
            for i in range(q+1):
                t=dur*i/q;d=f(t)
                if n=='cair':d['deita']=1
                s.pose(lambda k,pad=0:d.get(k,pad))
                for o in s.pb:
                    w=o.rotation_quaternion.copy()
                    if o.name in ant and w.dot(ant[o.name])<0:o.rotation_quaternion=-w
                    ant[o.name]=o.rotation_quaternion.copy();o.keyframe_insert('rotation_quaternion',frame=t*s.fps)
                    if o.name in moveis:o.keyframe_insert('location',frame=t*s.fps)
            ac[n]=A
        ad.action=ac['parado'];return ac
# queda comum a quem anda de mãos livres
def queda(par,mao=.4):
    return chaves([(0,{**par,'px':0,'pz':0,'recua':0,'baixa':0}),(.22,dict(px=14,s1=20,tl=-40,cl=66,tr=-30,cr=72,recua=2,baixa=-14,hx=16)),(.55,dict(px=-46,pz=10,s1=14,tl=-64,cl=78,tr=-46,cr=70,al=0,ar=-6,bl=-30,br=-40,el=-22,er=-18,recua=34,baixa=-62,hx=20)),(.85,dict(px=-84,pz=16,s1=4,tl=-26,cl=44,tr=-8,cr=22,al=-26,ar=-34,bl=6,br=10,el=-14,er=-20,recua=48,baixa=-84,hx=-4,hz=14)),(1.1,dict(px=-87,pz=16,s1=0,tl=-20,cl=38,tr=0,cr=8,al=-24,ar=-34,bl=14,br=14,el=-10,er=-16,recua=48,baixa=-86,hx=-6,hz=20))])
