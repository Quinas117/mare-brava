"""D. Afonso Henriques: cota de malha até ao joelho, sobreveste branca com a cruz azul, capa da cor da equipa, espada e escudo em amêndoa.
É o infante de 1128, de cabeça descoberta, que ensina a jogar. MB_VAR=b faz o Conquistador, de elmo com nasal e barba cheia, que não entra no jogo."""
import sys,os;G_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,G_);VAR=os.environ.get('MB_VAR','a');N_='afonso' if VAR=='a' else 'afonso_'+VAR
exec(open(G_+'/gente.py').read());exec(open(G_+'/coisas.py').read())
from movimentos import *
exec(open(G_+'/povo.py').read())
T='rehmanpolanski_viking_';novo=VAR=='a'
rosto=dict(noseWidth=.05,noseHump=.25,noseLength=.1,chinWidth=.3,chinProminent=.3,headWidth=.05,cheekbones=.35,lips=.1,eyeSize=.1) if novo else dict(noseWidth=.2,noseHump=.45,chinWidth=.45,chinProminent=.3,headWidth=.2,cheekbones=.4,noseSize=.2)
b=Boneco(N_,dict(gender=1,age=.5 if novo else .66,muscle=.78 if novo else .92,weight=.52 if novo else .62,race=dict(african=0,asian=0,caucasian=1)),rosto,['eyebrow007','culturalibre_hair_05','rehmanpolanski_beard_viking',T+'tunic',T+'pants',T+'boots'],.04,olhos='brown')
pele_tex(N_,.05,'young' if novo else 'middleage',tinta=(1.02,.95,.91))
OURO=(.80,.47,.13);ACO=(.55,.57,.60)
PAR=dict(tl=-6,cl=8,tr=4,cr=6,al=34,ar=30,bl=-2,br=-24,el=-48,er=-34,dl=-6,s1=2,tyl=3,tyr=5,pz=10,sz=-4,hz=-6,hx=-3,ml=1.2,mr=1.25)
def parado(t):
    g=dict(PAR);s=sen(t/2);g.update(s1=2+1.5*s,ar=30-2*s,er=-34-3*s,hz=-6+6*sen(t/2,.2));return g
Z0={**PAR,'px':0}
erguer=chaves([(0,Z0),(.35,dict(ar=36,br=6,er=-66,s1=7,sz=-10,hz=-8,hx=2)),(.80,dict(ar=20,br=-76,er=-10,s1=-1,sz=9,hz=2,hx=-6)),(1.05,dict(ar=22,br=-70,er=-14,s1=0,sz=7,hz=1,hx=-5)),(2.4,dict(ar=22,br=-72,er=-13,s1=0,sz=8,hz=1,hx=-6))])   # aponta para o castelo, no título
mov=Movimentos(b,fecha,dict(parado=(parado,2.0),erguer=(lambda t:{**PAR,**erguer(t)},2.4)))
def folga_na_pose(o,W,alvos,d,modo,voltas=12,par=None):
    par=par or PAR;b.mov.pose(lambda n,q=0:par.get(n,q));M=b.matrizes();Vp=b.dobra(pontos(o.data),W,False,M);ed=arestas(o.data);D=np.zeros(len(Vp));tc=[]
    for a_ in alvos:tc.append(BVHTree.FromPolygons([Vector(q) for q in b.dobra(pontos(a_.data),b.le_pesos(a_),False,M)],[p.vertices[:] for p in a_.data.polygons]))
    dr=np.tile([0.,1,0],(len(Vp),1))
    if modo=='raio':c0=Vp.mean(0);dr=norm((Vp-[c0[0],c0[1],0])*[1,1,0])
    for i,q in enumerate(Vp):
        for t_ in tc:
            h=t_.ray_cast(Vector(q+dr[i]*.6),Vector(-dr[i]),.75)
            if h[0] is not None and (modo!='raio' or h[3]<.6+.5):D[i]=max(D[i],.6-h[3]+d)
    if modo!='raio':D=np.minimum(D,.35)
    else:D=np.minimum(D,.14)
    for _ in range(voltas):D=np.maximum(D,difunde(D,ed,8 if modo=='raio' else 40))
    D=difunde(D,ed,0 if modo=='raio' else 6);Vp=Vp+dr*D[:,None];log('folga',o.name,D.max());V=b.dobra(Vp,W,True,M);b.mov.limpa();cola(o,V)
