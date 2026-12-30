"""Peças comuns ao Zé Povinho e aos Forcados. Correr depois de gente.py e coisas.py."""
_corpo=humano.corpo
def molda(barriga=0.,sorriso=0.,peito=0.):
    """acertos à forma do corpo antes de o montar: barriga e sorriso (P em decímetros, y para cima, z para a frente)"""
    def f(c,rosto):
        P=_corpo(c,rosto);M=P[np.unique(humano.bb['source'])];lo,hi=M[:,1].min(),M[:,1].max();h=hi-lo;x,y,z=P.T
        yb=lo+.605*h;g=np.exp(-((y-yb)/(.080*h))**2-(x/1.35)**2)*sm(-.6,.9,z)*(np.abs(x)<2.2);P[:,2]+=barriga*g;P[:,0]+=np.sign(x)*barriga*.30*np.exp(-((y-yb)/(.075*h))**2)*sm(.3,1.4,np.abs(x))*(np.abs(x)<2.2);P[:,1]-=.12*barriga*g
        e=[b_ for b_ in rig['bones'] if b_['name']=='eye_l'][0]['head'];l=rig['cubes'][e['cube']] if 'cube' in e else e['mean'];E=P[l].mean(0)
        for s_ in(1,-1):
            c_=np.array([s_*.27,E[1]-.72]);d=np.hypot(x-c_[0],(y-c_[1]));w=np.exp(-(d/.13)**2)*(z>E[2]-.45);P[:,1]+=sorriso*.095*w;P[:,0]+=s_*sorriso*.05*w;P[:,2]-=sorriso*.03*w
            c_=np.array([s_*.40,E[1]-.40]);d=np.hypot(x-c_[0],(y-c_[1]));w=np.exp(-(d/.17)**2)*(z>E[2]-.5);P[:,2]+=sorriso*.055*w;P[:,1]+=sorriso*.04*w
        return P
    humano.corpo=f
def fora_de(o,alvos,d,alcance=.06):
    P=pontos(o.data);ts=[arvore(a) for a in alvos]
    for _ in range(2):
        for i in range(len(P)):
            for t in ts:
                c,n,_,_=t.find_nearest(Vector(P[i]))
                if c is None:continue
                q=(Vector(P[i])-c).dot(n)
                if q<d and (Vector(P[i])-c).length<alcance:P[i]+=np.array(n)*(d-q)
        P=.5*P+.5*difunde(P,arestas(o.data),1)
    cola(o,P)
def cola(o,V):o.data.vertices.foreach_set('co',np.asarray(V,np.float32).ravel());o.data.update()
def do_corpo(nome,f,e,liso=4,sub=1,ilhas=1):
    """peça de roupa tirada da forma do corpo: f<0 é o que fica, e é a folga"""
    o=copia(b.base,nome);o.modifiers.clear();corta_campo(o,f(pontos(o.data)));solda(o);maior_ilha(o,ilhas)
    if sub:subdiv(o,sub)
    alisa(o,liso);o.data.update();P=pontos(o.data);cola(o,P+normais(o.data)*(e(P)[:,None] if callable(e) else e));return o
def borda(o,r,cor,m,eq=0.,W=None,fica=None):
    bm=bmesh.new();bm.from_mesh(o.data);viz={}
    for e in bm.edges:
        if e.is_boundary:
            a,c=e.verts;viz.setdefault(a.index,[]).append(c.index);viz.setdefault(c.index,[]).append(a.index)
    P=np.array([v.co[:] for v in bm.verts]);bm.free();l=[]
    while viz:
        i=next(iter(viz));cam=[i];ant=None
        while True:
            n=[k for k in viz.get(cam[-1],[]) if k!=ant and k not in cam[1:]]
            if not n or (n[0]==cam[0] and len(cam)>2):break
            ant=cam[-1];cam.append(n[0])
            if cam[-1]==cam[0]:break
        for k in cam:viz.pop(k,None)
        if len(cam)<12 or (fica and not fica(P[cam])):continue
        Q=P[cam]
        for _ in range(4):Q=.5*Q+.25*(np.roll(Q,1,0)+np.roll(Q,-1,0))
        l.append(tubo('b',np.r_[Q,Q[:1]],r,8))
    if not l:return None
    t=junta_pecas('borda',l);tinge(t,cor,eq);uv_caixa(t,6);b.veste(t,pesos_perto(pontos(o.data),b.le_pesos(o) if W is None else W,pontos(t.data)),.3,m);return t
