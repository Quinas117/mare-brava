"""Sardinha: escamas de prata, dorso azul-esverdeado, barbatanas com raios e um lenço da cor da equipa. Salta de cauda."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read());exec(open(AQUI+'/coisas.py').read())
from movimentos import sen,cos_,chaves
Z=.17;O={'corpo':(None,(0,.0,Z),(0,-.06,Z)),'cabeca':('corpo',(0,-.10,Z),(0,-.30,Z)),'rabo1':('corpo',(0,.05,Z),(0,.13,Z)),'rabo2':('rabo1',(0,.13,Z),(0,.21,Z)),'rabo3':('rabo2',(0,.21,Z),(0,.36,Z)),'barb_l':('corpo',(.035,-.13,Z-.045),(.09,-.07,Z-.08)),'barb_r':('corpo',(-.035,-.13,Z-.045),(-.09,-.07,Z-.08))}
b=Coisa('sardinhas',O)
# ---------------- animações: ondas do corpo. rx levanta a cabeça quando é negativo
def onda(f,a,v=0):return {'cabeca':(v*.6,0,-a*.7*sen(f)),'rabo1':(-v*.7,0,a*sen(f-.12)),'rabo2':(-v*.9,0,a*1.3*sen(f-.24)),'rabo3':(-v,0,a*1.7*sen(f-.36))}
def barb(f,a=26):return {'barb_l':(0,-a*sen(f),0),'barb_r':(0,a*sen(f),0)}
def parado(t):s=sen(t/1.6);return onda(t/.8,9,10+2*s)|barb(t/.4)|{'corpo':(-34+3*s,4*sen(t/.8),0,0,.03,.075+.012*s)}
def correr(t):
    f=t/.5;h=abs(math.sin(math.pi*f));return onda(f*2,13,-26*math.cos(2*math.pi*f)*.8)|barb(f*2,30)|{'corpo':(-34*math.cos(math.pi*(f%1)),6*sen(f*2),0,0,0,.02+.26*h)}
AT=chaves([(0,dict(c=-34,z=.075,y=.03,v=10)),(.20,dict(c=-58,z=.10,y=.12,v=34)),(.40,dict(c=22,z=.20,y=-.26,v=-20)),(.55,dict(c=30,z=.10,y=-.20,v=-10)),(.8,dict(c=-20,z=.12,y=.0,v=10)),(1.0,dict(c=-34,z=.075,y=.03,v=10))])
def atacar(t):g=AT(t);return onda(t/.25,14,g['v'])|barb(t/.25,34)|{'corpo':(g['c'],0,0,0,g['y'],g['z'])}
CA=chaves([(0,dict(r=0,z=.075,c=-34,v=10)),(.25,dict(r=50,z=.16,c=-10,v=30)),(.5,dict(r=90,z=-.125,c=0,v=-22)),(.7,dict(r=84,z=-.06,c=0,v=26)),(.9,dict(r=90,z=-.128,c=0,v=-14)),(1.1,dict(r=90,z=-.128,c=0,v=4))])
def cair(t):g=CA(t);k=max(0,1-t);return {'corpo':(g['c'],g['r'],0,0,0,g['z']),'cabeca':(0,0,-g['v']),'rabo1':(0,0,g['v']),'rabo2':(0,0,g['v']*1.2),'rabo3':(0,0,g['v']*1.4)}|barb(t/.2,20*k)
mov=Passos(b,dict(parado=(parado,1.6),correr=(correr,.5),atacar=(atacar,1.0),cair=(cair,1.1)))
# ---------------- corpo
T_=[0,.02,.06,.13,.22,.34,.48,.62,.76,.88,.95,1.];H_=[.004,.016,.030,.045,.056,.063,.064,.056,.042,.026,.020,.021];B_=[.004,.013,.022,.031,.037,.040,.038,.032,.022,.012,.007,.004];Y0,Y1=-.30,.245
ip=lambda q,t:np.interp(t,np.linspace(0,1,400),np.convolve(np.pad(np.interp(np.linspace(0,1,400),T_,q),12,'edge'),np.ones(25)/25,'valid'))
nt,na=120,72;t=np.linspace(0,1,nt)**1.0;a=np.linspace(0,2*np.pi,na+1);h=ip(H_,t);w=ip(B_,t);V=np.zeros((nt,na+1,3));V[...,0]=w[:,None]*np.sign(np.sin(a))[None]*np.abs(np.sin(a))[None]**.92;V[...,1]=(Y0+(Y1-Y0)*t)[:,None];V[...,2]=Z-h[:,None]*np.cos(a)[None]*np.where(np.cos(a)>0,1.06,.94)[None]+.006*np.sin(t*np.pi)[:,None]
o=grelha('corpo',V);U=np.stack([np.tile(1-np.abs(a/np.pi-1),(nt,1)),np.tile(t[:,None],(1,na+1))],2).reshape(-1,2)   # u: 0 barriga, 1 dorso
P=pontos(o.data);ua,tt=U.T;op=np.exp(-((tt-.205-.05*(1-(2*ua-1)**2))/.007)**2)*sm(.06,.2,ua)*sm(.95,.8,ua)
N=normais(o.data);c0=np.array([0,0,Z]);sg=np.where(((P-c0*[1,0,1]-[0,1,0]*P)*N).sum(1)<0,-1,1)
boca=np.exp(-((ua-.60)/.05)**2)*sm(.075,.055,tt);P=P-N*sg[:,None]*(.0035*op+.004*boca)[:,None]+N*sg[:,None]*(.0022*sm(.18,.2,tt)*sm(.27,.23,tt))[:,None]
o.data.vertices.foreach_set('co',P.astype(np.float32).ravel());arruma_normais(o)
n=1024;X_,Y_=np.meshgrid(np.arange(n)/n,1-np.arange(n)/n);im=np.zeros((n,n,3));r=np.random.default_rng(3)
gy,gx=Y_*62,X_*17;ln=np.floor(gy);dx=(gx+.5*(ln%2))%1-.5;dy=gy%1;arco=np.sqrt((dx*1.05)**2+(dy*.62)**2);esc_=sm(.62,.38,arco)*(.72+.28*sm(0,.25,dy));cel=r.random((70,40))[ln.astype(int)%70,np.floor(gx+.5*(ln%2)).astype(int)%40]
prata=np.array((.80,.84,.88));dorso=np.array((.055,.17,.25));barr=np.array((.93,.92,.90));k=sm(.60,.72,X_)[...,None];c=prata*(1-k)+dorso*k;k=sm(.30,.12,X_)[...,None];c=c*(1-k)+barr*k;faixa=np.exp(-((X_-.60)/.035)**2)[...,None];c=c*(1-.6*faixa)+.6*faixa*np.array((.36,.62,.66));ros=np.exp(-((X_-.42)/.09)**2)[...,None];c=c*(1-.16*ros)+.16*ros*np.array((.95,.70,.80))
corpo_=sm(.215,.235,Y_-.05*(1-(2*X_-1)**2)*0)[...,None];c=c*(1-corpo_)+corpo_*c*(.55+.5*esc_*(.75+.35*cel))[...,None]
for q in range(9):d=np.exp(-(((X_-.565)/.018)**2+((Y_-.29-.062*q)/.0095)**2)**1.4)[...,None];c=c*(1-.8*d)+.8*d*np.array((.05,.09,.13))
cab=(1-corpo_[...,0]);man_=np.asarray(Image.fromarray((r.random((40,40))*255).astype(np.uint8)).resize((n,n),Image.BICUBIC),float)/255;c*=(1-.35*cab*sm(.45,.95,man_))[...,None];gu=np.exp(-((Y_-.205-.05*(1-(2*X_-1)**2))/.006)**2)*sm(.06,.2,X_);c*=(1-.75*gu)[...,None];bo=np.exp(-((X_-.60)/.016)**2)*sm(.078,.06,Y_);c*=(1-.85*bo)[...,None]
textura(Image.fromarray((c.clip(0,1)*255).astype(np.uint8)),'sardinhas_escamas',1024,None,.07);por_uv(o,U);tinge(o);w1=b.pesos_ossos(P,[q for q in b.nomes if not q.startswith('barb')],3.2);b.veste(o,difunde(w1,arestas(o.data),3),.42,obra('sardinhas_escamas',27,45));corpo=o
# ---------------- olhos
ol=[];bv=arvore(o)
for s in(1,-1):
    e=torno('olho',[(0,.0105)]+[(.0158*math.sin(q),.0105*math.cos(q)) for q in np.linspace(.1,math.pi/2,10)]+[(.0165,-.004)],30,'y');v=pontos(e.data);r_=np.linalg.norm(v[:,[0,2]],axis=1);tinge(e,np.where((r_<.0078)[:,None],(.004,.004,.006),np.where((r_<.0095)[:,None],(.85,.62,.20),np.where((r_<.0148)[:,None],(.78,.80,.80),(.12,.16,.18)))),0,.4);d=Vector((s,-.16,.14)).normalized();y_=-.250;h_=bv.ray_cast(Vector((s*.2,y_,Z+.012)),Vector((-s,0,0)));move(e,Matrix.Translation(h_[0]+d*.0012)@d.to_track_quat('-Y','Z').to_matrix().to_4x4());ol.append(e)
e=junta_pecas('olhos',ol);uv_caixa(e,1);b.veste_osso(e,'cabeca',.8,obra('0',14,0,'lisa',1))
# ---------------- barbatanas: leque de raios entre a base e a borda
def barbatana(nome,base,borda,osso,cor=(.36,.44,.46),m=8,nr=15,longe=.5):
    base,borda=(np.array([[np.interp(q,np.linspace(0,1,len(x)),np.array(x,float)[:,i]) for i in range(3)] for q in np.linspace(0,1,nr*4+1)]) for x in(base,borda));G=np.array([base+(borda-base)*q for q in np.linspace(0,1,m)]);lado=norm(np.cross(borda[-1]-base[0],borda[0]-base[-1])+1e-9);j=np.arange(nr*4+1);G=G+lado*(.0011*np.cos(j*np.pi/2))[None,:,None];o=grelha(nome,G);rai=np.tile(.55+.45*np.cos(j*np.pi/2),(m,1)).ravel();q=np.repeat(np.linspace(0,1,m),nr*4+1);c=np.array(cor)*(1.25-.75*rai)[:,None]*(1-.45*q)[:,None];tinge(o,c);uv_caixa(o,10);b.veste_osso(o,osso,longe,obra('0',36,20,'lisa',1)) if osso else b.veste(o,b.pesos_ossos(pontos(o.data),['corpo','rabo1','rabo2'],4),longe,obra('0',36,20,'lisa',1));return o
yb=Y1-.008
for s in(1,-1):barbatana('caudal',[(0,yb-.012,Z+s*.004),(0,yb-.004,Z+s*.018)],[(0,yb+.040,Z+s*.006),(0,yb+.070,Z+s*.045),(0,yb+.118,Z+s*.094)],'rabo3',(.20,.30,.36))
barbatana('dorsal',[(0,-.045,Z+.062),(0,.045,Z+.060)],[(0,-.020,Z+.108),(0,.030,Z+.090),(0,.068,Z+.068)],None);barbatana('anal',[(0,.13,Z-.043),(0,.215,Z-.022)],[(0,.145,Z-.064),(0,.225,Z-.036)],None);barbatana('pelvica',[(0,.0,Z-.062),(0,.022,Z-.062)],[(0,.028,Z-.092),(0,.050,Z-.078)],None)
for s,l in((1,'l'),(-1,'r')):barbatana('peitoral',[(s*.030,-.142,Z-.036),(s*.030,-.128,Z-.046)],[(s*.082,-.085,Z-.050),(s*.062,-.060,Z-.078)],'barb_'+l,(.44,.50,.50))
# ---------------- lenço da equipa, atado por baixo
y0=-.115;t0=(y0-Y0)/(Y1-Y0);hw,hh=float(ip(B_,t0)),float(ip(H_,t0));Q=[]
for i in range(9):
    s=i/8*2-1;q=np.linspace(0,2*np.pi,61);e_=.0045+.0055*(1-s*s)+.0016*np.sin(q*9+s*5);Q.append(np.stack([np.sin(q)*(hw+e_),y0+s*.021+.006*np.cos(q)*0+.004*np.sin(q*3+s*2),Z+.004-np.cos(q)*(hh+e_)*1.02],1))
le=[grelha('lenco',Q)];no=massa('no',[((0,y0-.002,Z-hh-.010),(.012,.013,.010))],.004,3);le.append(no)
for s in(1,-1):
    G=[]
    for i in range(9):
        q=i/8;L=.012+.030*q;c=np.array([s*(.004+.034*q),y0+.012+.055*q,Z-hh-.012-.018*q+.004*math.sin(q*6)]);G.append([c+np.array([s*.25,-.1,1.])*0+np.array([.5*s,.1,-.85])*L*k+np.array([0,0,.003*math.sin(k*5+q*4)]) for k in np.linspace(-.5,.5,9)])
    le.append(grelha('ponta',G))
le=junta_pecas('lenco',le);v=pontos(le.data);bola_=((np.sin(v[:,1]*260)*np.sin((v[:,0]+v[:,2])*200))>.72);tinge(le,np.where(bola_[:,None],.92,.86)*np.ones(3),np.where(bola_,0.,1.));uv_caixa(le,16);b.veste_osso(le,'corpo',.45,obra('0',80,0,'linho',1));engrossa(le,.0016)
LEVE=6000   # entram seis de cada vez
acrescenta_ao(corpo,b.sombra_propria(corpo,[corpo,le],.05,10));exporta(b,mov)
