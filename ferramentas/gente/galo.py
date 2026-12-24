"""Galo de Barcelos com penas a sério: plumagem preta com brilho, corações e pintas, crista vermelha e cauda às cores."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read());exec(open(AQUI+'/coisas.py').read())
from movimentos import sen,cos_,chaves
O={'corpo':(None,(0,.10,.62),(0,-.12,.64)),'pescoco':('corpo',(0,-.15,.72),(0,-.215,.88)),'pescoco2':('pescoco',(0,-.215,.88),(0,-.25,1.02)),'cabeca':('pescoco2',(0,-.25,1.02),(0,-.30,1.10)),'cauda':('corpo',(0,.24,.70),(0,.42,.86))}
for l,k in(('l',1),('r',-1)):
    O|={'asa1_'+l:('corpo',(k*.12,-.07,.735),(k*.29,-.06,.75)),'asa2_'+l:('asa1_'+l,(k*.29,-.06,.75),(k*.47,-.09,.75)),'asa3_'+l:('asa2_'+l,(k*.47,-.09,.75),(k*.64,-.05,.75)),'fecha_'+l:('corpo',(k*.13,-.10,.72),(k*.13,.12,.66)),'perna_'+l:('corpo',(k*.085,.01,.52),(k*.085,.06,.31)),'canela_'+l:('perna_'+l,(k*.085,.06,.31),(k*.085,.03,.045)),'pe_'+l:('canela_'+l,(k*.085,.03,.045),(k*.085,-.08,.02))}
b=Coisa('galo',O);textura_pena('galo_pena');PN=obra('galo_pena',42)
# ---------------- animações
def asas(ab,a1=0,a2=0,a3=0,varre=0):
    g={}
    for l,k in(('l',1),('r',-1)):g|={'asa1_'+l:(0,-k*a1,k*varre,0,0,0,1 if ab else .001),'asa2_'+l:(0,-k*a2,k*varre*.5),'asa3_'+l:(0,-k*a3,k*varre*.6),'fecha_'+l:(0,0,0,0,0,0,.001 if ab else 1)}
    return g
def pernas(p,c,f,m=0):return {n+'_'+l:(v+(m if l=='l' else -m)*q,0,0) for l in 'lr' for n,v,q in(('perna',p,1),('canela',c,-.6),('pe',f,0))}
def parado(t):
    s=sen(t/3);v=round(1.4*sen(t/3+.1))*1.0+.35*sen(t/1.5);return asas(0)|pernas(0,0,0)|{'corpo':(1.2*s,0,0,0,0,.004*s),'pescoco':(4*s,0,7*v),'pescoco2':(-5*s,0,8*v),'cabeca':(4*s,5*v,12*v),'cauda':(-3*sen(t/3,.2),0,3*sen(t/1.5))}
def bate(f,am=38,base=8):return dict(a1=base+am*cos_(f),a2=.45*am*cos_(f-.10),a3=.75*am*cos_(f-.18))
def correr(t):
    f=t/.46;return asas(1,**bate(f),varre=5*sen(f))|pernas(52,-28,40,4*sen(f))|{'corpo':(-6+2*sen(f),0,0,0,0,.05*sen(f,.30)),'pescoco':(16,0,0),'pescoco2':(10-3*sen(f),0,0),'cabeca':(-22+3*sen(f),0,0),'cauda':(14+5*sen(f,.4),0,0)}
AT=chaves([(0,dict(c=-6,z=0,y=0,p=52,q=-28,n=16,h=-22,cl=14)),(.22,dict(c=-46,z=.16,y=.10,p=-20,q=-10,n=-14,h=6,cl=30)),(.40,dict(c=26,z=-.10,y=-.22,p=-34,q=34,n=34,h=-6,cl=-6)),(.54,dict(c=20,z=-.10,y=-.20,p=-20,q=20,n=28,h=-10)),(.8,dict(c=-4,z=.02,y=-.03,p=40,n=14)),(1.0,dict(c=-6,z=0,y=0,p=52,q=-28,n=16,h=-22,cl=14))])
def atacar(t):g=AT(t);f=t/.5;return asas(1,**bate(f+.1,44,14),varre=6*sen(f))|pernas(g['p'],g['q'],30,0)|{'corpo':(g['c'],0,0,0,g['y'],g['z']),'pescoco':(g['n'],0,0),'pescoco2':(g['n']*.7,0,0),'cabeca':(g['h'],0,0),'cauda':(g['cl'],0,0)}
CA=chaves([(0,dict(c=0,r=0,z=0,a=30,n=10)),(.35,dict(c=24,r=50,z=-.22,a=55,n=-20)),(.7,dict(c=8,r=96,z=-.46,a=10,n=10)),(1.1,dict(c=4,r=100,z=-.47,a=-6,n=24))])
def cair(t):g=CA(t);return asas(1,g['a'],g['a']*.4,g['a']*.3)|pernas(30,-20,30)|{'corpo':(g['c'],g['r'],0,0,0,g['z']),'pescoco':(g['n'],0,0),'pescoco2':(g['n'],0,8),'cauda':(-10,0,0)}
mov=Passos(b,dict(parado=(parado,3.0),correr=(correr,.46),atacar=(atacar,1.0),cair=(cair,1.1)))
# ---------------- corpo
bl=[((0,.03,.62),(.150,.245,.165),12),((0,-.12,.655),(.135,.135,.145)),((0,.22,.70),(.075,.10,.085),20)]+[((0,-.155-.095*k,.74+.29*k),(.098-.045*k,.098-.040*k,.075)) for k in np.linspace(0,1,8)]+[((0,-.275,1.075),(.043,.062,.050))]+[((s*.085,.015-.0*k+.045*k,.52-.20*k),(.078-.048*k,.092-.058*k,.07)) for s in(1,-1) for k in np.linspace(0,1,6)]
co=massa('corpo',bl,.010,6);P=pontos(co.data);sp=Pele(b,co);x,y,z=P.T
fixos=['corpo','pescoco','pescoco2','cabeca','cauda','perna_l','perna_r'];R_={'corpo':2.2,'cauda':.8,'cabeca':.8};W=b.pesos_ossos(P,fixos,5,R_);W=difunde(W,arestas(co.data),12)
cara_=(z>1.045)&(y<-.262)&(np.abs((z-1.075)/.045)**2+np.abs((y+.31)/.055)**2<1.6);cor=np.where(cara_[:,None],np.array((.50,.018,.014))*(1+.5*ruido_suave(P,160,2)[:,:1]),(.012,.013,.018));tinge(co,cor);uv_caixa(co,6);b.veste(co,W,.10,obra('0',62,0,'couro',1))
# ---------------- penas do corpo
preto=np.array((.012,.016,.026));verde=np.array((.010,.055,.040));azulado=np.array((.012,.022,.070));ouro=np.array((.72,.33,.035));verm=np.array((.55,.022,.016));branco=np.array((.80,.76,.66))
def zona(p):pesc=sm(.70,.80,p[:,2])*sm(.02,-.06,p[:,1]);cox=sm(.50,.44,p[:,2])*(np.abs(p[:,0])>.03);sela=sm(.08,.16,p[:,1])*sm(.62,.70,p[:,2]);return pesc,cox,sela
def cobre(n,so,f,K):
    pe=lambda t,tl:np.where(cara_[t].mean(1)>.2,0,1)*(1+1.6*(z[t].mean(1)>.78))+1e-9;p,nn=sp.raizes(n,pe);pesc,cox,sela=zona(p);r=ruido_suave(p,60,3)
    d=np.array([0,1.,-.42])[None]*(1-pesc-cox).clip(0)[:,None]+pesc[:,None]*np.array([0,.42,-1.])+cox[:,None]*np.array([0,.18,-1.])+np.stack([np.sign(p[:,0])*.35*pesc,0*pesc,0*pesc],1);d=d-nn*(d*nn).sum(1,keepdims=True)*.97+r*.12;alto=sm(1.04,.92,p[:,2])
    L=(.062+.030*sela+pesc*(.030+.050*alto))*(1-.25*cox)*rng.uniform(.8,1.2,n)*f;L=np.where(p[:,2]>1.05,L*.35,L);wd=(.030*(1-pesc)+.013*pesc)*rng.uniform(.85,1.15,n)*f**1.3;wd=np.where(p[:,2]>1.05,wd*.7,wd)
    c=preto+(verde-preto)*rng.random((n,1))*.8+(azulado-preto)*sm(-.2,.6,r[:,:1]);c2=c*2.0;q=pesc>.5;c=np.where(q[:,None],verm*.55*rng.uniform(.6,1.1,(n,1)),c);c2=np.where(q[:,None],ouro*rng.uniform(.7,1.25,(n,1)),c2)
    lado=np.abs(p[:,0])>.05;hh=coracao((p[:,1]+.115)/.062,(p[:,2]-.63)/.062);cc=(hh<0)&(~q)&(p[:,1]<-.0)&lado;c=np.where(cc[:,None],verm,c);c2=np.where(cc[:,None],verm*1.35,c2);pin=(~q)&(~cc)&(rng.random(n)<.085);c2=np.where(pin[:,None],np.where(rng.random((n,1))<.5,branco,ouro*1.2),c2)
    o,cv=penas('penas',p-nn*.004,d+nn*.10,nn,L,wd,c,K,.10,.16,1.1,.4,c2,.72);eq=np.repeat((sela>.55)&(p[:,1]>.10),K*3)*1.;cv=np.where(eq[:,None]>0,.9,cv);tinge(o,cv,eq,.0);b.veste(o,np.repeat(np.array([W[sp.kd.find(Vector(q_))[1]] for q_ in p]),K*3,0),1,PN);o[so]=1
cobre(7600,'so_perto',1.0,6);cobre(620,'so_longe',2.0,3)
# ---------------- cauda: foices compridas às cores
def cauda(n,so,K):
    k=np.arange(n);u=(k+.5)/n;cam=k%3;ang=np.radians(18+96*u+cam*3);ab=np.where(k%2,1,-1)*(.10+.20*rng.random(n))*(1-.6*u);p=np.stack([ab*.10,.245+.01*cam,.715+.03*np.sin(ang)],1).astype(float);d=np.stack([ab,np.cos(ang),np.sin(ang)],1);nn=np.stack([ab*.4,-np.sin(ang),np.cos(ang)],1);L=(.36+.30*np.sin(np.pi*np.clip(u*1.05,0,1))**.8)*rng.uniform(.9,1.08,n)
    pal=[None,verm*1.1,ouro,np.array((.02,.20,.07)),None,preto*1.5,branco];c=np.array([pal[i%7] if pal[i%7] is not None else (.9,.9,.9) for i in k]);eq=np.array([pal[i%7] is None for i in k])*1.
    o,cv=penas('cauda',p,d,-nn*0+nn,L,.062*rng.uniform(.85,1.1,n)*(1.5 if K<7 else 1),c*.55,K,.55,.14,.8,.35,c,.25);tinge(o,cv,np.repeat(eq,K*3),0);w=np.zeros((len(cv),len(b.nomes)),np.float32);w[:,b.nomes.index('cauda')]=1;b.veste(o,w,1,PN);o[so]=1
cauda(46,'so_perto',14);cauda(21,'so_longe',5)
# ---------------- asas
def asa_aberta(k,l,so,K,den,f):
    B=[np.array(O[f'asa{i}_{l}'][1]) for i in(1,2,3)]+[np.array(O['asa3_'+l][2])];osso=b.nomes.index;pd=np.array([0,0,1.])
    def fila(nome,q0,q1,n,dirs,L,wd,c,c2,eq,sobe,m=.7):
        s=np.linspace(q0,q1,n);i=np.minimum(s.astype(int),2);p=np.array([B[a]+(B[a+1]-B[a])*(v-a) for a,v in zip(i,s)])+pd*sobe;a=np.interp(s,(0,1,2,3),dirs);d=np.stack([k*np.sin(np.radians(a)),np.cos(np.radians(a)),0*a-.02],1);o,cv=penas(nome,p-d*.02,d,np.repeat(pd[None],n,0),np.interp(s,(0,1,2,3),L)*rng.uniform(.96,1.04,n),wd*f,np.broadcast_to(c,(n,3)),K,.10,.10,.9,.45,np.broadcast_to(c2,(n,3)),m);tinge(o,cv,eq,0);w=np.zeros((len(cv),len(b.nomes)),np.float32);w[np.arange(len(cv)),np.repeat([osso(f'asa{a+1}_{l}') for a in i],K*3)]=1;b.veste(o,w,1,PN);o[so]=1
    fila('remiges',.3,3,int(24*den),(2,2,14,72),(.24,.30,.36,.42),.056,preto*1.3,azulado*1.8,0,0)
    fila('cob1',.15,2.9,int(26*den),(2,2,12,66),(.17,.20,.22,.22),.050,(.9,.9,.9),(.9,.9,.9),1,.008)
    fila('cob2',.1,2.8,int(28*den),(2,2,10,60),(.115,.13,.14,.13),.040,verm*.8,verm*1.2,0,.016);fila('cob3',.05,2.7,int(30*den),(4,4,8,50),(.075,.08,.085,.08),.032,ouro*.7,ouro*1.2,0,.022);fila('cob4',.05,2.7,int(32*den),(4,4,8,40),(.045,.05,.05,.05),.030,preto*1.4,verde*1.5,0,.028)
    if so=='so_perto':fila('bordo',.0,2.8,46,(-2,0,4,30),(.035,.035,.035,.035),.026,preto,branco,0,.026)
    br=tubo('osso_asa',[*(B[0]*(1-t)+B[1]*t for t in(0,.5)),*(B[1]*(1-t)+B[2]*t for t in(0,.5)),*(B[2]*(1-t)+B[3]*t for t in(0,.5,.9))],[.030,.028,.024,.020,.017,.012,.006],10);tinge(br,preto);uv_caixa(br,4);b.veste(br,b.pesos_ossos(pontos(br.data),[f'asa{i}_{l}' for i in(1,2,3)],6),.3 if so=='so_perto' else 1,PN);br[so]=1
def asa_fechada(k,l,so,K,den,f):
    tc=sp.bv
    def fila(nome,y0,y1,z0,z1,n,ang,L,wd,c,c2,eq,sobe,m=.7):
        s=np.linspace(0,1,n);P0=np.stack([0*s+k*.5,y0+(y1-y0)*s,z0+(z1-z0)*s],1);p=[];nn=[]
        for q in P0:h=tc.ray_cast(Vector(q),Vector((-k,0,0)));h=h if h[0] is not None else tc.find_nearest(Vector(q));p.append(h[0]);nn.append(h[1])
        p=np.array(p);nn=norm(np.array(nn)*.5+[k,0,.1]);a=np.radians(ang[0]+(ang[1]-ang[0])*s);d=np.stack([0*s,np.cos(a),np.sin(a)],1);o,cv=penas(nome,p+nn*sobe,d,nn,(L[0]+(L[1]-L[0])*s),wd*f,np.broadcast_to(c,(n,3)),K,.16,.16,.9,.5,np.broadcast_to(c2,(n,3)),m);tinge(o,cv,eq,0);w=np.zeros((len(cv),len(b.nomes)),np.float32);w[:,b.nomes.index('fecha_'+l)]=1;b.veste(o,w,1,PN);o[so]=1
    N_=lambda q:max(3,int(q*den))
    fila('f1',.02,.10,.55,.66,N_(9),(-22,-8),(.24,.22),.048,preto*1.3,azulado*1.8,0,.010);fila('f2',-.04,.10,.56,.72,N_(13),(-26,-14),(.20,.17),.046,(.9,.9,.9),(.9,.9,.9),1,.020);fila('f3',-.08,.06,.575,.735,N_(12),(-28,-16),(.12,.10),.040,verm*.8,verm*1.2,0,.030);fila('f4',-.11,.03,.585,.74,N_(12),(-28,-18),(.085,.075),.034,ouro*.7,ouro*1.2,0,.036);fila('f5',-.135,.00,.60,.745,N_(13),(-30,-20),(.06,.055),.032,preto*1.4,verde*1.5,0,.040);fila('f6',-.15,-.03,.62,.745,N_(12),(-30,-20),(.045,.04),.030,preto,branco,0,.040)
for k,l in((1,'l'),(-1,'r')):
    for q in(asa_aberta,asa_fechada):q(k,l,'so_perto',9,1.0,1.0);q(k,l,'so_longe',4,.5,1.8)
# ---------------- cabeça: crista, barbelas, bico e olhos
c=[(-.335,1.095),(-.352,1.120),(-.350,1.158),(-.330,1.135),(-.318,1.180),(-.300,1.145),(-.283,1.200),(-.262,1.152),(-.240,1.198),(-.226,1.146),(-.196,1.176),(-.200,1.130),(-.170,1.135),(-.190,1.105),(-.215,1.085),(-.27,1.095)]
cr=objeto('crista',[(0,y_,z_) for y_,z_ in c],[tuple(range(len(c)))]);bm=bmesh.new();bm.from_mesh(cr.data);bmesh.ops.triangulate(bm,faces=bm.faces);bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=2,use_grid_fill=True);bm.to_mesh(cr.data);bm.free();engrossa(cr,.018,0);subdiv(cr,1);v=pontos(cr.data);v[:,0]+=.006*np.sin(v[:,1]*70)*sm(1.12,1.19,v[:,2]);cr.data.vertices.foreach_set('co',v.astype(np.float32).ravel())
ba=massa('barbela',[((s*.020,-.335+.003*k,1.030-.016*k),(.0105,.020,.022)) for s in(1,-1) for k in range(4)],.0045,5);or_=massa('orelha',[((s*.043,-.262,1.052),(.008,.016,.022)) for s in(1,-1)],.004,3)
for o,cc in((cr,(.62,.016,.014)),(ba,(.58,.016,.016)),(or_,(.70,.62,.52))):v=pontos(o.data);tinge(o,np.array(cc)*(1+.6*ruido_suave(v,140,2)[:,:1]),0,.25);uv_caixa(o,14);b.veste_osso(o,'cabeca',.4,obra('0',48,0,'couro',1))
bi=junta_pecas('bico',[tubo('s',[(0,-.315,1.082),(0,-.345,1.082),(0,-.375,1.074),(0,-.396,1.056)],[.021,.017,.011,.002],14),tubo('i',[(0,-.315,1.064),(0,-.345,1.062),(0,-.372,1.058)],[.015,.011,.002],12)]);tinge(bi,(.62,.40,.13));uv_caixa(bi,6);b.veste_osso(bi,'cabeca',.5,obra('0',32,0,'lisa',1));ol=[]
for s in(1,-1):
    o=torno('olho_g',[(0,.0125)]+[(.0125*math.sin(a),.0125*math.cos(a)) for a in np.linspace(.1,math.pi/2,9)]+[(.0125,-.004)],24,'y');v=pontos(o.data);r=np.linalg.norm(v[:,[0,2]],axis=1);tinge(o,np.where((r<.0058)[:,None],(.004,.004,.004),np.where((r<.0105)[:,None],(.80,.26,.02),(.02,.01,.01))),0,.5)
    d=Vector((s*.95,-.28,.08)).normalized();h=sp.bv.ray_cast(Vector((s*.3,-.302,1.088)),Vector((-s,0,0)));qv=np.array(h[0])-np.array(d)*.005;move(o,Matrix.Translation(Vector(qv))@Vector(d).to_track_quat('-Y','Z').to_matrix().to_4x4());ol.append(o)
ol=junta_pecas('olhos_g',ol)
uv_caixa(ol,1);b.veste_osso(ol,'cabeca',.6,obra("0",28))
# ---------------- pernas com escamas, dedos, garras e esporões
for k,l in((1,'l'),(-1,'r')):
    xx=k*.085;pc=[tubo('t',[(xx,.055-.0*t+(.03-.06)*t+.005,.335-.29*t) for t in np.linspace(0,1,60)],[.0165+.0015*(i%4<2)+.006*math.exp(-((i-1)/6)**2)+.004*math.exp(-((i-58)/5)**2) for i in range(60)],14)];gar=[];dd=[(-34,.115),(0,.14),(34,.115),(180,.065)]
    for a,L in dd:
        a=math.radians(a);d=np.array([math.sin(a),-math.cos(a),0]);p0=np.array([xx,.03,.04]);pp=[p0+d*L*t+np.array([0,0,-.022*sm(0,.4,t)+.008*math.sin(t*math.pi*2.2)*(t<.95)]) for t in np.linspace(0,1,26)];pc.append(tubo('d',pp,[.0135-.0045*t+.0012*(i%3==0) for i,t in enumerate(np.linspace(0,1,26))],10));e=pp[-1];gar.append(tubo('g',[e-d*.004+[0,0,.002],e+d*.016+[0,0,.004],e+d*.030+[0,0,-.006],e+d*.038+[0,0,-.016]],[.0075,.0062,.004,.0008],8))
    gar.append(tubo('esp',[(xx-k*.008,.045,.13),(xx-k*.022,.070,.135),(xx-k*.028,.092,.150)],[.009,.006,.001],8));w0=b.pesos_ossos
    pe=junta_pecas('perna',pc);v=pontos(pe.data);tinge(pe,np.array((.62,.36,.07))*(1+.35*ruido_suave(v,120,2)[:,:1]));uv_caixa(pe,14);ww=b.pesos_ossos(v,['canela_'+l,'pe_'+l],7);b.veste(pe,ww,.45,obra('0',50,0,'couro',1));gr=junta_pecas('garras',gar);tinge(gr,(.10,.075,.05));uv_caixa(gr,8);b.veste(gr,b.pesos_ossos(pontos(gr.data),['canela_'+l,'pe_'+l],7),.4,obra('0',30))
acrescenta_ao(co,b.sombra_propria(co,[co],raios=10));exporta(b,mov)