# ---------------- malha de ferro: anéis entrelaçados
n=1024;Y_,X_=np.mgrid[0:n,0:n]/n*26;h=np.zeros((n,n))
for ox,oy in((0,0),(.5,.5)):
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            u=(X_+ox)%1-.5+dx;w=(Y_+oy)%1-.5+dy;r=np.hypot(u,w*1.12);h=np.maximum(h,np.clip(1-(np.abs(r-.42)/.13)**2,0,1)**.5*(.75+.25*np.sin(np.arctan2(w,u)+(0 if ox else np.pi))))
c=.10+.62*h;im=Image.fromarray((np.stack([c*.97,c*.985,c],2)*255).clip(0,255).astype(np.uint8));textura(im,'afo_malha',1024,None,.10)
MALHA=obra('afo_malha',42,72)
def em_malha(o,k=9.):uv_caixa(o,k)
# ---------------- cota de malha: a túnica, com capuz ou gola
tu=item(b,T+'tunic',MALHA,1,.35);P=pontos(tu.data);cola(tu,P+normais(tu.data)*.004);corta_campo(tu,np.where(np.abs(pontos(tu.data)[:,0])<.28,b.osso('pelvis').head_local.z-pontos(tu.data)[:,2],-1));em_malha(tu);tinge(tu,(.80,.82,.86));W_=b.le_pesos(tu)
P=pontos(tu.data);zq=P[:,2].min();log('tunica',P.min(0),P.max(0));W_tu=b.le_pesos(tu)
textura(T+'pants.jpg','afo_calcas',1024,lambda x:x.mean(2,keepdims=True)*np.array((.62,.50,.42)));textura(T+'boots.jpg','afo_botas',1024,lambda x:x*.62)
ca=item(b,T+'pants',obra('afo_calcas',88),1,.25);bo=item(b,T+'boots',obra('afo_botas',62),1,.3)
zo,cy,rx,ry,zt=medidas();zn=b.osso('neck_01').head_local.z;zs=b.osso('upperarm_l').head_local.z;xs=abs(b.osso('upperarm_l').head_local.x);zc=b.osso('pelvis').head_local.z+.06
# ---------------- sobreveste branca com a cruz: peito tirado da cota, saia em grelha até ao joelho
def tronco(P):
    x,y,z=P.T;ax=np.abs(x);fr=y<cy;gola=zn-.005-.055*np.clip(1-(ax/.10)**2,0,1)*fr;return np.maximum(np.maximum(np.where(ax<.12,z-gola,-1),zc-.03-z),ax-(xs-.012+.03*sm(zs-.05,zs-.2,z)))
so=copia(b.base,'sobreveste');so.modifiers.clear();corta_campo(so,tronco(pontos(so.data)));solda(so);maior_ilha(so);uniforme(so,.012,3);alisa(so,10,.5);W=difunde(b.pesos_do_corpo(pontos(so.data)),arestas(so.data),6);so.data.update();cola(so,pontos(so.data)+normais(so.data)*.028);fora_de(so,[tu],.009,.10);alisa(so,5,.5);fora_de(so,[tu],.009,.10)
na,nz=132,44;zf=.50;ts=[arvore(so),arvore(tu),arvore(b.base)];V=[];a=np.linspace(0,2*np.pi,na,endpoint=False);R0=np.zeros(na)
for j,x in enumerate(a):
    d=Vector((math.sin(x),-math.cos(x),0))
    for z in(zc-.02,zc,zc+.02):
        for t in ts:
            q=t.ray_cast(Vector((0,cy,z))+d*.5,-d,.5)
            if q[0] is not None:R0[j]=max(R0[j],.5-q[3])
