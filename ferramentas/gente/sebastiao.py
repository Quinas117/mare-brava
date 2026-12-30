"""D. Sebastião, o Desejado: meia armadura gravada a ouro, gola de rufos, calções golpeados e capa da cor da equipa, coroa e espada."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read());exec(open(AQUI+'/coisas.py').read())
from movimentos import *
import maos
from PIL import ImageDraw
b=Boneco('sebastiao',dict(gender=1,age=.5,muscle=.62,weight=.48,race=dict(african=0,asian=0,caucasian=1)),dict(noseWidth=-.15,noseHump=.1,noseLength=.15,chinWidth=-.05,chinProminent=.2,headWidth=-.1,cheekbones=.35,lips=.3,eyeSize=.15),['eyebrow007','short02','toigo_ankle_boots_male'],.02,olhos='blue')
pele_tex('sebastiao',.02,'young',tinta=(1.03,.965,.93))
OURO=(.80,.47,.13);ACO=(.50,.52,.55)
# ---------------- animações
PAR=dict(tl=-13,cl=17,tr=9,cr=12,al=33,ar=34,bl=8,br=-30,el=-8,er=-46,dl=0,s1=3,tyl=5,tyr=8,pz=12,sz=-4,hz=-6,hx=-3,ml=.45,mr=1.2)
def parado(t):
    g=dict(PAR);s=sen(t/2);g.update(s1=3+1.5*s,ar=30-2*s,er=-52-4*s,hz=-6+6*sen(t/2,.2));return g
def correr(t):
    f=t/.74;C=lambda d:cos_(f+d)
    return dict(PAR,px=7,s1=8,s2=5,pz=8*C(0),sz=-5*C(0),hx=-9,hz=0,tl=-14-32*C(0),tr=-14-32*C(.5),cl=22+56*max(0,C(.31))**1.2,cr=22+56*max(0,C(.81))**1.2,fl=10*C(.4),fr=10*C(.9),al=26,bl=30*C(.5),el=-70,ar=26,br=-10+24*C(.0),er=-70,salto=4*abs(sen(f,.05)),tyl=3,tyr=3)
Z0={**PAR,'px':0,'salto':0,'dr':0}
atacar=chaves([(0,Z0),(.22,dict(px=-6,pz=-22,sz=-14,hz=16,s1=0,ar=66,br=-118,er=-80,tl=-28,cl=34,tr=16,cr=24)),(.40,dict(px=8,pz=24,sz=14,hz=-16,s1=16,ar=30,br=-62,er=-12,tl=-34,cl=40,tr=24,cr=16)),(.54,dict(px=11,pz=34,sz=18,hz=-24,s1=20,ar=4,br=-14,er=-18,tl=-34,cl=42,tr=26,cr=18)),(.76,dict(px=4,pz=20,sz=4,ar=20,br=6,er=-36)),(1.0,Z0)])
mov=Movimentos(b,maos.fecho({'r':.014}),dict(parado=(parado,2.0),correr=(correr,.74),atacar=(atacar,1.0),cair=(queda(PAR),1.1)))
def cola(o,V):o.data.vertices.foreach_set('co',np.asarray(V,np.float32).ravel());o.data.update()
def raio(osso,t,q=92,meia=.022):
    o=b.osso(osso);h,tl=np.array(o.head_local),np.array(o.tail_local);d=tl-h;L=np.linalg.norm(d);d/=L;P=b.v_base[b.W0[:,b.nomes.index(osso)]>.45];s=(P-h)@d;m=np.abs(s-t*L)<meia
    return np.percentile(np.linalg.norm(P[m]-h-s[m][:,None]*d,axis=1),q) if m.sum()>3 else .04
def no_osso(o,osso,vira=0):
    q=b.osso(osso);h,t=Vector(q.head_local),Vector(q.tail_local);z=(t-h).normalized();y=Vector((0,1,0));y=(y-y.dot(z)*z).normalized();x=y.cross(z);return move(o,Matrix.Translation(h)@Matrix((x,y,z)).transposed().to_4x4()@Matrix.Rotation(math.radians(vira),4,'Z'))
# ---------------- textura da armadura: aço polido com faixas gravadas a ouro
def gravado(nome,tam=2048,faixas=(.5,),larg=.16,aneis=()):
    """faixas verticais (em u) e anéis (em v), cheios de folhagem"""
    y,x=np.mgrid[0:tam,0:tam]/tam;im=np.empty((tam,tam,3),np.float32);r=np.random.default_rng(4);risc=np.asarray(Image.fromarray(r.integers(0,255,(tam,tam),np.uint8)).filter(ImageFilter.GaussianBlur(1.4)),np.float32)/255-.5
    im[:]=(.70,.715,.74);im*=(1+.03*risc)[...,None];ouro=np.array((.90,.71,.40))
    def folha(a,c):   # a: ao longo, c: de través (-1..1); volutas e folhas
        s=np.sin(a*2*np.pi);h=np.abs(c-.42*s)<.075;f=np.zeros_like(h)
        for k in range(2):
            ph=(a+.25+.5*k)%1;dx=(ph-.5)*2.6;dy=c+(.42 if k==0 else -.42)*1.0;q=np.hypot(dx,dy);t=np.arctan2(dy,dx);f|=(np.abs(q-.30-.05*np.sin(t*5))<.055)|(q<.13)
        return h|f
    def poe_(c,a):
        nonlocal im
        d=np.abs(c)<1;l=(np.abs(c)>.86)&d;m=folha(a,c*1.18)&(np.abs(c)<.80);im=np.where((d&~l&~m)[...,None],np.array((.33,.27,.20)),im);im=np.where((l|m)[...,None],ouro*(1+.12*risc[...,None]),im)
    for f in faixas:poe_((x-f)/(larg/2),y*9)
    for v,l in aneis:poe_((y-v)/(l/2),x*14)
    textura(Image.fromarray((im*255).clip(0,255).astype(np.uint8)),nome,tam,None,.03)
gravado('sebastiao_peito',2048,(.5,.36,.64,.0,1.0),.055,((.045,.075),(.955,.07)));gravado('sebastiao_lamina',1024,(),.1,((.5,.62),))
def borda(o,r,osso=None,cor=OURO,W=None):
    """rebordo redondo a ouro em volta de cada abertura"""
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
        if len(cam)<8:continue
        Q=P[cam];
        for _ in range(4):Q=.5*Q+.25*(np.roll(Q,1,0)+np.roll(Q,-1,0))
        l.append(tubo('b',np.r_[Q,Q[:1]],r,8))
    if not l:return None
    t=junta_pecas('borda',l);tinge(t,cor,0,.3);uv_caixa(t,6);b.veste(t,pesos_perto(pontos(o.data),b.le_pesos(o),pontos(t.data)),.3,obra('0',30,92));return t
# ---------------- gibão: mangas de veludo escuro por baixo das placas
def do_corpo(nome,f,e,liso=4,sub=1):
    o=copia(b.base,nome);o.modifiers.clear();corta_campo(o,f(pontos(o.data)));solda(o);maior_ilha(o)
    if sub:subdiv(o,sub)
    alisa(o,liso);o.data.update();P=pontos(o.data);cola(o,P+normais(o.data)*(e(P)[:,None] if callable(e) else e));return o
mao=sum(b.W0[:,b.nomes.index(n)] for n in b.nomes if n.startswith(('hand','thumb','index','middle','ring_','pinky')))
gi=do_corpo('gibao',lambda P:np.maximum(np.maximum(P[:,2]-1.500,np.where(np.abs(P[:,0])<.24,.93-P[:,2],-1)),(mao-.35)*.1),.007,5);P=pontos(gi.data);W=difunde(b.pesos_do_corpo(P),arestas(gi.data),4);tinge(gi,(.030,.040,.085));uv_caixa(gi,1);b.veste(gi,W,.2,obra('0',84,0,'linho',9))
# ---------------- peito e costas
def fp(P):
    x,y,z=P.T;ax=np.abs(x);cava=.150+.03*sm(1.30,1.16,z);gola=1.440-.012*sm(.0,.1,ax)
    return np.maximum(np.maximum(z-gola,1.035-.045*sm(.10,.0,ax)*(y<0)-z),ax-cava)
pe=copia(b.base,'peito');pe.modifiers.clear();corta_campo(pe,fp(pontos(pe.data)));solda(pe);maior_ilha(pe);uniforme(pe,.011,10);alisa(pe,170,.6);P=pontos(pe.data);x,y,z=P.T;ax=np.abs(x);N=normais(pe.data)
P=P+N*(.022+.012*sm(1.08,1.25,z))[:,None];fr=sm(.02,-.06,y);P[:,1]-=fr*(.034*np.exp(-(ax/.10)**2)*np.exp(-((z-1.15)/.13)**2)+.010*np.exp(-ax/.018)*sm(1.42,1.30,z));cola(pe,P)
ang=np.arctan2(P[:,0],-(P[:,1]-.0));por_uv(pe,np.stack([.5+ang/(2*np.pi),(P[:,2]-P[:,2].min())/(np.ptp(P[:,2]))],1));tinge(pe)
Wp=np.zeros((len(P),len(b.nomes)),np.float32);k=sm(1.05,1.22,P[:,2]);Wp[:,b.nomes.index('spine_03')]=k;Wp[:,b.nomes.index('spine_01')]=1-k;b.veste(pe,Wp,.45,obra('sebastiao_peito',26,94));borda(pe,.0052);engrossa(pe,.003,-1)
# gorjal
go=torno('gorjal',[(.92,1.458),(.80,1.478),(.74,1.500),(.735,1.512)],64);V=pontos(go.data);V=V*[.108,.098,1]+[0,-.012,0];V[:,2]-=.030*sm(.02,-.10,V[:,1])*sm(1.50,1.43,V[:,2]);cola(go,V);tinge(go);por_uv(go,np.stack([np.arctan2(V[:,0],V[:,1])/6.283*3,(V[:,2]-1.40)/.12],1));b.veste_osso(go,'spine_03',.4,obra('sebastiao_lamina',26,94));borda(go,.004)
def fo(P):x,y,z=P.T;return np.maximum(np.maximum(np.abs(x)-.150,1.375+.035*sm(.02,-.05,y)-z),z-1.488)
gb=copia(b.base,'golabaixa');gb.modifiers.clear();corta_campo(gb,fo(pontos(gb.data)));solda(gb);maior_ilha(gb);uniforme(gb,.010,3);alisa(gb,40,.6);cola(gb,pontos(gb.data)+normais(gb.data)*.017);v=pontos(gb.data);rr=np.hypot(v[:,0],v[:,1]+.012);por_uv(gb,np.stack([np.arctan2(v[:,0],v[:,1]+.012)/6.283*5,(rr-.055)/.13],1));tinge(gb);b.veste_osso(gb,'spine_03',.4,obra('sebastiao_lamina',26,94));borda(gb,.0045)
# ---------------- ombreiras de lâminas, braçais, cotoveleiras
def lamina(perfil,vao=360,centro=0,n=56,osso=None,m='sebastiao_lamina',ouro=.0032,esc=(1,1)):
    """placa curva em volta de um osso: perfil [(raio, posição ao longo do osso em metros)]"""
    V=[[(r*math.sin(a)*esc[0],-r*math.cos(a)*esc[1],h) for a in np.radians(np.linspace(centro-vao/2,centro+vao/2,n))] for r,h in perfil];o=grelha('lam',V);alt=np.repeat(np.linspace(0,1,len(perfil)),n);por_uv(o,np.stack([np.tile(np.linspace(0,vao/360*2,n),len(perfil)),alt],1));no_osso(o,osso);solda(o,1e-5);arruma_normais(o);tinge(o);b.veste_osso(o,osso,.4,obra(m,26,94) if m else obra('0',26,94));borda(o,ouro);return o
for l,s in(('l',1),('r',-1)):
    U='upperarm_'+l;LU=np.linalg.norm(np.array(b.osso(U).tail_local)-np.array(b.osso(U).head_local));A_='lowerarm_'+l;LA=np.linalg.norm(np.array(b.osso(A_).tail_local)-np.array(b.osso(A_).head_local))
    r0=raio(U,.30)+.020
    fora_=-90*s   # o lado de fora do braço
    q=np.linspace(0,1,9);lamina([(r0*(1.34*math.sin(math.radians(12+72*x))),-.066+.100*x**1.2) for x in q],250,fora_,osso=U,esc=(1,1.12))
    for k in range(4):h=.020+.026*k;R=r0*(1.33-.085*k);lamina([(R*.97,h),(R*1.02,h+.018),(R*1.0,h+.036)],235-8*k,fora_,osso=U,esc=(1,1.08))
    rb=[raio(U,t)+.012 for t in(.5,.65,.8)];lamina([(rb[0],.5*LU),(rb[1]+.002,.65*LU),(rb[2],.84*LU)],360,0,osso=U)
    rc=raio(A_,.08)+.016;lamina([(rc*.94,-.042),(rc*1.06,-.018),(rc*1.12,.004),(rc*1.05,.026),(rc*.95,.046)],300,180,osso=A_)
    ca=torno('bico',[(0,.030),(.010,.027),(.022,.016),(.030,.004),(.033,-.004)],24);tinge(ca,OURO,0,.3);uv_caixa(ca,6);move(ca,Matrix.Translation((0,rc*1.02,.0))@Matrix.Rotation(math.radians(-90),4,'X'));no_osso(ca,A_);b.veste_osso(ca,A_,.4,obra('0',30,92))
    ts=np.linspace(.24,.86,7);rr=[max(raio(A_,t),.028)+.010 for t in ts];lamina([(r,t*LA) for r,t in zip(rr,ts)],360,0,osso=A_)
    # punho de renda
    n=220;V=[]
    for i,x in enumerate(np.linspace(0,1,8)):
        a=np.linspace(0,2*np.pi,n,endpoint=False);R=rr[-1]*.86+.034*x;V.append(np.stack([np.cos(a)*R,np.sin(a)*R,.87*LA+.012+.012*x+.0085*x*np.sin(a*17)],1))
    o=grelha('punho',V,True);no_osso(o,A_);tinge(o,(.86,.85,.81));uv_caixa(o,3);b.veste_osso(o,A_,.4,obra('0',90,0,'linho',5));engrossa(o,.0014)
# ---------------- gola de rufos
n=720;V=[]
for i,x in enumerate(np.linspace(0,1,16)):
    a=np.linspace(0,2*np.pi,n,endpoint=False);w=a*26;R=.070+.070*x;fo=.0155*sm(0,.35,x)*np.tanh(1.8*np.sin(w))/np.tanh(1.8);dr=.006*np.sin(2*w)*x;V.append(np.stack([np.sin(a)*(R+dr)*1.0,-.018-np.cos(a)*(R+dr)*1.06,1.533+.010*x+fo+.022*np.cos(a+np.pi)*x*1.0-.010*np.cos(a)*0],1))
ru=grelha('rufos',V,True);x=np.repeat(np.linspace(0,1,16),n);tinge(ru,np.where((x>.93)[:,None],(.80,.62,.30),(.90,.89,.86)));uv_caixa(ru,4);b.veste_osso(ru,'neck_01',.5,obra('0',86,0,'linho',6));engrossa(ru,.0012)
co_=torno('colar',[(.071,1.500),(.069,1.52),(.071,1.536)],40);move(co_,Matrix.Translation((0,-.018,0)));tinge(co_,(.88,.87,.84));uv_caixa(co_,4);b.veste_osso(co_,'neck_01',.4,obra('0',86,0,'linho',6))
# ---------------- calções golpeados: tiras da cor da equipa bordadas a ouro sobre cetim claro
for l,s in(('l',1),('r',-1)):
    na,nz=572,72;a=np.linspace(0,2*np.pi,na,endpoint=False);h0=np.array([s*.070,.012,1.035]);h1=np.array([s*.140,-.012,.665]);V=[];cor=[];eq=[];nt=13
    for i,t in enumerate(np.linspace(0,1,nz)):
        c=h0+(h1-h0)*t;R=(.098+.050*math.sin(math.pi*min(1,t*1.02)**.75)**.8) if t<.93 else .098+.050*math.sin(math.pi*min(1,.93*1.02)**.75)**.8-(t-.93)*.12
        f=(a/(2*np.pi)*nt)%1;d=np.abs(f-.5)*2;tira=d<.66;bd=(d>.50)&tira;rel=np.where(tira,.010+.004*np.sqrt(np.clip(1-(d/.66)**2,0,1)),.004*(1-((d-.83)/.17)**2))*math.sin(math.pi*t)**.5
        fr=.0025*np.sin(a*nt*4+t*9)*(~tira);R_=R+rel+fr;V.append(np.stack([c[0]+np.cos(a)*R_*(1.0-.16*(np.cos(a)*s<0)*np.abs(np.cos(a))),c[1]+np.sin(a)*R_*1.02,np.full(na,c[2])],1));flo=d<0;cor.append(np.where((bd|(flo&tira))[:,None],(.74,.50,.18),np.where(tira[:,None],(.62,.62,.62),(.56,.36,.13))));eq.append(np.where(tira&~bd&~flo,1.,0.))
    o=grelha('calcao',V,True);tinge(o,np.concatenate(cor),np.concatenate(eq));P=pontos(o.data);uv_caixa(o,1);W=np.zeros((len(P),len(b.nomes)),np.float32);k=sm(1.0,.74,P[:,2]);W[:,b.nomes.index('thigh_'+l)]=k;W[:,b.nomes.index('pelvis')]=1-k;b.veste(o,W,.5,obra('0',62,0,'linho',7))
    # liga por baixo do calção
    lg=torno('liga',[(.080,-.012),(.088,-.008),(.090,.0),(.088,.008),(.080,.012)],40);q=b.osso('thigh_'+l);t=.655;move(lg,Matrix.Translation(h1+np.array([0,-.002,-.008])));tinge(lg,OURO);uv_caixa(lg,5);b.veste_osso(lg,'thigh_'+l,.4,obra('0',62,0,'linho',7))
# ---------------- meias de seda e botas altas de camurça
for l,s in(('l',1),('r',-1)):
    o=copia(b.base,'meia');o.modifiers.clear();P=pontos(o.data);corta_campo(o,np.maximum(np.maximum(P[:,2]-.80,.30-P[:,2]),-P[:,0]*s+.002));solda(o);maior_ilha(o);subdiv(o,1);alisa(o,3);P=pontos(o.data);cola(o,P+normais(o.data)*.005);P=pontos(o.data);tinge(o,(.60,.55,.45));uv_caixa(o,1);b.veste(o,b.pesos_do_corpo(P),.25,obra('0',66,0,'linho',14))
    o=copia(b.base,'cano');o.modifiers.clear();P=pontos(o.data);corta_campo(o,np.maximum(np.maximum(P[:,2]-.47-.03*sm(.03,-.10,P[:,1]),.115-P[:,2]),-P[:,0]*s+.002));solda(o);maior_ilha(o);subdiv(o,1);alisa(o,8);P=pontos(o.data);r=ruido_suave(P,26,5);z=P[:,2]
    cola(o,P+normais(o.data)*(.013+.014*sm(.22,.12,z)+.010*sm(.36,.47,z)+.004*np.sin(z*120+r[:,0]*7)*sm(.30,.12,z))[:,None]);P=pontos(o.data);tinge(o,np.array((.15,.070,.032))*(1+.35*ruido_suave(P,22,3)[:,:1]));uv_caixa(o,1);W=b.pesos_do_corpo(P);b.veste(o,W,.3,obra('0',66,0,'couro',5));borda(o,.0035,cor=(.15,.070,.032));engrossa(o,.003)
    c=b.osso('calf_'+l);h=np.array(c.head_local);z0=.452;ctr=np.array([P[np.abs(z-z0)<.02][:,0].mean(),P[np.abs(z-z0)<.02][:,1].mean(),z0]);rr=np.linalg.norm((P-ctr)[np.abs(z-z0)<.012][:,:2],axis=1).max()
    dv=torno('dobra',[(rr*.98,.030),(rr*1.12,.028),(rr*1.20,.0),(rr*1.20,-.035),(rr*1.17,-.062),(rr*1.10,-.060)],56);v=pontos(dv.data);an=np.arctan2(v[:,1],v[:,0]);v[:,2]+=.014*np.sin(-an);v[:,:2]*=(1+.018*np.sin(an*5+1))[:,None];cola(dv,v+ctr);tinge(dv,np.array((.25,.135,.062))*(1+.3*ruido_suave(v,25,3)[:,:1]));uv_caixa(dv,1);b.veste_osso(dv,'calf_'+l,.4,obra('0',74,0,'couro',5));borda(dv,.0025,cor=(.25,.135,.062))
textura('toigo_ankle_boots_male.jpg','sebastiao_botas',1024,lambda x:(x.mean(2,keepdims=True)/x.mean()*np.array((.42,.29,.19))));bo=item(b,'toigo_ankle_boots_male',obra('sebastiao_botas',62),1,.3)
# ---------------- cinto, bainha e medalha da Ordem de Cristo
ci=torno('cinto',[(.99,1.030),(1.03,1.034),(1.03,1.062),(.99,1.066)],72);V=pontos(ci.data);H=pontos(pe.data);H=H[np.abs(H[:,2]-1.06)<.02];rx=np.abs(H[:,0]).max()+.012;cy=(H[:,1].max()+H[:,1].min())/2;ry=np.ptp(H[:,1])/2+.012;V=V*[rx,ry,1]+[0,cy,-.010];V[:,2]-=.030*sm(.05,-.16,V[:,1]);cola(ci,V);tinge(ci,(.10,.045,.02));uv_caixa(ci,3);b.veste_osso(ci,'pelvis',.4,obra('0',52,0,'couro',5))
fi=caixa('fivela',(.052,.012,.046),(0,cy-ry-.008,1.010),.005);tinge(fi,OURO,0,.3);uv_caixa(fi,6);b.veste_osso(fi,'pelvis',.5,obra('0',30,92))
bh=tubo('bainha',[(.300+.060*q,-.110+.27*q,.985-.56*q) for q in(0,.25,.5,.75,1)],[.020,.019,.017,.014,.008],14,.45);tinge(bh,(.045,.020,.014));uv_caixa(bh,3);b.veste_osso(bh,'pelvis',.4,obra('0',44,0,'couro',5))
for k,(p,r) in enumerate((((.300,-.112,.989),.0235),((.359,.155,.435),.013))):o=tubo('boc',[p,(np.array(p)+np.array([.004,.018,-.037])*(1 if k==0 else -1)).tolist()],r,14,.5);tinge(o,OURO,0,.3);uv_caixa(o,6);b.veste_osso(o,'pelvis',.4,obra('0',30,92))
tp=arvore(pe);h=tp.ray_cast(Vector((0,-.6,1.255)),Vector((0,1,0)))[0];fita_=[]
for s in(1,-1):
    Q=[]
    for t in np.linspace(0,1,24):
        c=tp.ray_cast(Vector((s*(.004+.082*t**.9),-.6,1.268+.174*t)),Vector((0,1,0)))[0]
        if c:Q.append(np.array(c)+[0,-.004,0])
    fita_.append(tubo('corrente',Q,.0042,10))
fita_=junta_pecas('corrente',fita_);tinge(fita_,(.50,.05,.04));uv_caixa(fita_,6);b.veste_osso(fita_,'spine_03',.4,obra('0',70,0,'linho',8))
md=torno('medalha',[(0,.006),(.030,.006),(.034,.009),(.038,.006),(.038,0),(0,0)],40,'y');v=pontos(md.data);cruz=lambda X_,Y_,s:cruz_cristo(X_,Y_,0,0,s)
me2=grelha('esmalte',[[(x,-.0068,z) for x in np.linspace(-.029,.029,90)] for z in np.linspace(-.029,.029,90)]);v2=pontos(me2.data);cr=cruz(v2[:,0],v2[:,2],.026);bra=cruz(v2[:,0]*1.0,v2[:,2]*1.0,.026)&(((np.abs(v2[:,0])<.0018)&(np.abs(v2[:,2])<.019))|((np.abs(v2[:,2])<.0018)&(np.abs(v2[:,0])<.019)))
tinge(me2,np.where(bra[:,None],(.9,.9,.88),np.where(cr[:,None],(.62,.02,.02),(.88,.86,.80))));apaga_faces(me2,np.hypot(v2[:,0],v2[:,2])>.029)
for o,m_ in((md,obra('0',30,92)),(me2,obra('0',30))):
    if o is md:tinge(o,OURO,0,.3)
    v=pontos(o.data);v[:,1]=-np.abs(v[:,1]);cola(o,v+np.array(h)+[0,-.002,0]);uv_caixa(o,4);b.veste_osso(o,'spine_03',.5,m_)
# ---------------- capa curta com a cruz da Ordem de Cristo
def capa():
    V=[];F=[];na,nz=71,64;L=.86
    for i in range(nz):
        t=i/(nz-1)
        for j in range(na):u=j/(na-1)*2-1;a=u*(1.72-.30*t);r=.185+.135*t;V.append((math.sin(a)*r,.035+math.cos(a)*(.125+.27*t),1.452-.045*abs(u)**2-L*t+.02*math.sin(a*8)*t))
    for i in range(nz-1):
        for j in range(na-1):k=i*na+j;F.append((k,k+1,k+na+1,k+na))
    return objeto('capa',V,F),[(j/(na-1),1-i/(nz-1)) for i in range(nz) for j in range(na)]
ma,UV=capa();P=pontos(ma.data);UV=np.array(UV);ts=[arvore(b.base),arvore(pe)];ed=arestas(ma.data)
for _ in range(2):
    for i in range(len(P)):
        for t in ts:
            c,n_,_,_=t.find_nearest(Vector(P[i]));d=(Vector(P[i])-c).dot(n_)
            if d<.035 and (Vector(P[i])-c).length<.2:P[i]+=np.array(n_)*(.035-d)
    P=difunde(P,ed,3)
cola(ma,P);v=1-UV[:,1];W=b.pesos_do_corpo(P);k=sm(.08,.35,v)[:,None];fx=np.zeros_like(W);fx[:,b.nomes.index('spine_02')]=1;W=W*(1-k)+fx*k
for n in b.nomes:
    if n.startswith(('hand','lowerarm','thigh','calf','upperarm','clavicle')):W[:,b.nomes.index('spine_03')]+=W[:,b.nomes.index(n)];W[:,b.nomes.index(n)]=0
W=difunde(W,ed,8);V=simula(b,ma,W,dict(PAR,al=30,bl=0,el=-20),preso=(v<.04).astype(float),massa=.32,tens=16,dobra=1.8,corpos=[pe],folga=.006,auto=False)
# na pose de repouso, a capa passa por fora dos calções
b.mov.pose(lambda n,d=0:PAR.get(n,d));M=b.matrizes();Vp=b.dobra(V,W,False,M);tc=[]
for o in b.pecas:
    if o.name.startswith('calcao') or o is pe:tc.append(BVHTree.FromPolygons([Vector(q) for q in b.dobra(pontos(o.data),b.le_pesos(o),False,M)],[p.vertices[:] for p in o.data.polygons]))
d=np.zeros(len(Vp))
for i,q in enumerate(Vp):
    for t_ in tc:
        h=t_.ray_cast(Vector((q[0],1.2,q[2])),Vector((0,-1,0)))[0]
        if h is not None and h.y>0:d[i]=max(d[i],h.y+.016-q[1])
for _ in range(6):d=np.maximum(d,difunde(d,ed,12))
Vp[:,1]+=d;V=b.dobra(Vp,W,True,M);b.mov.limpa();cola(ma,V)
n=1024;Y_,X_=np.mgrid[0:n,0:n]/n;im=np.empty((n,n,3));im[:]=(.10,.20,.86);bd=np.minimum(np.minimum(X_,1-X_)*1.25,1-Y_);our=(np.abs(bd-.018)<.009)|(np.abs(bd-.072)<.004)|(np.hypot(((X_*22)%1-.5)/22*1.25,(1-Y_)-.045)<.011)|(np.hypot(((Y_*18)%1-.5)/18,np.minimum(X_,1-X_)*1.25-.045)<.011);im[our]=(.86,.66,.30)
c1=cruz_cristo((X_-.5)*1.25,Y_,0,.40,.19);c2=cruz_cristo((X_-.5)*1.25,Y_,0,.40,.172);im[c1]=(.93,.90,.82);im[c2]=(.74,.10,.09);im[((np.abs((X_-.5)*1.25)<.013)&(np.abs(Y_-.40)<.115))|((np.abs(Y_-.40)<.013)&(np.abs((X_-.5)*1.25)<.115))]=(.93,.90,.82)
textura(Image.fromarray((im*255).astype(np.uint8)),'sebastiao_capa_eq',1024,None,.03);por_uv(ma,UV);tinge(ma);b.veste(ma,W,.35,obra('sebastiao_capa_eq',80,0,'linho',12));engrossa(ma,.004);ma['dupla']=1
for s in(1,-1):
    c=tp.ray_cast(Vector((s*.118,-.6,1.400)),Vector((0,1,0)))[0] or Vector((s*.118,-.12,1.40));o=torno('broche',[(0,.014),(.008,.013),(.016,.008),(.021,.004),(.022,0)],20,'y');v=pontos(o.data);v[:,1]=-np.abs(v[:,1]);cola(o,v+np.array(c));tinge(o,OURO,0,.3);uv_caixa(o,6);b.veste_osso(o,'spine_03',.5,obra('0',30,92))
# ---------------- cabelo curto arruivado, buço e coroa
esc=cabelo_zona(b,'short02',1.5);zo=b.osso('eye_l').head_local;P=pontos(b.pele.data);topo=P[:,2].max();pl=Pelo(b,1.42);base=np.array((.23,.095,.030));pe_=lambda t,tl:esc[t].mean(1).clip(0,1)**1.4+1e-12;gp,gn=pl.raizes(3000,pe_);tp_=sm(.2,.7,gn[:,2])[:,None];r=ruido_suave(gp,55,3);r2=ruido_suave(gp,150,5)
c=(.016+.026*tp_[:,0])*(.6+.4*pl.valor(esc,gp).clip(0,1));fr_=sm(.02,-.09,gp[:,1])[:,None];d1=tp_*np.array([.95,-.40,-.05])*fr_+tp_*np.array([.1,.7,-.4])*(1-fr_)+(1-tp_)*np.array([0,.25,-1.]);G=pl.cresce(gp,gn,c,norm(gn*.45+d1*.6+r*.35),norm(d1+r*.6+r2*.35),7,1.5,(.0012,.007))
S=pl.enche(gp,G,14000,pe_,(.25,.7),.0016,.05);poe_fios(b,S,rng.uniform(.00026,.0004,len(S)),tons(len(S),base,.25,.2,1.6),so_perto=1);S=pl.enche(gp,G[:,[0,3,6]],1700,pe_);poe_fios(b,S,rng.uniform(.0014,.0022,len(S)),tons(len(S),base),so_longe=1)
B,c=sobrancelhas(b,pl,'eyebrow007',base*.55,1700,(.004,.007));poe_fios(b,B,rng.uniform(.0001,.00016,len(B)),c,so_perto=1);poe_fios(b,B[::8][:,[0,2,4]],.0008,c[::8],so_longe=1);olhos(b)
H=pontos(b.base.data);H=H[H[:,2]>zo.z+.05];zc=zo.z+.062;K=H[np.abs(H[:,2]-zc)<.02];rx=np.abs(K[:,0]).max()+.013;cy=(K[:,1].max()+K[:,1].min())/2;ry=np.ptp(K[:,1])/2+.013;na=320;a=np.linspace(0,2*np.pi,na,endpoint=False);nz=40;V=[];f=(a/(2*np.pi)*8)%1;d=np.abs(f-.5)*2   # d=0 no meio da flor
alto=.030+.012*(1-d)+.030*np.clip(1-(d/.40)**2,0,1)**.7*(1+.0*d)
for i,t in enumerate(np.linspace(0,1,nz)):V.append(np.stack([np.sin(a)*(rx+.012*t*t*(alto/.06)),cy-np.cos(a)*(ry+.012*t*t*(alto/.06)),zc+alto*t],1))
cr=grelha('coroa',V,True);tinge(cr,np.array(OURO)*1.05,0,.2);uv_caixa(cr,8);inc=Matrix.Translation((0,cy,zc))@Matrix.Rotation(math.radians(-7),4,'X')@Matrix.Translation((0,-cy,-zc));move(cr,inc);b.veste_osso(cr,'head',.6,obra('0',26,94,'lisa',2));engrossa(cr,.0035,1)
pc=[]
for z,r in((.003,.0036),(.027,.0028)):o=tubo('aro',[(math.sin(x)*(rx+.004),cy-math.cos(x)*(ry+.004),zc+z) for x in np.linspace(0,2*np.pi,90)],r,8);tinge(o,OURO,0,.3);uv_caixa(o,6);pc.append(o)
ge=[];pr=[]
for k in range(16):
    x=2*np.pi*k/16;m=k%2==1;p=np.array([math.sin(x)*(rx+.0055),cy-math.cos(x)*(ry+.0055),zc+.015]);bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=10,radius=1);o=bpy.context.object;q=(.0052,.0066,.0078) if m else (.004,.004,.004);move(o,Matrix.Translation(p)@Matrix.Rotation(x,4,'Z')@Matrix.Diagonal((q[1],q[0]*.7,q[2],1)));tinge(o,((.55,.01,.02) if k%4==1 else (.01,.16,.42)) if m else (.88,.86,.80),0,1);(ge if m else pr).append(o)
    if m:
        z_=zc+.030+.012+.030;bpy.ops.mesh.primitive_uv_sphere_add(segments=14,ring_count=10,radius=.0062);o=bpy.context.object;e=.012*(.078/.06);move(o,Matrix.Translation((math.sin(x)*(rx+e+.002),cy-math.cos(x)*(ry+e+.002),z_+.004)));tinge(o,(.90,.88,.82),0,1);pr.append(o)
for l,m_ in((pc,obra('0',30,92)),(ge,obra('0',10)),(pr,obra('0',22))):
    o=junta_pecas('joias',l);[setattr(p,'use_smooth',True) for p in o.data.polygons];move(o,inc);b.veste_osso(o,'head',.4,m_)
# ---------------- espada direita de cruz
n=40;V=[]
for i,t in enumerate(np.linspace(0,1,n)):
    w=(.0235-.007*t)*min(1,((1-t)/.07+.02))**.8;z=.06+.80*t;g=.0040*(1-.4*t);V.append([(0,-w,z),(g*.7,-w*.55,z),(g*.35,-w*.18,z),(g*.35,w*.18,z),(g*.7,w*.55,z),(0,w,z),(-g*.7,w*.55,z),(-g*.35,w*.18,z),(-g*.35,-w*.18,z),(-g*.7,-w*.55,z)])
la=grelha('lamina',V,True);tinge(la,(.62,.64,.67));uv_caixa(la,4);na_mao(b,'r',la,obra('0',16,96,'lisa',1))
pu=tubo('punho',[(0,0,-.066),(0,0,-.03),(0,0,.01),(0,0,.045)],[.0115,.0140,.0140,.012],14);tinge(pu,(.12,.02,.025));uv_caixa(pu,10);na_mao(b,'r',pu,obra('0',60,0,'couro',2))
gq=[tubo('g',[(0,-.115,.066),(0,-.100,.060),(0,-.04,.052),(0,0,.051),(0,.04,.052),(0,.100,.060),(0,.115,.066)],[.010,.0072,.0068,.0085,.0068,.0072,.010],12),torno('p',[(0,-.108),(.012,-.106),(.021,-.096),(.023,-.086),(.018,-.074),(.010,-.066),(0,-.064)],24)]
gq+=[tubo('anel',[(s*(.008+.030*math.sin(x)),-.034*math.cos(x),.055) for x in np.linspace(0,math.pi,16)],.0038,8) for s in(1,-1)];gq=junta_pecas('guarda',gq);tinge(gq,OURO,0,.3);uv_caixa(gq,6);na_mao(b,'r',gq,obra('0',28,94))
acaba_pele(b,esc,[gi,bo],[gi,pe,ru],tira=lambda P:(P[:,2]<.76)|((P[:,2]<1.40)&(np.abs(P[:,0])<.30)))
for o,l in((pe,[pe,ma,ru]),(ma,[ma,pe]),(ru,[ru,b.pele]),(cr,[cr])):acrescenta_ao(o,b.sombra_propria(o,l,raios=10))
exporta(b,mov)
