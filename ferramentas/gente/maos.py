"""Mãos que agarram: os dedos fecham até tocarem no objeto e o polegar dá a volta por cima. Serve as pessoas de gente.py.
As funções recebem p, com p.arm (o esqueleto). l é o lado, 'l' ou 'r'. Direções e pontos em metros, no referencial do esqueleto."""
import bpy,math
from mathutils import Vector,Matrix
DEDOS=('index','middle','ring','pinky');GROSSO=(.0095,.0085,.0075)   # meia espessura de cada falange
_v=lambda:bpy.context.view_layer.update()
def repouso(p,l):
    """mão em repouso: pulso, direção dos dedos, lado do polegar, lado da palma"""
    s=1 if l=='l' else -1;q=lambda n:p.arm.data.bones[n+'_'+l].head_local.copy();h=q('hand');F=((q('index_01')+q('pinky_01'))/2-h).normalized();K=q('index_01')-q('pinky_01');K=(K-K.dot(F)*F).normalized();N=F.cross(K)
    return h,F,K,(-N if N.dot(Vector((-.5*s,0,-.7)))<0 else N)
def agora(p,l):
    h,F,K,N=repouso(p,l);o='hand_'+l;R=p.arm.pose.bones[o].matrix.to_3x3()@p.arm.data.bones[o].matrix_local.to_3x3().inverted();return p.arm.pose.bones[o].matrix.translation.copy(),(R@F).normalized(),(R@K).normalized(),(R@N).normalized()
def _gira(q,R):M=q.matrix.copy();h=M.translation.copy();q.matrix=Matrix.Translation(h)@R.to_4x4()@Matrix.Translation(-h)@M;_v()
def _abre(p,l):
    for q in p.arm.pose.bones:
        if q.name.endswith('_'+l) and any(d in q.name for d in(*DEDOS,'thumb')):q.matrix_basis=Matrix()
    _v()
def braco(p,l,pulso,F,N,polo):
    """leva o pulso ao sítio, com os dedos em F e a palma virada para N; o cotovelo fica do lado do polo"""
    pb=p.arm.pose.bones;B=p.arm.data.bones;S=pb['upperarm_'+l].matrix.translation.copy();P=Vector(pulso);F=Vector(F).normalized();N=Vector(N);N=(N-N.dot(F)*F).normalized()
    s0,e0,h0=(B[n+l].head_local for n in('upperarm_','lowerarm_','hand_'));a=(e0-s0).length;b=(h0-e0).length;D=P-S;L=min(D.length,(a+b)*.985);D.normalize();P=S+D*L
    x=(a*a-b*b+L*L)/(2*L);y=math.sqrt(max(0,a*a-x*x));u=Vector(polo)-S;u=(u-u.dot(D)*D).normalized();E=S+D*x+u*y
    def aponta(o,h,t,t0):
        M0=B[o].matrix_local;q=(t0-B[o].head_local).rotation_difference(t-h).to_matrix();pb[o].matrix=Matrix.Translation(h)@(q@M0.to_3x3()).to_4x4();_v()
    aponta('upperarm_'+l,S,E,e0);aponta('lowerarm_'+l,E,P,h0)
    _,F0,_,N0=repouso(p,l);R0=Matrix((F0,N0,F0.cross(N0))).transposed();R=Matrix((F,N,F.cross(N))).transposed()@R0.inverted();RH=R@B['hand_'+l].matrix_local.to_3x3()
    # o antebraço acompanha metade da volta do pulso, para a manga e a pele não se torcerem todas no mesmo sítio
    eixo=(P-E).normalized();RA=pb['lowerarm_'+l].matrix.to_3x3()@B['lowerarm_'+l].matrix_local.to_3x3().inverted();q=(R@RA.inverted()).to_quaternion();ang=2*math.atan2(Vector((q.x,q.y,q.z)).dot(eixo),q.w);ang=(ang+math.pi)%(2*math.pi)-math.pi
    _gira(pb['lowerarm_'+l],Matrix.Rotation(ang*.55,3,eixo));pb['hand_'+l].matrix=Matrix.Translation(P)@RH.to_4x4();_v()
def _ponta(p,o):   # fim da última falange: o osso de repouso não o diz com rigor, por isso vai pela falange anterior
    q=p.arm.pose.bones;k=q[o];a=k.parent.matrix.translation;h=k.matrix.translation;B=p.arm.data.bones;d0=(B[o].head_local-B[k.parent.name].head_local);R=k.matrix.to_3x3()@B[o].matrix_local.to_3x3().inverted();return h+(R@d0).normalized()*d0.length*.85
def polegar(p,l,alvo,passos=14,forca=.45):
    """leva a ponta do polegar ao alvo, junta a junta"""
    pb=p.arm.pose.bones
    for _ in range(passos):
        for k,f in((3,.5),(2,.8),(1,1.)):
            q=pb[f'thumb_0{k}_{l}'];h=q.matrix.translation;t=_ponta(p,f'thumb_03_{l}');r=(t-h).rotation_difference(Vector(alvo)-h);e,a=r.to_axis_angle();a=min(a*forca*f,math.radians(8));_gira(q,Matrix.Rotation(a,3,e))