for _ in range(6):R0=.5*R0+.25*(np.roll(R0,1)+np.roll(R0,-1))
R1=np.zeros((nz,na))
for i,t in enumerate(np.linspace(0,1,nz)):R1[i]=R0+.012+.075*t**.8+.016*t*np.sin(a*9+.6)
z=np.linspace(zc+.012,zf,nz);V=np.stack([np.sin(a)[None]*R1,cy-np.cos(a)[None]*R1,np.repeat(z[:,None],na,1)],2);sa=grelha('saia',V,True);arruma_normais(sa);P=pontos(sa.data);v=np.repeat(np.linspace(0,1,nz),na)
W2=b.pesos_do_corpo(P);k=sm(.02,.5,v)[:,None]*.45;pv=np.zeros_like(W2);pv[:,b.nomes.index('pelvis')]=1;W2=W2*k+pv*(1-k)
for nn in b.nomes:
    if nn.startswith(('hand','lowerarm','upperarm')):W2[:,b.nomes.index('pelvis')]+=W2[:,b.nomes.index(nn)];W2[:,b.nomes.index(nn)]=0
W2=difunde(W2,arestas(sa.data),12);Vs=simula(b,sa,W2,dict(PAR,al=70,ar=70,bl=0,br=0,dl=0),preso=sm(.10,.03,v),massa=.32,tens=15,dobra=1.3,quadros=44,entrada=20,folga=.012,auto=False);cola(sa,Vs)
folga_na_pose(sa,W2,[ca],.016,'raio')
BR=np.array((.84,.82,.76));AZ=np.array((.030,.085,.42))
def cruz(X_,Y_,c,l,h1,h2,ab):
    dx,dy=np.abs(X_),np.abs(Y_-c);v=(dx<l*(1+.55*np.clip((dy-h1*.35)/(h1*.65),0,1)**1.5))&(Y_<c+h1)&(Y_>c-h2);return v|((dy<l*(1+.55*np.clip((dx-ab*.35)/(ab*.65),0,1)**1.5))&(dx<ab))
def folha_cruz(nome,fundo,*q):
    n=1024;Y_,X_=np.mgrid[0:n,0:n]/n;m=cruz(X_-.5,.5-Y_,*q);im=np.empty((n,n,3));im[:]=fundo;im[m]=(.10,.21,.55);im=Image.fromarray((im*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8));textura(im,nome,1024,None,.01)
folha_cruz('afo_sobreveste',(.93,.92,.88),0,.034,.150,.170,.125);folha_cruz('afo_escudo',(.90,.88,.82),.12,.040,.32,.50,.225)
def pinta_cruz(o):
    P=pontos(o.data);N=normais(o.data);x,y,z=P.T;zc_=zs-.125;tinge(o,(.92,.92,.92));u=np.stack([.5+x,.5+z-zc_],1);u[N[:,1]>.15]=(.03,.03);por_uv(o,u)
so_l=copia(so,'so_l');sa_l=copia(sa,'sa_l');[b.grava_pesos(o_,w_) for o_,w_ in((so_l,W),(sa_l,W2))]
subdiv(so,1);W=pesos_perto(pontos(b.base.data),b.W0,pontos(so.data));W=difunde(W,arestas(so.data),6);pinta_cruz(so);b.veste(so,W,.35,obra('afo_sobreveste',90,0,'linho',22));z=pontos(sa.data)[:,2];ba=(v>.955);tinge(sa,np.where(ba[:,None],AZ,BR));uv_caixa(sa,1);b.veste(sa,W2,.35,obra('0',90,0,'linho',8))
borda(so,.0045,AZ,obra('0',85,0,'linho',8),fica=lambda q:q[:,2].mean()>zc+.05);engrossa(so,.003);b.veste(so,b.le_pesos(so),.35,obra('afo_sobreveste',90,0,'linho',22));engrossa(sa,.004);b.veste(sa,b.le_pesos(sa),.35,obra('0',90,0,'linho',8));sa['dupla']=1
# cinto com fivela e ponta caída
ci=torno('cinto',[(1.0,-.024),(1.022,-.020),(1.022,.020),(1.0,.024)],na);P=pontos(ci.data);an=np.arctan2(P[:,0],-P[:,1]);r=np.hypot(P[:,0],P[:,1]);RR=np.interp(an%(2*np.pi),np.r_[a,2*np.pi],np.r_[R0,R0[0]])+.022;cola(ci,np.stack([np.sin(an)*RR*r,cy-np.cos(an)*RR*r,zc+.008+P[:,2]],1));tinge(ci,(.13,.055,.022));uv_caixa(ci,3);b.veste_osso(ci,'pelvis',.4,obra('0',50,0,'couro',5));fy=cy-RR.max()*0-R0[0]-.022
fi=junta_pecas('fivela',[tubo('f',[(.030*math.cos(x),fy-.008,zc+.008+.030*math.sin(x)) for x in np.linspace(0,2*math.pi,30)],.0055,8),caixa('esp',(.05,.006,.006),(0,fy-.012,zc+.008),.002)]);tinge(fi,OURO,0,.3);uv_caixa(fi,6);b.veste_osso(fi,'pelvis',.4,obra('0',30,92));b.cy=cy
# ---------------- capa comprida, como a do Viriato, mas aberta à frente e com firmal
def capa():
    V=[];F=[];na,nz=71,64;L=1.24
    for i in range(nz):
        t=i/(nz-1)
        for j in range(na):u=j/(na-1)*2-1;a_=u*(1.42-.22*t);r=.19+.15*t;V.append((math.sin(a_)*r,cy+.02+math.cos(a_)*(.135+.24*t),zn+.035-.055*abs(u)**2-L*t+.02*math.sin(a_*8)*t))
    for i in range(nz-1):
        for j in range(na-1):k=i*na+j;F.append((k,k+1,k+na+1,k+na))
    return objeto('capa',V,F),[(j/(na-1),1-i/(nz-1)) for i in range(nz) for j in range(na)]
