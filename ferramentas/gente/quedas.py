"""Quedas das pessoas e do Adamastor (e, no fim, do Galo e da Caravela): caem para trás sem entrar no chão, os braços acabam pousados e o que levam na mão ou na cabeça solta-se e cai ao lado.
Uso: quedas.py [carta ...]. Troca a animação "cair" em realista/gente/<carta>.glb (o modelo das partidas), sem tocar no resto do ficheiro. Só precisa de numpy.
Correr no fim, depois de gerar a figura, de andar.py e de golpes.py; pode correr as vezes que for preciso. As medidas saem dos vértices: em cada imagem procura-se a altura em que cada parte toca no chão.
As peças que não têm osso próprio ganham um ("solta_..."), filho do osso que as levava: nas outras animações não se nota."""
import sys,os,math,numpy as np
AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
from glb import le_glb,arruma
GENTE=AQUI+'/../../realista/gente/';FPS=30;DURA=1.1
T_={5121:np.uint8,5123:np.uint16,5125:np.uint32,5126:np.float32};N_={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
# x para a esquerda da figura, y para cima, z para a frente. Ela cai de costas, com a cabeça para -z.
# peça: (osso que tem agora, osso novo ou o próprio, larga, pousa, sítio no chão (x, z), rumo em graus, face para cima: 'cima' mantém a de cima, 'frente' ou 'tras' vira para cima a que no repouso olha para esse lado, None escolhe a mais perto)
PECAS={'viriato':[('hand_r','solta_espada',.30,.66,(-1.02,.10),62,None),('lowerarm_l','solta_escudo',.40,.80,(1.08,-.30),20,'frente')],
 'sebastiao':[('hand_r','solta_espada',.30,.66,(-1.04,.12),60,None)],
 'mister':[('hand_l','solta_prancheta',.26,.70,(1.00,.05),25,'tras')],
 'fadista':[('spine_03','solta_guitarra',.26,.68,(-.95,.05),72,'frente')],
 'caretos':[('hand_r','solta_cajado',.28,.66,(-.98,.10),68,None)],
 'zepovinho':[('head','solta_chapeu',.26,.72,(-.50,-1.42),30,'cima')],
 'varina':[('canastra','canastra',.10,.60,(.52,-1.50),20,'cima')],
 'padeira':[('pa','pa',.22,.64,(-.92,.10),70,None)],
 'baleeiro':[('arpao','arpao',.28,.68,(-1.02,.05),66,None)]}
SAIAS=('padeira','varina','fadista')          # pernas mais juntas
ESTICA=(*SAIAS,'mister')                      # as duas pernas direitas no fim, para a saia ou o casaco assentarem
PESSOAS=('craque','viriato','padeira','sebastiao','mister','caretos','fadista','adamastor','zepovinho','forcados','varina','baleeiro')
DEDOS=('index','middle','ring_','pinky','thumb')
# ---------------- contas
norm=lambda v:v/max(1e-9,np.linalg.norm(v))
def eixo(e,g):
    e=norm(np.asarray(e,float));a=math.radians(g);K=np.array([[0,-e[2],e[1]],[e[2],0,-e[0]],[-e[1],e[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
def leva(a,b):
    """a rotação mais curta que leva a direção a para b"""
    a,b=norm(a),norm(b);c=np.cross(a,b);s=np.linalg.norm(c);d=a@b
    if s<1e-7:return np.eye(3) if d>0 else eixo(np.cross(a,(1,0,0) if abs(a[0])<.9 else (0,1,0)),180)
    return eixo(c,math.degrees(math.atan2(s,d)))
def quat(R):
    m=R;t=np.trace(m)
    if t>0:s=math.sqrt(t+1)*2;q=((m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,s/4)
    else:
        i=int(np.argmax(np.diag(m)));j,k=(i+1)%3,(i+2)%3;s=math.sqrt(max(1e-12,1+m[i,i]-m[j,j]-m[k,k]))*2;q=[0,0,0,(m[k,j]-m[j,k])/s];q[i]=s/4;q[j]=(m[j,i]+m[i,j])/s;q[k]=(m[k,i]+m[i,k])/s
    q=np.array(q);return q/np.linalg.norm(q)
def rot(q):
    x,y,z,w=q/np.linalg.norm(q);return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def meio(A,B,k):
    """entre duas rotações"""
    a,b=quat(A),quat(B);d=a@b
    if d<0:b,d=-b,-d
    if d>.9995:return rot(a+(b-a)*k)
    o=math.acos(d);return rot((math.sin((1-k)*o)*a+math.sin(k*o)*b)/math.sin(o))
def m4(R,t):M=np.eye(4);M[:3,:3]=R;M[:3,3]=t;return M
def suave(a,b,t):x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def curva(ks,t):
    """passa pelos pontos (tempo, valor) sem os ultrapassar"""
    if t<=ks[0][0]:return np.asarray(ks[0][1],float)
    for i in range(len(ks)-1):
        (a,p),(b,q)=ks[i],ks[i+1]
        if t<=b:
            p,q=np.asarray(p,float),np.asarray(q,float);h=b-a;u=(t-a)/h
            def inc(j):
                if j<=0 or j>=len(ks)-1:return np.zeros_like(p)
                e=(np.asarray(ks[j][1],float)-ks[j-1][1])/(ks[j][0]-ks[j-1][0]);f=(np.asarray(ks[j+1][1],float)-ks[j][1])/(ks[j+1][0]-ks[j][0]);return np.where(e*f<=0,0,2*e*f/np.where(np.abs(e+f)<1e-9,1,e+f))
            return (2*u**3-3*u*u+1)*p+(u**3-2*u*u+u)*h*inc(i)+(-2*u**3+3*u*u)*q+(u**3-u*u)*h*inc(i+1)
    return np.asarray(ks[-1][1],float)
# ---------------- a figura
class Figura:
    def __init__(s,ficheiro):
        s.f=ficheiro;s.j,b=le_glb(ficheiro);s.b=bytearray(b[:s.j['buffers'][0]['byteLength']])
    def le(s,i):
        a=s.j['accessors'][i];v=s.j['bufferViews'][a['bufferView']];n=N_[a['type']];return np.frombuffer(bytes(s.b),T_[a['componentType']],a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n).copy()
    def poe(s,x,tipo,**mais):
        s.b.extend(b'\0'*(-len(s.b)%4));s.j['bufferViews'].append(dict(buffer=0,byteOffset=len(s.b),byteLength=x.nbytes));s.b.extend(x.tobytes());s.j['accessors'].append(dict(bufferView=len(s.j['bufferViews'])-1,componentType={v:k for k,v in T_.items()}[x.dtype.type],count=len(x),type=tipo,**mais));return len(s.j['accessors'])-1
    def prepara(s):
        nos=s.j['nodes'];s.no={n.get('name'):i for i,n in enumerate(nos)};s.pai={c:i for i,n in enumerate(nos) for c in n.get('children',[])}
        L=lambda n:m4(rot(np.array(n.get('rotation',(0,0,0,1.)))),n.get('translation',(0,0,0)))
        s.L0=[L(n) for n in nos];s.ordem=[]
        def desce(i):
            s.ordem.append(i)
            for c in nos[i].get('children',[]):desce(c)
        for r in range(len(nos)):
            if r not in s.pai:desce(r)
        sk=s.j['skins'][0];s.jn=sk['joints'];s.IB=s.le(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float);s.R0={i:np.linalg.inv(s.IB[k]) for k,i in enumerate(s.jn)}   # repouso
        P,J,W,D=[],[],[],[]
        for m in s.j['meshes']:
            for p in m['primitives']:
                if s.j['materials'][p['material']]['name'].startswith(('fio','pestana')):continue
                A=p['attributes'];P.append(s.le(A['POSITION']));J.append(s.le(A['JOINTS_0']).astype(int));W.append(s.le(A['WEIGHTS_0']))
        s.P,s.J,s.W=(np.concatenate(v).astype(float) if k!=1 else np.concatenate(v) for k,v in enumerate((P,J,W)));s.W/=s.W.sum(1,keepdims=True);s.D=np.array(s.jn)[s.J[np.arange(len(s.J)),s.W.argmax(1)]]
        s.H=np.c_[s.P,np.ones(len(s.P))];s.nome={i:nos[i].get('name') for i in range(len(nos))}
    def solta(s,osso,novo):
        """dá osso próprio às peças que estão todas presas a um só osso (menos a pele e o cabelo)"""
        s.prepara()
        if novo in s.no:return
        nos=s.j['nodes'];pai=s.no[osso];k=s.jn.index(pai);nos.append(dict(name=novo));i=len(nos)-1;nos[pai].setdefault('children',[]).append(i);sk=s.j['skins'][0]
        ib=s.le(sk['inverseBindMatrices']);sk['inverseBindMatrices']=s.poe(np.r_[ib,ib[k:k+1]],'MAT4');sk['joints'].append(i);n=len(sk['joints'])-1
        for m in s.j['meshes']:
            for p in m['primitives']:
                mat=s.j['materials'][p['material']]['name']
                A=p['attributes']
                if mat=='pele' and osso=='head':   # a careca não fica à sombra do chapéu que já lá não está
                    v=s.le(A['POSITION']);C=s.le(A['COLOR_0']);z=s.H[s.D==pai][:,1].max()-.10;C[:,3]=np.maximum(C[:,3],(np.clip((v[:,1]-z)/.03,0,1)*.88*np.iinfo(C.dtype).max).astype(C.dtype));A['COLOR_0']=s.poe(C,'VEC4',normalized=True)
                if not mat.startswith('obra'):continue
                J=s.le(A['JOINTS_0']);W=s.le(A['WEIGHTS_0']);v=s.le(A['POSITION']);I=s.le(p['indices'])[:,0].astype(int)
                u=np.unique((v*20000).round().astype(np.int64),axis=0,return_inverse=True)[1].ravel();g=np.arange(u.max()+1);E=u[I].reshape(-1,3);e=np.concatenate([E[:,:2],E[:,1:]])
                while 1:   # ilhas
                    a,c=g[e[:,0]],g[e[:,1]];mi=np.minimum(a,c);h=g.copy();np.minimum.at(h,a,mi);np.minimum.at(h,c,mi);h=h[h]
                    if (h==g).all():break
                    g=h
                il=g[u];preso=(J[np.arange(len(J)),W.argmax(1)]==k)&(W.max(1)>.98);mau=np.unique(il[~preso]);s_=~np.isin(il,mau)
                if osso=='head':s_&=np.array([np.ptp(v[il==q],axis=0).max()>.18 for q in np.unique(il)])[np.searchsorted(np.unique(il),il)]   # só o chapéu e a fita
                if osso=='spine_03':s_&=np.array([v[il==q][:,2].min()>.12 for q in np.unique(il)])[np.searchsorted(np.unique(il),il)]   # a guitarra vai à frente do corpo
                if not s_.any():continue
                J[s_]=0;J[s_,0]=n;W[s_]=0;W[s_,0]=1;A['JOINTS_0']=s.poe(J,'VEC4');A['WEIGHTS_0']=s.poe(W,'VEC4')
                print('  ',novo,mat,int(s_.sum()),'vértices')
    def pose_de(s,nome,t=0):
        """posições locais de uma animação num instante"""
        a=[x for x in s.j['animations'] if x['name']==nome][0];L=[m.copy() for m in s.L0]
        for c in a['channels']:
            q=a['samplers'][c['sampler']];T=s.le(q['input'])[:,0];V=s.le(q['output']);i=int(np.clip(np.searchsorted(T,t),0,len(T)-1));v=V[i*3+1 if q.get('interpolation')=='CUBICSPLINE' else i].astype(float);n=c['target']['node']
            if c['target']['path']=='rotation':L[n][:3,:3]=rot(v)
            elif c['target']['path']=='translation':L[n][:3,3]=v
        return L
    # posições no espaço do modelo
    def global_(s):
        for i in s.ordem:s.G[i]=s.G[s.pai[i]]@s.L[i] if i in s.pai else s.L[i]
    def ramo(s,i):
        if i in s.pai:s.G[i]=s.G[s.pai[i]]@s.L[i]
        for c in s.j['nodes'][i].get('children',[]):s.ramo(c)
    def fixa(s,n,M):
        """põe um osso numa posição do modelo; os filhos acompanham"""
        i=s.no[n];s.L[i]=np.linalg.inv(s.G[s.pai[i]])@M;s.ramo(i)
    def volta(s,n):i=s.no[n];return s.G[i][:3,:3]@s.R0[i][:3,:3].T
    def grupo(s,*ossos,maximo=2500):
        k=np.flatnonzero(np.isin(s.D,[s.no[o] for o in ossos if o in s.no]));return k if len(k)<=maximo else k[::len(k)//maximo+1]
    def alturas(s,k):
        A=np.stack([s.G[i][1]@s.IB[q] for q,i in enumerate(s.jn)]);return ((A[s.J[k]]*s.W[k][...,None]).sum(1)*s.H[k]).sum(1)
    def fundo(s,k,q=1.):return float(np.percentile(s.alturas(k),q)) if len(k) else 9.
    def grava(s,quadros,move,escalas={}):
        """troca a animação "cair" e grava. move: ossos que também mudam de sítio; escalas: osso -> tamanho, fixo ou por imagem"""
        T=np.arange(len(quadros),dtype=np.float32)/FPS;ti=s.poe(T,'SCALAR',min=[0.],max=[float(T[-1])]);A=dict(name='cair',samplers=[],channels=[])
        for i in s.jn:
            qs=[]
            for L in quadros:
                x=quat(L[i][:3,:3]);qs.append(-x if qs and x@qs[-1]<0 else x)
            v=[('rotation',np.array(qs,np.float32),'VEC4')]
            if s.nome[i] in move:v.append(('translation',np.array([L[i][:3,3] for L in quadros],np.float32),'VEC3'))
            if i in escalas:v.append(('scale',np.broadcast_to(np.asarray(escalas[i],np.float32).reshape(-1,1 if np.ndim(escalas[i])==0 else 3),(len(quadros),3)).copy(),'VEC3'))
            for caminho,x,tp in v:A['samplers'].append(dict(input=ti,output=s.poe(x,tp),interpolation='LINEAR'));A['channels'].append(dict(sampler=len(A['samplers'])-1,target=dict(node=i,path=caminho)))
        s.j['animations']=[A if a['name']=='cair' else a for a in s.j['animations']];arruma(s.f,s.j,bytes(s.b))
def faz(Q):
    F=Figura(GENTE+Q+'.glb')
    for o,n,*_ in PECAS.get(Q,[]):
        if o!=n:F.solta(o,n)
    F.prepara();no=F.no;par=F.pose_de('parado');s_=F;big=Q=='adamastor'
    F.L=[m.copy() for m in par];F.G=[None]*len(par);F.global_();G0=[g.copy() for g in F.G];c0=lambda n:G0[no[n]][:3,3];rep=lambda n:F.R0[no[n]]
    alto_=c0('pelvis')[1]/.95
    TRONCO=F.grupo('pelvis','spine_01','spine_02','spine_03','clavicle_l','clavicle_r','neck_01',maximo=5000);BAIXO=F.grupo('pelvis','spine_01');ALTO=F.grupo('spine_03','clavicle_l','clavicle_r');CAB=F.grupo('head')
    dedos=lambda l:[n for n in no if n and n.endswith('_'+l) and n.startswith(DEDOS)]
    perto={l:np.linalg.norm(F.P-rep('lowerarm_'+l)[:3,3],axis=1) for l in 'lr'}
    BR={l:np.r_[F.grupo('upperarm_'+l),(lambda k:k[perto[l][k]<.10*alto_])(F.grupo('lowerarm_'+l))] for l in 'lr'};AN={l:(lambda k:k[perto[l][k]>.10*alto_])(F.grupo('lowerarm_'+l,'hand_'+l,*dedos(l))) for l in 'lr'};PE={l:F.grupo('foot_'+l,'ball_'+l) for l in 'lr'};PER={l:F.grupo('thigh_'+l,'calf_'+l) for l in 'lr'}
    junto=Q in SAIAS;estica=Q in ESTICA;LP={l:(np.linalg.norm(rep('calf_'+l)[:3,3]-rep('thigh_'+l)[:3,3]),np.linalg.norm(rep('foot_'+l)[:3,3]-rep('calf_'+l)[:3,3])) for l in 'lr'};alt=c0('pelvis')[1];esc=alt/.95
    BRACO={'l':([(.18,(.45,-.80,.40)),(.40,(.85,-.05,.52)),(.62,(.95,.10,.10)),(.84,(.93,-.55,-.10)),(1.1,(.93,-.55,-.12))],[(.18,(.10,-.45,.90)),(.40,(.55,.30,.78)),(.62,(.80,.50,-.10)),(.86,(.70,-.60,-.62)),(1.1,(.70,-.60,-.66))]),
           'r':([(.18,(.40,-.82,.42)),(.40,(.78,-.20,.60)),(.62,(.90,.02,.30)),(.82,(.76,-.55,.55)),(1.1,(.76,-.55,.57))],[(.18,(.10,-.40,.90)),(.40,(.40,.20,.88)),(.62,(.75,.40,.45)),(.84,(.90,-.60,.30)),(1.1,(.90,-.60,.32))])}
    if junto:BRACO['l']=BRACO['r']
    def tronco(t,lean,dobra,cab):
        k=suave(0,.22,t)
        for n in('spine_01','spine_02','spine_03','neck_01','head','clavicle_l','clavicle_r'):
            i=no[n];p0=F.pai[i];lr=np.linalg.inv(F.R0[p0])@F.R0[i];F.L[i]=m4(meio(par[i][:3,:3],lr[:3,:3],k),lr[:3,3])
        i=no['pelvis'];F.L[no['Root']]=par[no['Root']].copy();F.global_();R=meio(G0[i][:3,:3],F.R0[i][:3,:3],k);F.fixa('pelvis',m4(eixo(X,-lean)@R,(c0('pelvis')[0]*(1-k),curva([(0,alt),(.18,alt*.87),(.40,alt*.46),(.56,alt*.10),(1.1,0)],t),float(curva([(0,c0('pelvis')[2]),(.18,-.05*esc),(.40,-.26*esc),(.58,-.38*esc),(1.1,-.42*esc)],t)))))
        for n,g in(('spine_01',dobra*.35),('spine_02',dobra*.35),('spine_03',dobra*.3),('neck_01',cab*.5),('head',cab*.5)):gira(n,eixo(F.volta('pelvis')@np.array(X,float),g))
    def gira(n,R):i=no[n];M=F.G[i].copy();M[:3,:3]=R@M[:3,:3];F.fixa(n,M)
    def assenta():
        f=F.fundo(TRONCO,2);M=F.G[no['pelvis']].copy()
        if f<0:M[1,3]-=f;F.fixa('pelvis',M)
    F.L=[m.copy() for m in par];F.global_();a,b=60.,110.   # inclinação final do tronco: as duas pontas das costas tocam no chão
    for _ in range(14):
        m=(a+b)/2;tronco(1.1,m,0,0)
        if F.fundo(ALTO,2)>F.fundo(BAIXO,2):a=m
        else:b=m
    LF=a
    def cabeca(t,cab):
        """a cabeça não entra no chão: dobra-se para o peito o que for preciso"""
        for _ in range(30):
            if F.fundo(CAB,1.5)>=-.005 or t<.4:break
            e=F.volta('pelvis')@np.array(X,float);gira('neck_01',eixo(e,1.5));gira('head',eixo(e,1.))
    quadros=[];solto={};aviso={}
    for q in range(round(DURA*FPS)+1):
        t=q/FPS;F.L=[m.copy() for m in par];F.global_()
        lean=float(curva([(0,0),(.18,-11),(.40,24),(.58,58),(.76,LF),(.84,LF-6),(.94,LF),(1.1,LF)],t));dobra=float(curva([(0,0),(.18,20),(.42,26),(.60,24),(.80,2),(1.1,0)],t));cab=float(curva([(0,0),(.18,14),(.45,16),(.70,22),(.80,-14),(.92,-6),(1.1,-10)],t))
        tronco(t,lean,dobra,cab);assenta();cabeca(t,cab);vira=22*suave(.78,1.05,t)*(0 if big else 1);gira('head',eixo(F.volta('head')@np.array(Y,float),vira))
        # pernas: os pés ficam onde estavam até as ancas chegarem ao chão; depois escorregam para a frente e acabam de calcanhar
        for l,s in(('l',1),('r',-1)):
            hip=F.G[no['thigh_'+l]][:3,3].copy();L1,L2=LP[l];an=c0('foot_'+l).copy();k=suave(.48,.94,t);R0=rep('foot_'+l)[:3,:3];Rf=meio(G0[no['foot_'+l]][:3,:3],R0,suave(0,.15,t))
            deitado=eixo(Y,s*(10 if junto else 26))@eixo(X,-62)@R0;Rf=meio(Rf,deitado,k);alcance=(L1+L2)*(.985 if l=='r' or estica else .93);fim=np.array([hip[0]+s*(.02 if junto else (.10 if l=='r' else .16)),0,hip[2]+alcance]);an=an*(1-k)+fim*k
            i=no['foot_'+l];F.G[i]=m4(Rf,(an[0],0,an[2]));b_=no['ball_'+l];lb=np.linalg.inv(F.R0[i])@F.R0[b_];F.L[b_]=m4(meio(par[b_][:3,:3],lb[:3,:3],suave(0,.15,t)),lb[:3,3])
            for c in F.j['nodes'][i].get('children',[]):F.ramo(c)
            Rt=F.G[i]@np.linalg.inv(F.R0[i]);Rb=F.G[b_]@np.linalg.inv(F.R0[b_]);h=np.where(F.D[PE[l]]==b_,(F.H[PE[l]]@Rb.T)[:,1],(F.H[PE[l]]@Rt.T)[:,1]);y0=-float(h.min());erguido=max(0,c0('foot_'+l)[1]-y0)*(1-suave(0,.12,t));an[1]=y0+erguido
            d=an-hip;mx=(L1+L2)*.995
            if np.linalg.norm(d)>mx:h_=math.sqrt(max(.01,mx*mx-d[1]**2-d[0]**2));an[2]=hip[2]+math.copysign(h_,d[2]);d=an-hip
            D=np.linalg.norm(d);e=d/D;a=(L1*L1-L2*L2+D*D)/(2*D);h_=math.sqrt(max(0,L1*L1-a*a));p=np.array((s*(.10 if junto else .30),.75,.70));p=norm(p-e*(p@e));jo=hip+e*a+p*h_
            for n,o,de,para,f0 in(('thigh_'+l,'pelvis',hip,jo,'calf_'+l),('calf_'+l,'pelvis',jo,an,'foot_'+l)):
                d0=rep(f0)[:3,3]-rep(n)[:3,3];F.fixa(n,m4(leva(d0,para-de)@rep(n)[:3,:3],de))
            F.fixa('foot_'+l,m4(Rf,an))
        # braços: abrem-se para se equilibrar e caem para os lados até encontrarem o chão
        for l,s in(('l',1),('r',-1)):
            k=suave(0,.20,t)
            for n,f0,ks,gr in(('upperarm_'+l,'lowerarm_'+l,BRACO[l][0],BR[l]),('lowerarm_'+l,'hand_'+l,BRACO[l][1],AN[l])):
                i=no[n];F.L[i]=par[i].copy();F.ramo(i);Mp=F.G[i].copy();V=F.volta('spine_03' if n[0]=='u' else 'upperarm_'+l);d0=V@(rep(f0)[:3,3]-rep(n)[:3,3]);d=norm(curva(ks,t)*[s,1,1]);lado=norm(np.cross((0,1.,0),d))
                if n[0]=='l':   # a mão e os dedos relaxam
                    for m in ['hand_'+l]+dedos(l):x=no[m];lr=np.linalg.inv(F.R0[F.pai[x]])@F.R0[x];F.L[x]=m4(meio(par[x][:3,:3],lr[:3,:3],k*(1. if m[:4]=='hand' else .72)),lr[:3,3])
                def tenta(g):F.fixa(n,m4(meio(Mp[:3,:3],leva(d0,eixo(lado,-g)@d)@V@rep(n)[:3,:3],k),Mp[:3,3]));return F.fundo(gr,1.)
                if tenta(0)<0:
                    a_,b_=0.,85.
                    for _ in range(9):
                        m=(a_+b_)/2
                        if tenta(m)<.0:a_=m
                        else:b_=m
                    tenta(b_)
        # peças que se soltam
        for o,n,larga,pousa,sitio,rumo,face in PECAS.get(Q,[]):
            i=no[n]
            if n not in solto:solto[n]=dict(k=F.grupo(n,maximo=6000))
            w=solto[n];V=F.P[w['k']]
            if 'fim' not in w:
                c=(V.min(0)+V.max(0))/2;w['c']=c;C=np.linalg.svd(V-V.mean(0),full_matrices=False)[2];comp,fino=C[0],C[2]
                if face=='cima':fino=np.array(Y,float);comp=norm(np.array((1.,0,0)))
                w['eixos']=(comp,fino)
            if t<=larga+1e-6:
                M=F.G[i]@np.linalg.inv(F.R0[i]);w['M']=M;w['t']=t
            if t>larga-1e-6:
                if 'fim' not in w:
                    R=w['M'][:3,:3];comp,fino=w['eixos'];f=R@fino
                    if face in('frente','tras'):u=(1. if fino[2]>0 else -1.)*(1 if face=='frente' else -1)
                    else:u=1. if face=='cima' or f[1]>=0 else -1.
                    up=np.array((0,1.,0))*u;melhor=None
                    for g in((rumo,) if face=='cima' else (rumo,rumo+180)):
                        h=np.array((math.sin(math.radians(90-g)),0,math.sin(math.radians(g))));A=np.stack([comp,fino,np.cross(comp,fino)],1);B=np.stack([h,up,np.cross(h,up)],1);Rf=B@A.T;an_=np.trace(Rf@R.T)
                        if melhor is None or an_>melhor[0]:melhor=(an_,Rf)
                    w['fim']=melhor[1];w['de']=w['M'][:3,:3]@w['c']+w['M'][:3,3];w['R']=R;W_=(V-w['c'])@w['fim'].T;w['y']=-W_[:,1].min()
                u=min(1,max(0,(t-w['t'])/(pousa-w['t'])));para=np.array((sitio[0]*esc,w['y'],sitio[1]*esc));c=w['de']*(1-u)+para*u;c[1]=w['de'][1]+(para[1]-w['de'][1])*u*u+.22*4*u*(1-u)*(1 if w['de'][1]<1.5 else .6);R=meio(w['R'],w['fim'],suave(0,1,u))
                if t>pousa:   # ressalta uma vez, já quase deitada
                    z=min(1,(t-pousa)/.24);c[1]+=.05*math.sin(math.pi*z)*(1-z*.3);R=eixo(w['fim']@w['eixos'][0],5*math.sin(math.pi*z))@R
                f=((V-w['c'])@R.T)[:,1].min()+c[1]
                if f<0:c[1]-=f
                M=m4(R,c-R@w['c']);F.fixa(n,M@F.R0[i])
        quadros.append([m.copy() for m in F.L])
        # controlo: o que ficou abaixo do chão, e o que ficou no ar no fim
        y=F.alturas(np.arange(len(F.P)))
        for d in np.unique(F.D):
            v=float(np.percentile(y[F.D==d],1))
            if v<aviso.get(F.nome[d],(-.03,0))[0]:aviso[F.nome[d]]=(v,t)
    print(Q,'tronco %.0f°'%LF,'| abaixo do chão:',{k:(round(v*100),round(t,2)) for k,(v,t) in aviso.items()},'| no fim, altura em cm:',{n:round(100*float(y[F.D==no[n]].max())) for n in('hand_l','hand_r','lowerarm_l','lowerarm_r','head',*solto) if (F.D==no[n]).any()})
    F.grava(quadros,['pelvis']+[p[1] for p in PECAS.get(Q,[])])
def galo():
    """cai de barriga, com as asas abertas e moles no chão, o pescoço estendido e as patas para trás"""
    F=Figura(GENTE+'galo.glb');F.prepara();no=F.no;par=F.pose_de('correr');R0=F.R0;rep=lambda n:R0[no[n]];quadros=[];G=F.grupo
    BAR=G('corpo');CAB=G('pescoco2','cabeca');CAU=G('cauda')
    def aponta(n,d0,d,k,gr,lado):
        """leva um osso à direção d, subindo-o até as penas não entrarem no chão"""
        i=no[n];F.L[i]=par[i].copy();F.ramo(i);M=F.G[i].copy();V=F.volta(F.nome[F.pai[i]])
        def tenta(g):F.fixa(n,m4(meio(M[:3,:3],leva(V@d0,eixo(lado,g)@norm(d))@V@rep(n)[:3,:3],k),M[:3,3]));return F.fundo(gr,3)
        if tenta(0)<.004:
            a,b=0.,80.
            for _ in range(9):
                m=(a+b)/2
                if tenta(m)<.004:a=m
                else:b=m
            tenta(b)
    for q in range(round(DURA*FPS)+1):
        t=q/FPS;k=suave(0,.35,t);F.L=[m.copy() for m in par];F.G=[None]*len(par);F.global_();p=F.G[no['corpo']].copy()
        nariz=float(curva([(0,0),(.25,24),(.55,14),(.72,3),(1.1,3)],t));tomba=float(curva([(0,0),(.22,-26),(.48,20),(.72,7),(1.1,9)],t));y=float(curva([(0,p[1,3]),(.20,p[1,3]-.04),(.55,.16),(1.1,.0)],t))
        F.fixa('corpo',m4(meio(eixo(Z,tomba)@eixo(X,nariz)@p[:3,:3],eixo(Z,tomba)@eixo(X,nariz)@rep('corpo')[:3,:3],k),(0,y,p[2,3])))
        f=F.fundo(BAR,2)
        if f<0:M=F.G[no['corpo']].copy();M[1,3]-=f;F.fixa('corpo',M)
        kc=suave(.30,.70,t);aponta('cauda',rep('cauda')[:3,3]-rep('corpo')[:3,3],np.array((0,.10-.25*kc,-1.)),kc,CAU,X)
        for l,s in(('l',1),('r',-1)):   # patas estendidas para trás
            for n,f0 in(('perna_'+l,'canela_'+l),('canela_'+l,'pe_'+l)):
                aponta(n,rep(f0)[:3,3]-rep(n)[:3,3],np.array((s*.35,-.10,-1.)) if n[0]=='p' else np.array((s*.12,-.25,-1.)),suave(.15,.60,t),G(n,*([f0] if n[0]=='c' else [])),X)
            aponta('pe_'+l,np.array((0,-.03,.11)),np.array((s*.2,-.35,-1.)),suave(.15,.60,t),G('pe_'+l),X)
            for n,seg,cs in(('asa1','asa2',[(0,(1,.55,0)),(.22,(1,1.1,-.1)),(.50,(1,.75,.0)),(.74,(1,-.25,.10)),(1.1,(1,-.45,.12))]),('asa2','asa3',[(0,(1,.5,0)),(.26,(1,1.2,-.1)),(.54,(1,.9,-.1)),(.80,(1,-.3,-.10)),(1.1,(1,-.45,-.16))]),('asa3',None,[(0,(1,.4,0)),(.30,(1,1.2,-.1)),(.58,(1,1.,-.2)),(.86,(1,-.3,-.35)),(1.1,(1,-.45,-.42))])):
                d0=(rep(seg+'_'+l)[:3,3] if seg else np.array((s*.64,.75,.05)))-rep(n+'_'+l)[:3,3];aponta(n+'_'+l,d0,curva(cs,t)*[s,1,1],suave(0,.25,t),G(n+'_'+l),np.cross((s*1.,0,0),(0,1.,0)))
        for n,f0,cs in(('pescoco','pescoco2',[(0,(0,.6,.8)),(.35,(0,.9,.3)),(.75,(.12,-.1,1)),(1.1,(.14,-.4,1))]),('pescoco2','cabeca',[(0,(0,.5,.8)),(.35,(0,.8,.5)),(.78,(.35,-.2,1)),(1.1,(.42,-.5,1))])):aponta(n,rep(f0)[:3,3]-rep(n)[:3,3],curva(cs,t),suave(0,.35,t),CAB if n!='pescoco' else G('pescoco'),(-1.,0,0))
        aponta('cabeca',np.array((0,.02,.10)),curva([(0,(0,0,1)),(.6,(.1,.1,1)),(.85,(.5,-.2,1)),(1.1,(.55,-.3,1))],t),suave(0,.35,t),G('cabeca'),(-1.,0,0))
        quadros.append([m.copy() for m in F.L])
    y=F.alturas(np.arange(len(F.P)));print('galo no fim, altura em cm:',{n:round(100*float(y[F.D==no[n]].max())) for n in('corpo','asa1_l','asa2_l','asa3_l','asa3_r','cabeca','cauda','perna_l')})
    F.grava(quadros,['corpo'],{no[n+'_'+l]:v for l in 'lr' for n,v in(('fecha',.001),('asa1',1.))})
def caravela():
    """afunda-se de proa até desaparecer, e o bocado de mar fecha-se atrás dela"""
    F=Figura(GENTE+'caravela.glb');F.prepara();no=F.no;par=F.pose_de('parado');quadros=[];mar=[]
    for q in range(round(2.0*FPS)+1):
        t=q/FPS;F.L=[m.copy() for m in par];r,x,y=curva([(0,(0,0,0)),(.35,(7,5,-.05)),(.85,(17,15,-.38)),(1.55,(26,34,-2.25)),(2.,(26,36,-2.6))],t);c=no['casco'];M=par[c].copy()
        M[:3,:3]=eixo(X,x)@eixo(Z,r)@M[:3,:3];M[1,3]+=y;F.L[c]=M;k=suave(1.15,1.95,t);mar.append((1-.97*k,1-.9*k,1-.97*k));quadros.append(F.L)
    F.grava(quadros,['casco'],{no['base']:np.array(mar)})
if __name__=='__main__':
    for Q in sys.argv[1:] or (*PESSOAS,'galo','caravela'):{'galo':galo,'caravela':caravela}.get(Q,lambda:faz(Q))()