def fecha_em(p,l,c,e,r,maximo=(88,105,70),thumb=True,folga=0):
    """fecha os dedos à volta de um cabo: centro c, direção e, raio r"""
    pb=p.arm.pose.bones;c=Vector(c);e=Vector(e).normalized();_abre(p,l);_,F,K,N=agora(p,l);ex=F.cross(N).normalized();d_=lambda x:((x-c)-(x-c).dot(e)*e).length
    for d in DEDOS:
        for k in range(3):
            o=f'{d}_0{k+1}_{l}';q=pb[o];tot=0;mais=r+GROSSO[k]+folga
            def longe():
                a=q.matrix.translation;b=pb[f'{d}_0{k+2}_{l}'].matrix.translation if k<2 else _ponta(p,o);return min(d_(a.lerp(b,t)) for t in(.35,.6,.85,1.))
            ant=longe()
            while tot<maximo[k]:
                _gira(q,Matrix.Rotation(math.radians(4),3,ex));tot+=4;x=longe()
                if x<mais and x<ant:_gira(q,Matrix.Rotation(math.radians(-4),3,ex));break
                ant=x
    if thumb:
        a=pb[f'index_02_{l}'].matrix.translation;b=pb[f'index_03_{l}'].matrix.translation;m=a.lerp(b,.55);u=(m-c)-(m-c).dot(e)*e;polegar(p,l,m+u.normalized()*.017-e*0)
GUARDA={}   # dedos já fechados: a mão agarra sempre da mesma maneira, só o braço muda de quadro para quadro
def dedos(p,l,chave,faz):
    nomes=[o.name for o in p.arm.pose.bones if o.name.endswith('_'+l) and any(d in o.name for d in(*DEDOS,'thumb'))]
    if (l,chave) not in GUARDA:faz();GUARDA[l,chave]={o:p.arm.pose.bones[o].matrix_basis.copy() for o in nomes}
    for o in nomes:p.arm.pose.bones[o].matrix_basis=GUARDA[l,chave][o]
    _v()
def agarra_em(p,l,c,e,r,polo,F=None,entra=.078,**k):
    """agarra um cabo: a palma encosta-se a ele e os dedos fecham. e aponta para o lado do polegar. Sem F, a mão segue o antebraço"""
    c=Vector(c);K=Vector(e).normalized();pb=p.arm.pose.bones;_,F0,K0,N0=repouso(p,l);sg=1 if F0.cross(K0).dot(N0)>0 else -1;f=F;D=(c-pb['upperarm_'+l].matrix.translation).normalized() if F is None else Vector(F)
    for _ in range(6 if F is None else 1):
        G=(D-D.dot(K)*K).normalized();N=G.cross(K)*sg;P=c-G*entra-N*(r+.017);braco(p,l,P,G,N,polo)
        if F is None:D=pb['hand_'+l].matrix.translation-pb['lowerarm_'+l].matrix.translation
    dedos(p,l,('cabo',r,entra),lambda:fecha_em(p,l,c,K,r,**k))
def solta(p,l,curva=1.,abre=3):
    """mão descontraída: os dedos dobram um pouco mais do indicador para o mindinho e o polegar repousa ao lado do indicador"""
    pb=p.arm.pose.bones;_abre(p,l);_,F,K,N=agora(p,l);ex=F.cross(N).normalized()
    for i,d in enumerate(DEDOS):
        for k,g in enumerate((20+6*i,28+5*i,16+3*i)):_gira(pb[f'{d}_0{k+1}_{l}'],Matrix.Rotation(math.radians(g*curva),3,ex))
    a=pb[f'index_02_{l}'].matrix.translation;m=pb[f'index_01_{l}'].matrix.translation;polegar(p,l,m.lerp(a,.75)+K*.016+N*.022)
def fecho(cabos={},curva=1.):
    """para Movimentos: a mão que leva um objeto de na_mao() (raio do punho em cabos) fecha à volta dele; a outra fica descontraída"""
    def f(p,l,g):
        q=round(g[0]/62,2)
        if l in cabos:
            def faz():h,F,K,N=agora(p,l);fecha_em(p,l,h+F*.082+N*.03,K,cabos[l])
            dedos(p,l,'punho',faz)
        else:dedos(p,l,('solta',q),lambda:solta(p,l,curva*min(1.25,.55+q)))
    return f
PLACA=.0165   # a que distância dos ossos da mão, para o lado da palma, passa a face de trás de uma placa segura pela beira
def segura_placa(p,l,beira=.052,grossura=.011):
    """placa segura pela beira de baixo: os dedos direitos por trás e o polegar pela frente"""
    pb=p.arm.pose.bones;_abre(p,l);h,F,K,N=agora(p,l);ex=F.cross(N).normalized()
    for d in DEDOS:   # endireita cada dedo até ficar encostado à placa
        for k in range(3):
            q=pb[f'{d}_0{k+1}_{l}'];a=q.matrix.translation;t=pb[f'{d}_0{k+2}_{l}'].matrix.translation if k<2 else _ponta(p,q.name);u=(t-a).normalized();falta=(PLACA-GROSSO[k])-(a-h).dot(N);sobe=max(-.35,min(.35,falta/(t-a).length));w=(F*math.sqrt(1-sobe*sobe)+N*sobe+K*u.dot(K)*.6).normalized();_gira(q,u.rotation_difference(w).to_matrix())
    polegar(p,l,h+F*(beira+.050)+K*.018+N*(PLACA+grossura+.009),passos=24)