ma,UV=capa();UV=np.array(UV);fora_de(ma,[tu,so,b.base],.050,.22);fora_de(ma,[tu,so,b.base],.046,.22);P=pontos(ma.data);vv=1-UV[:,1];W=b.pesos_do_corpo(P);k=sm(.08,.35,vv)[:,None];fx=np.zeros_like(W);fx[:,b.nomes.index('spine_02')]=1;W=W*(1-k)+fx*k
for nn in b.nomes:
    if nn.startswith(('hand','lowerarm','thigh','calf','upperarm','clavicle')):W[:,b.nomes.index('spine_03')]+=W[:,b.nomes.index(nn)];W[:,b.nomes.index(nn)]=0
W=difunde(W,arestas(ma.data),8);V=simula(b,ma,W,dict(PAR,al=34,bl=0,el=-20,br=0,er=-20,dl=0),preso=(vv<.04).astype(float),massa=.32,tens=16,dobra=1.8,folga=.035,auto=False);cola(ma,V)
folga_na_pose(ma,W,[so,sa,tu],.022,'tras',4)
bd=np.minimum(np.minimum(UV[:,0],1-UV[:,0])*1.2,1-(1-UV[:,1]));our=(bd>.012)&(bd<.045);tinge(ma,np.where(our[:,None],(.80,.62,.30),(.85,.85,.85)),np.where(our,0.,1.));uv_caixa(ma,1);b.veste(ma,W,.35,obra('0',86,0,'linho',6));engrossa(ma,.004);b.veste(ma,b.le_pesos(ma),.35,obra('0',86,0,'linho',6));ma['dupla']=1
tp=arvore(so);na_frente_=lambda x,z:tp.ray_cast(Vector((x,-.6,z)),Vector((0,1,0)))
for s_ in(1,-1):
    h_=na_frente_(s_*(xs-.045),zs+.010);o=torno('firmal',[(0,.016),(.010,.014),(.018,.009),(.026,.010),(.030,.004),(.030,-.004)],28);move(o,Matrix.Translation(h_[0])@h_[1].to_track_quat('Z','Y').to_matrix().to_4x4());tinge(o,OURO,0,.3);uv_caixa(o,6);b.veste_osso(o,'spine_03',.5,obra('0',30,92))
Q=[]
for x_ in np.linspace(-1,1,31):
    h_=na_frente_(x_*(xs-.055),zs+.010-.040*(1-x_*x_))
    if h_[0] is not None:Q.append(np.array(h_[0])+np.array(h_[1])*.008)