def cintura(objs,z0,z1,cor,m,eq=0.,folga=.010,voltas=5,na=180,nz=36,incl=0.,cy=None,barriga=0):
    """faixa de pano enrolada à cintura, com as voltas marcadas"""
    ts=[arvore(o) for o in objs];P=np.concatenate([pontos(o.data) for o in objs]);P=P[(P[:,2]>z0)&(P[:,2]<z1)&(np.abs(P[:,0])<.26)];cy=(P[:,1].min()+P[:,1].max())/2;R=np.zeros((nz,na));a=np.linspace(0,2*np.pi,na,endpoint=False)
    for i,z in enumerate(np.linspace(z0,z1,nz)):
        for j,x in enumerate(a):
            d=Vector((math.sin(x),-math.cos(x),0));q=Vector((0,cy,z))+d*.30
            for t in ts:
                h=t.ray_cast(q,-d,.29)
                if h[0] is not None:R[i,j]=max(R[i,j],.30-h[3])
    R=np.where(R<.05,np.median(R[R>.05]),R)
    for _ in range(14):R=.5*R+.25*(np.roll(R,1,1)+np.roll(R,-1,1));R[1:-1]=.6*R[1:-1]+.2*(R[2:]+R[:-2])
    v=np.linspace(0,1,nz)[:,None];f=(v*voltas+.35*np.sin(a*1+.5)[None]*.8+.10*np.sin(a*3+1))%1;R=R+folga+.007*np.sin(np.pi*f)**.6+.0016*np.sin(a*9+v*30)-.004*(np.abs(v*2-1)**6)
    z=np.linspace(z0,z1,nz)[:,None]+incl*-np.cos(a)[None];V=np.stack([np.sin(a)[None]*R,cy-np.cos(a)[None]*R,z],2);o=grelha('cinta',V,True);tinge(o,cor,eq);por_uv(o,np.stack([np.tile(a/6.283*3,nz),np.repeat(v[:,0]*.4,na)],1));W=np.zeros((na*nz,len(b.nomes)),np.float32);k=np.repeat(v[:,0],na)*.6;W=difunde(b.pesos_do_corpo(pontos(o.data),[(('thigh_l','thigh_r','hand_l','hand_r','lowerarm_l','lowerarm_r'),'pelvis')]),arestas(o.data),10);b.veste(o,W,.4,m);engrossa(o,.004,-1);b.cy=cy;return o,R,cy
def ponta_cinta(o,ang,z,comp,cor,m,eq=0.,larg=.05,osso='pelvis',franja=True):
    t=arvore(o);d=Vector((math.sin(ang),-math.cos(ang),0));h=t.ray_cast(Vector((0,b.cy,z))+d*.6,-d,.6)[0];h=np.array(h)+np.array(d)*.006;lado=np.array((math.cos(ang),math.sin(ang),0));V=[]
    for i,q in enumerate(np.linspace(0,1,26)):V.append([h+lado*(s*larg*(.55+.45*q))+np.array(d)*(.016*q*0+.006*math.cos(s*7+q*2)+.010*math.sin(q*3))+np.array((0,0,-comp*q)) for s in np.linspace(-1,1,17)])
    p=grelha('ponta',V);tinge(p,cor,eq);uv_caixa(p,2);W=np.zeros((len(p.data.vertices),len(b.nomes)),np.float32);W[:,b.nomes.index(osso)]=1;b.veste(p,W,.4,m);engrossa(p,.004)
    if franja:
        q=np.repeat(np.array(V[-1]),16,0)+rng.normal(0,.0016,(17*16,3));dd=norm(np.array((0,0,-1.))+rng.normal(0,.09,q.shape));S=q[:,None]+dd[:,None]*(np.linspace(0,1,4)[None,:,None]*rng.uniform(.05,.062,len(q))[:,None,None]);c=np.tile(np.array(cor)*.9 if not eq else (.60,.60,.60),(len(S),1));poe_fios(b,S,.0014,c,osso,brilho=2.1 if eq else 1.0)
    return p
def medidas():
    zo=b.osso('eye_l').head_local.copy();H=pontos(b.base.data);H=H[H[:,2]>zo.z+.045];return zo,(H[:,1].min()+H[:,1].max())/2,np.abs(H[:,0]).max(),np.ptp(H[:,1])/2,H[:,2].max()
