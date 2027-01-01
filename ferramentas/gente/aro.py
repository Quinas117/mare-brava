"""Aro de D. Afonso Henriques: assenta por fora do cabelo, à volta toda, em vez de ficar meio enterrado nele.
Corre depois de afonso.py, sobre os dois modelos já exportados: python3 ferramentas/gente/aro.py
Mede o contorno do cabelo à altura da testa e troca só as peças do aro; o resto do ficheiro fica igual. Depois: godot --import."""
import json,os,struct,numpy as np
PASTA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../realista/gente/')
TIPOS={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'};CONTA={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
FRENTE,TRAS=1.6930,1.6790   # altura do aro à frente e atrás, em metros
AZUL=(.010,.030,.16)        # esmalte, em luz linear
def le(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);o=20+n;m=struct.unpack('<I',b[o:o+4])[0];return j,bytearray(b[o+8:o+8+m])
def acc(j,b,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];k=CONTA[a['type']];return np.frombuffer(bytes(b),TIPOS[a['componentType']],a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
def junta(j,b,molde,x):
    """Acrescenta um acessor com o formato de outro e devolve o número dele"""
    a=dict(j['accessors'][molde]);x=np.asarray(x,TIPOS[a['componentType']])
    while len(b)%4:b.append(0)
    v=dict(j['bufferViews'][a['bufferView']]);v.update(byteOffset=len(b),byteLength=x.nbytes);b+=x.tobytes();j['bufferViews'].append(v)
    a.update(bufferView=len(j['bufferViews'])-1,count=len(x));a.pop('byteOffset',None)
    if 'min' in a:a['min']=[float(q) for q in x.min(0)];a['max']=[float(q) for q in x.max(0)]
    j['accessors'].append(a);return len(j['accessors'])-1
def altura(z,zc,r):return TRAS+(FRENTE-TRAS)*(z-zc+r)/(2*r)
def contorno(P,n):
    """Raio por fora do cabelo e da pele, em n direções. Ângulo 0 à frente."""
    P=P[(P[:,1]>1.66)&(P[:,1]<1.72)];zc=.055;P=P[np.abs(P[:,1]-altura(P[:,2],zc,.115))<.011]
    an=np.arctan2(P[:,0],P[:,2]-zc);ra=np.hypot(P[:,0],P[:,2]-zc);g=np.linspace(-np.pi,np.pi,72,endpoint=False);R=[]
    for q in g:
        d=np.abs((an-q+np.pi)%(2*np.pi)-np.pi)<.07;R.append(np.percentile(ra[d],90))
    R=np.array(R);R=(R+np.interp(-g,g,R,period=2*np.pi))/2   # igual dos dois lados
    # um aro de metal não entra nas têmporas: fica o contorno convexo, alisado. Suporte h(q) = max r cos(a-q)
    h=(R[None]*np.cos(g[:,None]-g[None])).max(1);c=np.fft.rfft(h);c[5:]=0;h=np.fft.irfft(c,72);dh=np.fft.irfft(c*1j*np.arange(len(c)),72)
    x=h*np.sin(g)+dh*np.cos(g);z=h*np.cos(g)-dh*np.sin(g);a_=np.arctan2(x,z);o=np.argsort(a_);liso=np.interp(g,a_[o],np.hypot(x,z)[o],period=2*np.pi)
    t=np.linspace(-np.pi,np.pi,n,endpoint=False);return t,np.interp(t,g,liso,period=2*np.pi)+.0010,zc
def faz(P,perto):
    n=192 if perto else 48;t,R,zc=contorno(P,n);V=[];F=[];C=[]
    perfil=[(-.004,-1),(.0004,-1.06),(.0022,-.96),(.0024,-.80),(.0010,-.66),(.0008,-.3),(.0008,.3),(.0010,.66),(.0024,.80),(.0022,.96),(.0004,1.06),(-.004,1)] if perto else [(-.004,-1),(.0020,-1),(.0020,1),(-.004,1)]
    alto=.0078*(1+.55*np.exp(-(t/.30)**2));m=len(perfil);rm=R.mean()
    lugar=lambda a,r,h:np.array([np.sin(a)*r,altura(zc+np.cos(a)*r,zc,rm)+h,zc+np.cos(a)*r])
    for i in range(n):
        for d,h in perfil:V.append(lugar(t[i],R[i]+d,h*alto[i]));C.append(None)
    for i in range(n):
        for q in range(m-1):a,b_,c,d=i*m+q,((i+1)%n)*m+q,((i+1)%n)*m+q+1,i*m+q+1;F+=[(a,b_,c),(a,c,d)]
    def cravo(a,larg,alt,fundo,cor,lados):
        """Peça saliente, redonda ou em losango"""
        r=np.interp(a,t,R,period=2*np.pi)+.0008;k0=len(V);voltas=[(1,0),(.92,.55),(.62,.9)]
        for s,f in voltas:
            for q in range(lados):g=2*np.pi*q/lados;V.append(lugar(a+np.cos(g)*larg*s/r,r+fundo*f,np.sin(g)*alt*s));C.append(cor)
        V.append(lugar(a,r+fundo,0));C.append(cor)
        for v in range(2):
            for q in range(lados):p=(q+1)%lados;x=k0+v*lados;F.extend([(x+q,x+p,x+lados+p),(x+q,x+lados+p,x+lados+q)])
        x=k0+2*lados
        for q in range(lados):F.append((x+q,x+(q+1)%lados,k0+3*lados))
    if perto:
        cravo(0,.0088,.0088,.0030,None,4);cravo(0,.0060,.0060,.0042,AZUL,4)
        for i in range(1,16):
            a=i*2*np.pi/16
            if i%2:cravo(a,.0030,.0030,.0022,None,14)
            else:cravo(a,.0052,.0044,.0022,None,4)
    V=np.array(V);F=np.array(F);N=np.zeros_like(V);f=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
    for q in range(3):np.add.at(N,F[:,q],f)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    if (N[:m*n]*(V[:m*n]-[0,0,zc])*[1,0,1]).sum()<0:N=-N;F=F[:,::-1]
    return V,N,F,C
if __name__=='__main__':
    for nome in('afonso','afonso_perto'):
        arq=PASTA+nome+'.glb';j,b=le(arq);perto='perto' in nome
        if j['asset'].get('extras',{}).get('aro'):print(nome,'já tem o aro novo');continue
        pr=[p for m in j['meshes'] for p in m['primitives']];mat=lambda p:j['materials'][p['material']]['name'];pos=lambda p:acc(j,b,p['attributes']['POSITION'])
        cab=pos(next(p for p in pr if mat(p).startswith('fio')));pele=pos(next(p for p in pr if mat(p).startswith('pele')))
        p=next(p for p in pr if mat(p).startswith('obra-0-28-94' if perto else 'obra-0-36-90'));A=p['attributes'];X={k:acc(j,b,i) for k,i in A.items()};I=acc(j,b,p['indices']).reshape(-1,3)
        juntas=j['skins'][0]['joints'];cabeca=next(i for i,x in enumerate(juntas) if j['nodes'][x]['name']=='head')
        dono=X['JOINTS_0'][np.arange(len(X['POSITION'])),X['WEIGHTS_0'].argmax(1)];velho=np.flatnonzero(dono==cabeca);fica=I[~np.isin(I,velho).any(1)];assert len(velho)>20,len(velho)
        V,N,F,C=faz(np.concatenate([cab,pele]),perto);n0=len(X['POSITION']);novo={}
        for k,x in X.items():
            y=np.repeat(x[velho[:1]],len(V),0).copy()
            if k=='POSITION':y=V
            elif k=='NORMAL':y=N
            elif k=='TEXCOORD_0':y=np.stack([np.arctan2(V[:,0],V[:,2])*.6,V[:,1]*6],1)
            elif k=='COLOR_0':
                esc=65535 if x.dtype.kind=='u' and x.itemsize==2 else 255 if x.dtype.kind=='u' else 1;y=y.astype(float);y[:,3]=esc
                for i,c in enumerate(C):
                    if c is not None:y[i,:3]=np.array(c)*esc
            novo[k]=junta(j,b,A[k],np.concatenate([x,y]))
        ind=np.concatenate([fica,F+n0]);p['attributes']=novo;p['indices']=junta(j,b,p['indices'],ind.reshape(-1,1));j['asset'].setdefault('extras',{})['aro']=1
        while len(b)%4:b.append(0)
        j['buffers'][0]['byteLength']=len(b);t=json.dumps(j,separators=(',',':')).encode();t+=b' '*(-len(t)%4)
        open(arq,'wb').write(struct.pack('<III',0x46546C67,2,28+len(t)+len(b))+struct.pack('<II',len(t),0x4E4F534A)+t+struct.pack('<II',len(b),0x004E4942)+bytes(b));print(nome,len(velho),'->',len(V),'vértices')
