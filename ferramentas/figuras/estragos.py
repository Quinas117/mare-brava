"""Torres estragadas: parte das torres já feitas em realista/*.glb e tira-lhes bocados, abre rachas e junta entulho.
python estragos.py [cais douro serra vulcao teresa]   (precisa de bpy, só pelo mathutils)
Sai realista/estragos_<arena>.glb, com <torre>_<lado>_1 (meia vida) e _2 (perto do fim). Só leva as malhas que mudam: as outras são as da torre inteira.
Correr outra vez sempre que as torres mudarem. Medidas como no jogo: y para cima, +z para a câmara, +x para o inimigo (lado a)."""
import json,math,os,struct,sys
import numpy as np
import bpy  # noqa: traz o mathutils
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
F=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,F+'/../gente')
from glb import le_glb,grava_glb
REAL=F+'/../../realista/'
# cada triângulo são 3 vértices de 12 números: posição, normal, uv, cor
def ler(f):
    j,b=le_glb(f);tipos={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'};n_={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];k=n_[a['type']];t=np.dtype(tipos[a['componentType']]);r=np.frombuffer(b,t,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k).astype(float)
        return r/65535 if a.get('normalized') else r
    s={}
    for n in j['nodes']:
        if 'mesh' in n and n['name'].startswith(('guarita','castelo')):
            p=j['meshes'][n['mesh']]['primitives'][0];A=p['attributes'];tudo=np.hstack([acc(A[k]) for k in('POSITION','NORMAL','TEXCOORD_0','COLOR_0')]);g,m=n['name'].split('__');s.setdefault(g,{})[m]=tudo[acc(p['indices'])[:,0].astype(int)].reshape(-1,3,12)
    return s
class Onda:
    """ruído macio, igual para a mesma semente"""
    def __init__(s,sem,freq=5.,oit=3):
        r=np.random.default_rng(sem);s.k=[(r.normal(size=(5,3))*freq*2**o/1.7,r.uniform(0,6.3,5),.5**o) for o in range(oit)]
    def __call__(s,p):return sum(np.sin(p@k.T+f).sum(-1)*a for k,f,a in s.k)/5
class Dentada:
    def __init__(s,c,r,sem,rugas=.38):s.c=np.array(c,float);s.r=np.array(r,float)*np.ones(3);s.o=Onda(sem,3.2/s.r.mean());s.a=rugas;s.R=s.r.max()*(1+rugas)
    def f(s,p):return np.linalg.norm((p-s.c)/s.r,axis=-1)-1+s.a*s.o(p)
def partir(T,d,e):
    """corta os triângulos perto da dentada ao meio, até ficarem miúdos"""
    feitos=[]
    while len(T):
        P=T[:,:,:3];l=np.linalg.norm(P-np.roll(P,-1,1),axis=2);k=l.argmax(1);L=l.max(1);M=P.mean(1);g=np.abs(d.f(M));g=np.where(np.linalg.norm(M-d.c,axis=1)<d.R+L,g,9);s=(L>e)&(g<L/d.r.min()*1.1+.04);feitos.append(T[~s]);T=T[s];k=k[s];i=np.arange(len(T))
        if not len(T):break
        a,b,c=T[i,k],T[i,(k+1)%3],T[i,(k+2)%3];m=(a+b)/2;T=np.concatenate([np.stack([a,m,c],1),np.stack([m,b,c],1)])
    return np.concatenate(feitos) if feitos else T
def morder(T,d,e=.12,queima=.5):
    if not len(T) or not (np.linalg.norm(np.maximum(np.maximum(T[:,:,:3].min(1)-d.c,d.c-T[:,:,:3].max(1)),0),axis=1)<d.R).any():return T,False
    T=partir(T,d,e);f=d.f(T[:,:,:3]);s=np.clip(f/.55,0,1);tocou=(f<0).any()   # só fuligem não chega para guardar outra malha
    T=T.copy();T[:,:,8:11]*=(queima+(1-queima)*s)[...,None]   # fuligem e pó à volta
    den=(f>0).sum(1);sai=[T[den==3]]
    for n in(1,2):
        for t,g in zip(T[den==n],f[den==n]):
            k=int(np.argmax(g>0) if n==1 else np.argmin(g>0));a,b,c=t[k],t[(k+1)%3],t[(k+2)%3];x,y,z=g[k],g[(k+1)%3],g[(k+2)%3];p=a+(b-a)*x/(x-y);q=a+(c-a)*x/(x-z);sai.append(np.array([[a,p,q]] if n==1 else [[p,b,c],[p,c,q]]))
    return np.concatenate(sai),tocou
def ico(n):
    t=(1+5**.5)/2;v=[V(p).normalized() for p in((-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1))];f=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    for _ in range(n):
        m={};g=[]
        def meio(a,b):
            k=(min(a,b),max(a,b))
            if k not in m:m[k]=len(v);v.append((v[a]+v[b]).normalized())
            return m[k]
        for a,b,c in f:x,y,z=meio(a,b),meio(b,c),meio(c,a);g+=[(a,x,z),(b,y,x),(c,z,y),(x,y,z)]
        f=g
    return np.array(v),np.array(f)
ICO={n:ico(n) for n in(2,3)}
RAIOS=[V((math.cos(a)*math.cos(e),math.sin(e),math.sin(a)*math.cos(e))) for e,n in((.02,9),(.7,6)) for a in(2*math.pi*(k+.3)/n for k in range(n))]+[V((.01,1,.01))]
def soup(P,cor):
    """triângulos de faces direitas, com uv tirado da posição"""
    N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;k=np.abs(N).argmax(1);uv=np.where(k[:,None,None]==0,P[:,:,[2,1]],np.where(k[:,None,None]==1,P[:,:,[0,2]],P[:,:,[0,1]]));cor=np.broadcast_to(np.asarray(cor,float),(len(P),3,3));return np.concatenate([P,np.repeat(N[:,None],3,1),uv,cor,np.ones((len(P),3,1))],2)
class Torre:
    def __init__(s,malhas,pedra,sem):
        s.orig=malhas;s.m={k:v.copy() for k,v in malhas.items()};s.mudou=set();s.junta={};s.pedra=pedra;s.brasa=None;s.R=np.random.default_rng(sem);s.d=[];s.buracos=[];P=np.concatenate([t[:,:,:3] for k,t in malhas.items() if k not in('folha','uva')]).reshape(-1,3);s.bvh=BVHTree.FromPolygons([tuple(p) for p in P],[(i,i+1,i+2) for i in range(0,len(P),3)])
    def mais(s,m,T):
        assert m in s.orig,(m,list(s.orig));s.junta.setdefault(m,[]).append(T)
    def raio(s,x,z,az,y,de=4.):
        """onde bate quem vem de fora, na direção az, a olhar para o eixo (x,z)"""
        a=math.radians(az);u=V((math.cos(a),0,math.sin(a)));r=s.bvh.ray_cast(V((x,y,z))+u*de,-u,de)
        return (r[0],r[1] if r[1].dot(u)>0 else -r[1]) if r[0] else (None,None)
    def buraco(s,c,r,sem,tinta=(1,1,1),fundo=(.03,.028,.026),fino=None,rugas=.38,traves=0,mat=None):s.buracos.append((Dentada(c,r,sem,rugas),tinta,fundo,fino,traves,mat or s.pedra))
    def no(s,x,z,az,y,r,sem,fora=0.,de=4.,**k):
        """buraco na parede; fora > 0 afasta o centro da parede (mossa), < 0 mete-o para dentro"""
        p,n=s.raio(x,z,az,y,de)
        if p:s.buraco(p+n*fora,r,sem,**k)
    def dentro(s,p):return all(s.bvh.ray_cast(V(p),d,20)[0] for d in RAIOS)
    def fazer(s):
        ds=[b[0] for b in s.buracos]
        for m in s.m:
            for d in ds:
                T,t=morder(s.m[m],d)
                if t:s.m[m]=T;s.mudou.add(m)
        for i,(d,tinta,fundo,fino,traves,mat) in enumerate(s.buracos):
            v,f=ICO[fino or(3 if d.r.mean()>.33 else 2)];lo,hi=np.zeros(len(v)),np.full(len(v),2.2)
            for _ in range(18):q=(lo+hi)/2;g=d.f(d.c+v*d.r*q[:,None])<0;lo,hi=np.where(g,q,lo),np.where(g,hi,q)
            P=d.c+v*d.r*lo[:,None];den=np.array([s.dentro(p) for p in P]);fica=den[f].sum(1)>=1;f=f[fica]
            if not len(f):continue
            M=P[f].mean(1);ok=np.ones(len(f),bool)
            for o in ds:
                if o is not d:ok&=o.f(M)>-.02
            f=f[ok]
            if not len(f):continue
            fund=np.array([(s.bvh.find_nearest(V(p))[3] or 0) if z else 0. for p,z in zip(P,den)]);k=np.clip(fund/.20,0,1);k=(k*k*(3-2*k))[:,None];cor=(np.array(tinta)*(1-k)+np.array(fundo)*k)[f]*s.R.uniform(.72,1.15,(len(f),1,1));Q=soup(P[f][:,::-1],cor[:,::-1])
            if s.brasa and traves:   # no Vulcão ainda há lume lá dentro
                b=(k[f].mean(1)[:,0]>.8)&(np.abs(Onda(i+40,2.6/d.r.mean(),2)(P[f].mean(1)))<.085)
                if b.any():s.mais(s.brasa,Q[b])
                Q=Q[~b]
            s.mais(mat,Q)
            dd=np.flatnonzero(den);n=0
            for _ in range(200):
                if n>=traves or len(dd)<9:break
                a,b=P[s.R.choice(dd,2)]
                if np.linalg.norm(a-b)>d.r.mean()*1.25 and abs(a[1]-b[1])<d.r.mean():s.trave(a+(a-b)*.05,a+(b-a)*s.R.uniform(.6,1.05),.035);n+=1
    def trave(s,a,b,g,cor=(.20,.11,.055)):
        a,b=V(a),V(b);d=(b-a).normalized();u=d.cross(V((0,1,0))).normalized();w=d.cross(u);K=[u*g+w*g,w*g-u*g,-u*g-w*g,u*g-w*g];s.caixa_([a+k for k in K]+[b+k for k in K],cor)
    def caixa_(s,c,cor,mat=None):
        C=np.array([tuple(p) for p in c]);m=C.mean(0);T=[]
        for q in((0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            for t in((q[0],q[1],q[2]),(q[0],q[2],q[3])):
                P=C[list(t)];T.append(P if np.dot(np.cross(P[1]-P[0],P[2]-P[0]),P.mean(0)-m)>0 else P[::-1])
        s.mais(mat or s.pedra,soup(np.array(T),cor))
    def entulho(s,x,z,a0,a1,r0,r1,n,cores,tam=(.07,.17),y=0.):
        R=s.R
        for i in range(n):
            a=math.radians(R.uniform(a0,a1));r=R.uniform(r0,r1);e=R.uniform(*tam)*(1.25-.5*(r-r0)/max(.01,r1-r0));M=np.linalg.qr(R.normal(size=(3,3)))[0];h=np.array([1,R.uniform(.6,.9),R.uniform(.45,.8)])*e/2;C=np.array([(p*h*R.uniform(.72,1.,3))@M for p in((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]);C+=(x+r*math.cos(a),y-C[:,1].min()-.15*e,z+r*math.sin(a));mat,cor=cores[i%len(cores)];s.caixa_(C,np.array(cor)*R.uniform(.7,1.15),mat)
    def racha(s,x,z,az,y,comp,rumo,larg=.04,ramos=2,de=4.,cor=(.035,.03,.028)):
        """risco escuro que corre pela parede; rumo em graus, -90 é para baixo"""
        R=s.R;p,n=s.raio(x,z,az,y,de)
        if not p:return
        pts=[];th=rumo;passo=.085;k=max(3,round(comp/passo));livres=[b[0] for b in s.buracos]
        for i in range(k+1):
            q,n=s.raio(x,z,az,y,de)
            if not q or (pts and (q-pts[-1][0]).length>.24):break
            pts.append((q,n));de=math.hypot(q.x-x,q.z-z)+.30;th=rumo+R.uniform(-52,52);az+=math.degrees(math.cos(math.radians(th))*passo/max(.3,de-.3));y+=math.sin(math.radians(th))*passo
            if ramos and i>1 and i<k-2 and R.random()<.34:ramos-=1;s.racha(x,z,az,y,comp*R.uniform(.3,.5),rumo+R.choice((-1,1))*R.uniform(45,75),larg*.62,0,de,cor)
        if len(pts)<3:return
        B=[]
        for i,(q,n) in enumerate(pts):
            d=(pts[min(i+1,len(pts)-1)][0]-pts[max(i-1,0)][0]).normalized();l=n.cross(d).normalized();w=larg*(1-.85*i/(len(pts)-1))*R.uniform(.65,1.2);B.append((q+n*.014+l*w/2,q+n*.014-l*w/2,n))
        T=[]
        for a,b in zip(B,B[1:]):
            for t in((a[0],b[0],b[1]),(a[0],b[1],a[1])):P=np.array([tuple(v) for v in t]);T.append(P if np.dot(np.cross(P[1]-P[0],P[2]-P[0]),a[2])>0 else P[::-1])
        T=np.array(T);ok=np.ones(len(T),bool)
        for d in livres:ok&=d.f(T.mean(1))>0
        if ok.any():s.mais(s.pedra,soup(T[ok],cor))
    def malhas(s):
        r={}
        for m in s.orig:
            if m in s.mudou or m in s.junta:r[m]=np.concatenate([s.m[m] if m in s.mudou else s.orig[m]]+s.junta.get(m,[]))
        return r
def gravar(f,grupos):
    j=dict(asset=dict(version='2.0',generator='estragos.py'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],buffers=[{}]);b=bytearray();mats={}
    def acc(a,tipo,comp,alvo,**k):
        b.extend(b'\0'*(-len(b)%4));j['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=a.nbytes,target=alvo));b.extend(a.tobytes());j['accessors'].append(dict(bufferView=len(j['bufferViews'])-1,componentType=comp,count=len(a),type=tipo,**k));return len(j['accessors'])-1
    for g,ms in grupos.items():
        filhos=[]
        for m,T in ms.items():
            X=T.reshape(-1,12);_,i,inv=np.unique(np.round(X,4),axis=0,return_index=True,return_inverse=True);X=X[i].astype('<f4');I=inv.reshape(-1,3);I=I[(I[:,0]!=I[:,1])&(I[:,1]!=I[:,2])&(I[:,0]!=I[:,2])].astype('<u4');N=X[:,3:6]/np.maximum(np.linalg.norm(X[:,3:6],axis=1),1e-6)[:,None];P=X[:,:3].copy()
            if m not in mats:mats[m]=len(mats);j['materials'].append(dict(name=m))
            at=dict(POSITION=acc(P,'VEC3',5126,34962,min=P.min(0).tolist(),max=P.max(0).tolist()),NORMAL=acc(N.astype('<f4'),'VEC3',5126,34962),TEXCOORD_0=acc(X[:,6:8].copy(),'VEC2',5126,34962),COLOR_0=acc((np.clip(X[:,8:12],0,1)*65535).round().astype('<u2'),'VEC4',5123,34962,normalized=True))
            j['meshes'].append(dict(name=g+'__'+m,primitives=[dict(attributes=at,indices=acc(I.reshape(-1,1).astype('<u2' if len(X)<65536 else '<u4'),'SCALAR',5123 if len(X)<65536 else 5125,34963),material=mats[m])]));j['nodes'].append(dict(name=g+'__'+m,mesh=len(j['meshes'])-1));filhos.append(len(j['nodes'])-1)
        j['nodes'].append(dict(name=g,children=filhos));j['scenes'][0]['nodes'].append(len(j['nodes'])-1)
    grava_glb(f,j,bytes(b))
exec(open(F+'/estragos_torres.py',encoding='utf-8').read())
if __name__=='__main__':
    for nome in sys.argv[1:] or list(ARENAS):
        A=ARENAS[nome];tudo=ler(REAL+A['de']);sai={}
        for g,ms in sorted(tudo.items()):
            tipo,lado=g.split('_')
            for fase in(1,2):
                # a metade do lado b é o espelho da do lado a: o castelo roda meia volta no jogo, a guarita não
                e=np.array([1,1,-1.] if tipo=='castelo' else [-1.,1,1]) if lado=='b' else np.ones(3);esp=lado=='b'
                def virar(T):
                    T=T.copy();T[:,:,:3]*=e;T[:,:,3:6]*=e;return T[:,::-1]
                t=Torre({m:virar(T) if esp else T for m,T in ms.items()},A['pedra'],7+fase);t.brasa=A.get('brasa');globals()[tipo](t,A,fase,lado)
                r=t.malhas();sai[f'{g}_{fase}']={m:virar(T) if esp else T for m,T in r.items()}
                print(nome,g,fase,'triângulos',sum(map(len,ms.values())),'->',sum(len(r.get(m,ms[m])) for m in ms),sorted(r))
        gravar(REAL+f'estragos_{nome}.glb',sai);print(nome,'%.1f MB'%(os.path.getsize(REAL+f'estragos_{nome}.glb')/1e6))