co=tubo('cordao',Q,.0048,10);tinge(co,OURO,0,.2);uv_caixa(co,6);b.veste_osso(co,'spine_03',.5,obra('0',34,90))
# ---------------- capuz de malha: na cabeça (b) ou caído à volta do pescoço (a)
if novo:
    n=96;V=[]
    for i,x in enumerate(np.linspace(0,1,22)):
        f=-2.2+x*5.0;aa=np.linspace(0,2*np.pi,n,endpoint=False);tr=(1-np.cos(aa))/2;g=.019+.022*tr;R=.074+.008*tr+g*(1+np.cos(f));V.append(np.stack([np.sin(aa)*R*1.02,b.osso('neck_01').head_local.y+.004-np.cos(aa)*R*1.02,zn+.020+.024*tr+g*.80*np.sin(f)+.006*np.sin(aa*5+x*4)-.020*(1-tr)],1))
    cz=grelha('capuz',V,True);arruma_normais(cz);em_malha(cz);tinge(cz,(.80,.82,.86));b.veste(cz,difunde(b.pesos_do_corpo(pontos(cz.data),[(('head','clavicle_l','clavicle_r','upperarm_l','upperarm_r'),'spine_03')]),arestas(cz.data),8),.5,MALHA)
else:
    qz=queixo_z();y0=pontos(b.base.data)[:,1].min()
    def f_c(P):
        x,y,z=P.T;ro=np.where(y<cy+.0,1-np.hypot(x/.066,(z-(zo.z-.040))/(.098)),-1.);baixo=(zn-.035)-z;return np.maximum(ro*.1,np.maximum(baixo,np.abs(x)-.13))
    cz=copia(b.base,'capuz');cz.modifiers.clear();corta_campo(cz,f_c(pontos(cz.data)));solda(cz);maior_ilha(cz);uniforme(cz,.008,3);alisa(cz,26,.6);cola(cz,pontos(cz.data)+normais(cz.data)*.010);alisa(cz,4,.5);em_malha(cz);tinge(cz,(.80,.82,.86));Wc=difunde(b.pesos_do_corpo(pontos(cz.data)),arestas(cz.data),8);b.veste(cz,Wc,.45,MALHA);borda(cz,.0055,(.16,.08,.035),obra('0',60,0,'couro',5),W=Wc,fica=lambda q:q[:,2].mean()>zn+.06);engrossa(cz,.003);b.veste(cz,b.le_pesos(cz),.45,MALHA)
    # elmo cónico com nasal
    r1,r2=rx+.030,ry+.030;zb=zo.z+.046;zt_=zt+.105;perf=[(1.0,0),(1.035,.004),(1.035,.030),(1.0,.034)]+[((1-q**1.55)**.92,.034+(zt_-zb-.034)*q) for q in np.linspace(.01,.995,24)]+[(0,zt_-zb+.002)]
    el=torno('elmo',perf,64);v_=pontos(el.data);h_=v_[:,2].copy();aa=np.arctan2(v_[:,0],-v_[:,1]);rr=np.hypot(v_[:,0],v_[:,1]);cris=np.maximum(0,1-np.abs(((aa/(np.pi/2)+.5)%1)-.5)/.05)*(h_>.035);cola(el,np.stack([v_[:,0]*r1*(1+.03*cris),cy+v_[:,1]*r2*(1+.03*cris),zb+h_],1));our=(h_<.036)|(cris>.3);am=ruido_suave(pontos(el.data),70,2)[:,:1];tinge(el,np.where(our[:,None],np.array(OURO),np.array(ACO)*(1+.35*am)));uv_caixa(el,5);b.veste_osso(el,'head',.6,obra('0',30,94,'lisa',2))
    V=[];yb=cy-r2*1.035
    for i,t in enumerate(np.linspace(0,1,14)):w_=.0115+.005*sm(.6,1,t);zz=zb+.030-.084*t;yy=min(yb-.002,-9 if 0 else yb-.004-.010*math.sin(math.pi*min(1,t*1.1)));V.append([(s_*w_,yy+.0025*abs(s_)*2-.004*(1-abs(s_)),zz) for s_ in(-1,-.5,0,.5,1)])
    ns=grelha('nasal',V);engrossa(ns,.005);tinge(ns,OURO);uv_caixa(ns,5);b.veste_osso(ns,'head',.6,obra('0',30,92,'lisa',2))