def queixo_z():
    P=pontos(b.base.data);zo=b.osso('eye_l').head_local;F=P[(np.abs(P[:,0])<.012)&(P[:,2]<zo.z)&(P[:,2]>zo.z-.2)];y0=F[:,1].min();return F[F[:,1]<y0+.045][:,2].min()
def chapeu(aba,alto,cor,m,sobe=.050,inclina=-6,curva=.020,copa=1.0,fita_=None,fita_eq=0.,rug=.03,uvs=False):
    zo,cy,rx,ry,zt=medidas();zb=zo.z+sobe;rx+=.012;ry+=.012;al=zt-zb+alto;n=96
    perf=[(.985,.004),(1.0,-.001)]+[(1+(aba-1)*t,curva*t**2.2) for t in np.linspace(.12,1,12)]+[(aba+.012,curva+.004),(aba,curva+.0085)]+[(1+(aba-1)*t,curva*t**2.2+.007) for t in np.linspace(.92,.12,11)]
    perf+=[(1.035,.012),(1.03,al*.30)]+[(1.03*copa*(1-(1-math.cos(x))*1.0)+.0,al*.30+al*.70*math.sin(x)) for x in np.linspace(.12,math.pi/2-.02,16)]+[(0,al)]
    o=torno('chapeu',perf,n);V=pontos(o.data);r=np.hypot(V[:,0],V[:,1]);a=np.arctan2(V[:,0],-V[:,1]);por_uv(o,np.stack([a/6.283*6 if not uvs else V[:,0]*.45+.5,V[:,2]*4+r if not uvs else V[:,1]*.45+.5],1))
    if uvs:por_uv(o,np.stack([(a/6.283)*8,(r+np.maximum(0,V[:,2]/.1)*.9)*2.2],1))
    k=sm(1.0,aba,r)[:,None];am=ruido_suave(V*[1,1,8],3,4);V=V*[rx,ry,1]+[0,cy,zb];V[:,2]+=(k[:,0]*(.007*np.cos(2*a)+am[:,0]*.008));V+=am*rug*.10
    cola(o,V);M=Matrix.Translation((0,cy,zb))@Matrix.Rotation(math.radians(-inclina),4,'X')@Matrix.Rotation(math.radians(2),4,'Y')@Matrix.Translation((0,-cy,-zb));move(o,M);tinge(o,np.array(cor)*(1+.25*am[:,1:2]));b.veste_osso(o,'head',.6,m);out=[o]
    if fita_ is not None:
        f=torno('fita',[(1.028,.012),(1.05,.013),(1.05,.040),(1.03,.041)],72);v=pontos(f.data)*[rx,ry,1]+[0,cy,zb];cola(f,v);move(f,M);tinge(f,fita_,fita_eq);uv_caixa(f,4);b.veste_osso(f,'head',.5,obra('0',60,0,'linho',12));out.append(f)
    return out,zb