# ---------------- cabelo e barba
base=np.array((.045,.023,.011)) if novo else np.array((.038,.019,.009));P=pontos(b.pele.data)
esc=cabelo_zona(b,'culturalibre_hair_05',zn+.05,.05);bb=cabelo_zona(b,'rehmanpolanski_beard_viking',zn,.022,3)*(P[:,1]<cy+.0);pl=Pelo(b,zn-.05)
if novo:
    pe=lambda t,tl:esc[t].mean(1).clip(0,1)**1.5+1e-12;gp,gn=pl.raizes(1900,pe);r=ruido_suave(gp,55,8);tp_=sm(.35,.85,gn[:,2])[:,None];fr=sm(.02,-.07,gp[:,1]-cy)[:,None];sx=np.tanh((gp[:,0]+.012)/.016)[:,None];c=.060+.060*sm(cy-.03,cy+.05,gp[:,1])
    G=pl.cresce(gp,gn,c,norm(gn*.22+tp_*(sx*np.array([.95,0,0])+np.array([0,.40,.05]))+(1-tp_)*np.array([0,.35,-.8])+r*.12),norm(np.array([0,.30,-1.])+sx*(np.array([.12,0,0])+fr*np.array([1.3,.45,.1]))+r*.22),8,1.3,(.0015,.008));G+=np.sin(np.linspace(0,7,8))[None,:,None]*norm(r[:,None]+1e-6)*.0028
    S=pl.enche(gp,G,15000,pe,(.3,.75),.0024,.05);poe_fios(b,S,rng.uniform(.00028,.00044,len(S)),tons(len(S),base,.25,.18,1.6),so_perto=1);S=pl.enche(gp,G[:,[0,3,7]],1500,pe,(.3,.7),.003);poe_fios(b,S,rng.uniform(.0017,.0026,len(S)),tons(len(S),base),so_longe=1)
pb=lambda t,tl:bb[t].mean(1).clip(0,1)**1.3+1e-12;gp,gn=pl.raizes(1500,pb);r=ruido_suave(gp,80,4);q_=sm(zo.z-.055,zo.z-.115,gp[:,2])*sm(.06,.0,np.abs(gp[:,0]));c=(.010+.010*q_) if novo else (.026+.060*q_);G=pl.cresce(gp,gn,c,norm(gn*.8+np.array([0,-.1,-.6])+r*.3),norm(np.array([0,-.14,-1.])+r*.5-gp*np.array([3.,0,0])),6,1.3,(.001,.006))
S=pl.enche(gp,G,9000 if novo else 12000,pb,(.3,.7),.0014 if novo else .002,.06);poe_fios(b,S,rng.uniform(.00022,.00036,len(S)),tons(len(S),base*1.2),so_perto=1);S=pl.enche(gp,G[:,[0,2,5]],900,pb,(.3,.7),.002);poe_fios(b,S,rng.uniform(.0012,.0018,len(S)),tons(len(S),base*1.2),so_longe=1)
if novo:   # aro fino, de infante: ainda não há coroa
    K=pontos(b.base.data);zc2=zo.z+.060;K=K[np.abs(K[:,2]-zc2)<.015];e1=np.abs(K[:,0]).max()+.021;c1=(K[:,1].max()+K[:,1].min())/2;e2=np.ptp(K[:,1])/2+.019;V=[]
    for q,h_ in((0,-.007),(.0022,-.005),(.0022,.005),(0,.007)):aa=np.linspace(0,2*np.pi,120,endpoint=False);V.append(np.stack([np.sin(aa)*(e1+q),c1-np.cos(aa)*(e2+q),zc2+h_+.012*np.cos(aa)*-1],1))
    ar=grelha('aro',V,True);arruma_normais(ar);tinge(ar,OURO,0,.2);uv_caixa(ar,6);b.veste_osso(ar,'head',.6,obra('0',28,94))
B,c=sobrancelhas(b,pl,'eyebrow007',base*.6,1800,(.004,.008));poe_fios(b,B,rng.uniform(.0001,.00016,len(B)),c,so_perto=1);poe_fios(b,B[::8][:,[0,2,4]],.0008,c[::8],so_longe=1);olhos(b)
# ---------------- espada direita, de pomo redondo
n=36;V=[]
for i,t in enumerate(np.linspace(0,1,n)):
    w=(.0275-.010*t)*min(1,((1-t)/.07+.02))**.8;z=.06+.80*t;g=.0042*(1-.4*t);V.append([(0,-w,z),(g*.7,-w*.55,z),(g*.35,-w*.18,z),(g*.35,w*.18,z),(g*.7,w*.55,z),(0,w,z),(-g*.7,w*.55,z),(-g*.35,w*.18,z),(-g*.35,-w*.18,z),(-g*.7,-w*.55,z)])
la=grelha('lamina',V,True);tinge(la,(.62,.64,.67));uv_caixa(la,4);na_mao(b,'r',la,obra('0',16,96,'lisa',1));pu=tubo('punho',[(0,0,-.060),(0,0,-.03),(0,0,.01),(0,0,.045)],[.0125,.0145,.0145,.0125],14);tinge(pu,(.09,.035,.018));uv_caixa(pu,10);na_mao(b,'r',pu,obra('0',60,0,'couro',2))
gq=[tubo('g',[(0,-.105,.054),(0,-.06,.053),(0,0,.052),(0,.06,.053),(0,.105,.054)],[.0075,.0085,.0095,.0085,.0075],12)];o=torno('p',[(0,.013),(.018,.012),(.027,.007),(.029,0),(.027,-.007),(.018,-.012),(0,-.013)],28);move(o,Matrix.Translation((0,0,-.086))@Matrix.Rotation(math.radians(90),4,'Y'));gq.append(o);gq=junta_pecas('guarda',gq);tinge(gq,OURO,0,.3);uv_caixa(gq,6);na_mao(b,'r',gq,obra('0',28,94))
# ---------------- escudo em amêndoa: branco com a cruz azul, que a tradição dá às armas do pai
nu,nv=56,90;V=[]
for i in range(nv+1):
    y=1-i/nv*2;yy=y*.46   # +y para cima
    meia=.240*(math.sqrt(max(0,1-((y-.45)/.55)**2)) if y>.45 else max(0,1-((.45-y)/1.45)**1.75));V.append([(u*meia,yy,-.105*(u*meia/.265)**2-.03*(y)**2) for u in np.linspace(-1,1,nu)])
es=grelha('escudo',V);P=pontos(es.data);x,y,z=P.T;yc=.12;tinge(es,(1,1,1)*(1+.12*ruido_suave(P,26,3)[:,:1])*.92);por_uv(es,P[:,:2]*[1,1]+.5);engrossa(es,.012,-1);Pb=pontos(es.data)
E=np.array(V);bo_=np.concatenate([E[:,0],E[::-1][:,-1]]);bo_=bo_[np.r_[True,np.linalg.norm(np.diff(bo_,axis=0),axis=1)>.004]];aro=tubo('aro',np.r_[bo_,bo_[:1]],.0095,10);tinge(aro,OURO,0,.2)
um=torno('umbo',[(0,.052),(.020,.049),(.040,.036),(.050,.018),(.066,.012),(.068,.0)],32);move(um,Matrix.Translation((0,yc,-.004)));tinge(um,OURO,0,.2)
h,F0,K0,N0=palma(b,'l');e=b.osso('lowerarm_l').head_local;c=e.lerp(h,.62)-N0*.085;Z_=(-N0).normalized();Y0=(e-h).normalized()
b.mov.pose(lambda n,q=0:PAR.get(n,q));Rp=(b.arm.pose.bones['lowerarm_l'].matrix@b.osso('lowerarm_l').matrix_local.inverted()).to_3x3();b.mov.limpa();Y_=Rp.inverted()@Vector((-.06,0,1))   # de pé quando o braço está dobrado
Y_=(Y_-Y_.dot(Z_)*Z_).normalized();Xe=Y_.cross(Z_).normalized();M=Matrix.Translation(c-Y_*.20)@Matrix((Xe,Y_,Z_)).transposed().to_4x4()
for o,m_,lg in((es,obra('afo_escudo',58),.5),(aro,obra('0',34,90),.4),(um,obra('0',30,92),.6)):(uv_caixa(o,2.2) if o is not es else None);move(o,M);b.veste_osso(o,'lowerarm_l',lg,m_)
acaba_pele(b,np.maximum(esc if novo else esc*.6,bb*(.55 if novo else .75)),[tu,ca,bo],[tu,ca,bo,cz])
for o,l in((so,[so,ma,cz]),(sa,[sa,ma]),(ma,[ma,so]),(cz,[cz,b.pele])):acrescenta_ao(o,b.sombra_propria(o,l,raios=8))
exporta(b,mov)