def pelos(pl,peso,n,comp,d0,d1,cor,larg=(.00026,.0004),guias=1200,junta=(.3,.7),solto=.002,K=6,rebelde=.05,ruido=.4,afasta=(.001,.006),osso='head'):
    pe=lambda t,tl:peso[t].mean(1).clip(0,1)**1.3+1e-13;gp,gn=pl.raizes(guias,pe);r=ruido_suave(gp,70,4);f=lambda d:d(gp,gn) if callable(d) else np.asarray(d,float);c=comp(gp) if callable(comp) else comp*np.ones(len(gp))
    G=pl.cresce(gp,gn,c,norm(gn*.6+f(d0)+r*ruido*.6),norm(f(d1)+r*ruido),K,1.35,afasta);S=pl.enche(gp,G,n,pe,junta,solto,rebelde);cz=cor(S) if callable(cor) else tons(len(S),cor);poe_fios(b,S,rng.uniform(*larg,len(S)),cz,osso,so_perto=1)
    S=pl.enche(gp,G[:,[0,K//2,K-1]],n//9,pe,junta,solto);cz=cor(S) if callable(cor) else tons(len(S),cor);poe_fios(b,S,rng.uniform(.0014,.0022,len(S)),cz,osso,so_longe=1)
def colete(base,zb,V_,gap,cor,eq,m,folga=.008,xs=None,costas=.0):
    """colete aberto: V_ altura onde acaba o decote, gap metade da abertura"""
    xs=xs or abs(b.osso('upperarm_l').head_local.x)-.032;zs=b.osso('upperarm_l').head_local.z;co=copia(b.base,'colete');co.modifiers.clear();P=pontos(co.data);x,y,z=P.T;ax=np.abs(x);zc=b.osso('neck_01').head_local.z
    fr=y<b.osso('spine_03').head_local.y-.01;dec=np.where(fr,gap+.062*np.clip((z-V_)/(zs+.06-V_),0,1)**.8-ax,np.where(z>zc-.05,.070-ax,-1));cava=ax-(xs+.02*sm(zs-.08,zs-.20,z)-.015*sm(zs-.1,zs,z));corta_campo(co,np.maximum(np.maximum(zb-.012*np.cos(ax*22)*fr-z,dec),cava));solda(co,.0004);maior_ilha(co);uniforme(co,.011,3);alisa(co,14,.5);W=difunde(b.pesos_do_corpo(pontos(co.data)),arestas(co.data),6)
    co.data.update();cola(co,pontos(co.data)+normais(co.data)*.026);fora_de(co,[base],folga,.09);alisa(co,3,.5);fora_de(co,[base],folga,.09);uv_caixa(co,1);tinge(co,cor,eq);b.veste(co,W,.35,m);engrossa(co,.004);return co
def pose_mao(l,G,eixo,polo,dedos=None):
    ob=set(bpy.data.objects);pb=b.arm.pose.bones
    for n in('upperarm','lowerarm','hand'):pb[n+'_'+l].matrix_basis=Matrix()
    for q in pb:
        if q.name.endswith('_'+l) and any(x in q.name for x in('index','middle','ring_','pinky','thumb')):q.matrix_basis=Matrix()
    bpy.context.view_layer.update();agarra(b.p,l,G,eixo,polo)
    if dedos:
        for q in pb:
            if q.name.endswith('_'+l) and any(x in q.name for x in('index','middle','ring_','pinky','thumb')):q.matrix_basis=Matrix()
        bpy.context.view_layer.update();fecha(b.p,l,dedos)
    for o in set(bpy.data.objects)-ob:bpy.data.objects.remove(o)
def espalha(nome,pts,raio,cor,m,osso=None,metal_brilho=0):
    l=[]
    for p,n in pts:o=torno('bt',[(0,.0045),(raio*.6,.004),(raio,.0015),(raio*.96,-.001),(0,-.001)],16);move(o,Matrix.Translation(Vector(p))@Vector(n).to_track_quat('Z','Y').to_matrix().to_4x4());l.append(o)
    o=junta_pecas(nome,l);tinge(o,cor,0,metal_brilho);uv_caixa(o,8);W=b.pesos_do_corpo(pontos(o.data)) if osso is None else None
    return b.veste(o,W,.5,m) if osso is None else b.veste_osso(o,osso,.5,m)
def na_frente(o,x,z,y=-.6,d=(0,1,0)):h=arvore(o).ray_cast(Vector((x,y,z)),Vector(d));return (np.array(h[0]),np.array(h[1])) if h[0] is not None else None

class Maos:
    """Mãos postas em sítios do corpo (cintura, cotovelo...), que acompanham o osso indicado quando ele se mexe.
    nome=(osso, pose em que os sítios foram medidos, lados, função que põe as mãos). A pose pede cada gesto pelo nome, de 0 a 1."""
    def __init__(s,**gestos):s.gestos=gestos;s.ref={}
    def __call__(s,g):
        pb=b.arm.pose.bones
        for n,(osso,par,lados,f) in s.gestos.items():
            w=min(1,max(0,g(n,0)))
            if w<.01:continue
            if n not in s.ref:mov.depois=None;mov.pose(lambda k,pad=0:par.get(k,pad));s.ref[n]=pb[osso].matrix.inverted();mov.depois=s;mov.pose(g);return
            meus=[q for q in pb if q.name[-2:] in['_'+l for l in lados] and q.name.startswith(('upperarm','lowerarm','hand','index','middle','ring_','pinky','thumb'))];antes={q.name:q.matrix_basis.to_quaternion() for q in meus}
            M=pb[osso].matrix@s.ref[n];V=lambda v:M.to_3x3()@Vector(v);f(lambda v:M@Vector(v),V)
            if w<.99:
                for q in meus:
                    a,c=antes[q.name],q.matrix_basis.to_quaternion();q.rotation_quaternion=a.slerp(-c if a.dot(c)<0 else c,w)
                bpy.context.view_layer.update()
