"""Caravela: casco de tábuas, castelo à popa, três velas latinas com a cruz da cor da equipa, cordame e canhões, num berço de estaleiro."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read());exec(open(AQUI+'/coisas.py').read())
from movimentos import sen,chaves
MA=[(-.27,1.42,.030),(.20,1.74,.034),(.60,1.30,.024)]   # mastros: y, altura, raio
b=Coisa('caravela',{'base':(None,(0,0,0),(0,0,.1)),'casco':('base',(0,0,.22),(0,-.3,.22)),**{f'vela{i}':('casco',(0,y,h),(0,y,h-.5)) for i,(y,h,_) in enumerate(MA)},**{f'flam{i}':('casco',(0,y,h+.05),(0,y+.2,h+.05)) for i,(y,h,_) in enumerate(MA)},'canhoes_l':('casco',(.2,0,.5),(.3,0,.5)),'canhoes_r':('casco',(-.2,0,.5),(-.3,0,.5))})
def vela(t,f=1):return {f'vela{i}':(1.5*sen(t/3+.2*i),0,f*(5+3*sen(t/3+.15*i))) for i in range(3)}|{f'flam{i}':(0,6*sen(t+.2*i),14*sen(t/1.5+.3*i)) for i in range(3)}
def parado(t):return vela(t)|{'casco':(1.0*sen(t/3),1.6*sen(t/3+.25),0)}
AT=chaves([(0,dict(r=0,c=0)),(.34,dict(r=0,c=0)),(.40,dict(r=2,c=.02)),(.48,dict(r=7,c=.055)),(.72,dict(r=-3,c=.01)),(1.0,dict(r=0,c=0))])
def atacar(t):g=AT(t);return vela(t*3)|{'casco':(0,g['r'],0),'canhoes_l':(0,0,0,-g['c'],0,0),'canhoes_r':(0,0,0,g['c'],0,0)}
CA=chaves([(0,dict(r=0,x=0,z=0)),(.5,dict(r=18,x=-6,z=-.05)),(1.1,dict(r=64,x=-10,z=-.10))])
def cair(t):g=CA(t);return vela(t,3)|{'casco':(g['x'],g['r'],0,0,0,g['z'])}
mov=Passos(b,dict(parado=(parado,3.0),correr=(parado,3.0),atacar=(atacar,1.0),cair=(cair,1.1)))
G={};CAR=(.36,.165,.060);ESC=(.10,.045,.018);MADE='caravela_tabuas'
def por(o,osso,mat_,cor,eq=0.,k=2.2,longe=.5,sujo=.25,perto=0,uv=True):
    v=pontos(o.data)
    if uv:pinta(o,cor,k,eq,sujo)
    else:tinge(o,np.broadcast_to(np.array(cor,float),(len(v),3))*(1+sujo*ruido_suave(v,14,3)[:,:1]),eq)
    G.setdefault((osso,mat_,perto),[]).append((o,longe));return o
textura(Image.open(AQUI+'/../../realista/tex/madeira_diff.jpg').convert('RGB'),MADE,1024,lambda x:.80+(np.repeat(x.mean(2,keepdims=True),3,2)-x.mean())*1.9,.05)
M1=obra(MADE,68);M2=obra('0',62,0,'madeira',1);FER=obra('0',46,65,'lisa',1);COR=obra('0',92,0,'linho',2);PAN=obra('0',90,0,'linho',5);LAT=obra('0',28,90)
# ---------------- casco: secções da proa (y negativo) à popa
Y0,Y1=-.80,.74;ns,nh=90,34;t=np.linspace(0,1,ns);ip=lambda x,y:np.interp(t,x,y)
sua=lambda q:np.convolve(np.pad(q,6,'edge'),np.ones(13)/13,'valid')
larg=sua(ip([0,.05,.15,.32,.55,.80,1],[.006,.075,.17,.245,.262,.225,.165]));qui=sua(ip([0,.08,.2,.5,.85,1],[.46,.31,.235,.20,.215,.27]));bor=sua(ip([0,.15,.35,.55,.62,.64,.82,1],[.80,.715,.625,.60,.615,.66,.73,.80]))
y_=Y0+(Y1-Y0)*t
def ponto(i,q,e=0.):   # q: 0 quilha, 1 borda
    s_=math.sin(min(1,q*1.12)*math.pi/2)**(.62+.9*(1-math.sin(math.pi*min(1,.12+t[i]*.95)))) if q>0 else 0;x=larg[i]*s_*(1-.10*max(0,q-.7)/.3)+e;return np.array([x,y_[i]-.05*(q**2)*(1-t[i])**6*0,qui[i]+(bor[i]-qui[i])*q**1.15])
qs=np.linspace(0,1,nh);fi=11
for s in(1,-1):
    V=np.zeros((ns,nh,3));C=np.zeros((ns,nh,3));U=np.zeros((ns,nh,2))
    for j,q in enumerate(qs):
        f=(q*fi)%1;sob=.0055*(1-f)   # tábuas em escama
        for i in range(ns):
            p=ponto(i,q,sob);V[i,j]=(p[0]*s,p[1],p[2]);tab=int(min(fi-1,q*fi));junta_=(y_[i]*2.1+tab*.37)%1<.02;C[i,j]=np.array(CAR)*(.75+.5*((tab*7919%13)/13))*(.40 if f<.09 or junta_ else 1)*(.55+.45*min(1,q*2.2));U[i,j]=(y_[i]*1.6+tab*.31,q*1.3)
    o=grelha('casco',V);por_uv(o,U.reshape(-1,2));arruma_normais(o);c=C.reshape(-1,3);v=pontos(o.data);eq=((v[:,2]-np.repeat(bor,nh)>-.115)&(v[:,2]-np.repeat(bor,nh)<-.045))*1.;c=np.where(eq[:,None]>0,.85,c);tinge(o,c*(1+.3*ruido_suave(v,12,3)[:,:1]),eq);G.setdefault(('casco',M1,0),[]).append((o,1))
    V=V.copy();V[:,:,0]-=s*.016;V=V[:,int(nh*.55):];V[...,0]=np.where(V[...,0]*s<0,0,V[...,0]);por(grelha('dentro',V),'casco',M2,CAR,longe=.4)
    for q,rr,cc in((1.0,.0135,ESC),(.80,.0105,ESC),(.62,.0095,ESC)):por(tubo('cinta',[ponto(i,q,.010)*[s,1,1] for i in range(1,ns,2)],rr,8),'casco',M2,cc,longe=.35)
    for i in range(6,ns-3,7):por(tubo('cost',[ponto(i,q,.012)*[s,1,1] for q in np.linspace(.60,1.0,6)],.0075,6),'casco',M2,ESC,longe=.3,perto=1)
# popa direita, quilha, roda de proa e leme
q_=[ponto(ns-1,q) for q in np.linspace(0,1,16)];por(objeto('popa',[tuple(p) for p in q_]+[(-p[0],p[1],p[2]) for p in q_[::-1]],[tuple(range(32))]),'casco',M2,CAR,longe=1)
kq=[(0,Y0-.012,.62)]+[(0,y_[i]-(.016 if i<12 else 0),qui[i]-.012) for i in range(2,ns,3)];por(tubo('quilha',[(0,Y0-.045,.86),(0,Y0-.028,.74)]+kq,.022,8),'casco',M2,ESC,longe=.4);por(cx:=caixa('leme',(.022,.10,.42),(0,Y1+.055,.47),.006),'casco',M2,ESC,longe=.5)
for z in(.36,.58):por(caixa('fer',(.034,.09,.018),(0,Y1+.045,z),.003),'casco',FER,(.10,.09,.085),longe=.3)
# conveses
def conves(i0,i1,dz,off=.018):
    V=[];
    for i in range(i0,i1):w=larg[i]*.93-off*.4;V.append([(x*w,y_[i],bor[i]*0+dz(i)+.012*(1-x*x)) for x in np.linspace(-1,1,15)])
    o=grelha('conves',V);v=pontos(o.data);por_uv(o,np.stack([v[:,1]*1.8,v[:,0]*1.8],1));k=np.floor(v[:,0]/.036);por(o,'casco',M1,np.array((.50,.29,.13))[None]*(.85+.3*((k*37)%7/7))[:,None],longe=.8,uv=False);return o
conves(4,60,lambda i:.535+.10*max(0,(16-i)/16));conves(57,ns,lambda i:.70)
por(caixa('ante',(.44,.02,.18),(0,y_[57],.62),.004),'casco',M2,CAR,longe=.5);por(caixa('porta',(.10,.012,.13),(.0,y_[57]-.012,.605),.003),'casco',M2,ESC,longe=.4)
for x in(-.13,.13):por(caixa('jan',(.06,.012,.06),(x,y_[57]-.012,.635),.003),'casco',obra('0',20,0,'brasa',1),(.70,.36,.08),longe=.4)
# amurada do castelo, com balaústres
for s in(1,-1):
    cr=[np.array([s*(larg[i]*.90),y_[i],bor[i]+.075]) for i in range(58,ns,3)]+[np.array([s*larg[-1]*.90,Y1,bor[-1]+.075])];por(tubo('corr',cr,.010,8),'casco',M2,ESC,longe=.4)
    for i in range(58,ns,4):por(torno('bal',[(0,.075),(.006,.075),(.004,.055),(.009,.035),(.004,.012),(.007,0),(0,0)],8),'casco',M2,CAR,longe=.3);G[('casco',M2,0)][-1][0].data.transform(Matrix.Translation((s*larg[i]*.90,y_[i],bor[i])))
por(tubo('corrp',[(-larg[-1]*.9,Y1,bor[-1]+.075),(larg[-1]*.9,Y1,bor[-1]+.075)],.010,8),'casco',M2,ESC,longe=.4)
# lanterna de popa, barris, escotilha, cabos enrolados
la=torno('lanterna',[(0,.115),(.010,.105),(.034,.085),(.030,.080),(.026,.030),(.032,.026),(.012,.0),(0,0)],8);move(la,Matrix.Translation((0,Y1+.03,bor[-1]+.10)));v=pontos(la.data);por(la,'casco',LAT,(.72,.46,.14),longe=.5);lz=torno('luz',[(0,.075),(.0295,.075),(.0275,.034),(0,.034)],8);move(lz,Matrix.Translation((0,Y1+.03,bor[-1]+.10))@Matrix.Diagonal((1.05,1.05,1,1)));por(lz,'casco',obra('0',20,0,'brasa',2),(1.,.62,.20),longe=.6,sujo=0);por(tubo('hl',[(0,Y1,bor[-1]),(0,Y1+.03,bor[-1]+.10)],.008,6),'casco',FER,ESC,longe=.4)
for x,y in((.12,-.42),(.06,-.47),(-.14,.02)):
    o=torno('barril',[(0,.10),(.032,.10),(.036,.096),(.043,.05),(.036,.004),(.032,0),(0,0)],18);v=pontos(o.data);o2=[torno('aro',[(.0385,.004),(.0405,.0),(.0385,-.004)],18) for _ in(0,1)];[move(q,Matrix.Translation((x,y,.553+z))) for q,z in zip(o2,(.022,.078))];move(o,Matrix.Translation((x,y,.553)));por(o,'casco',M2,(.30,.15,.06),longe=.4);[por(q,'casco',FER,(.12,.11,.10),longe=.3,perto=1) for q in o2]
por(caixa('escot',(.17,.16,.025),(0,-.06,.560),.004),'casco',M2,ESC,longe=.4)
for x,y in((-.13,-.40),(.15,.10)):por(tubo('rolo',[(x+.030*math.cos(q)*(1+.0*q),y+.030*math.sin(q),.560+.0014*q) for q in np.linspace(0,26,150)],.0055,6),'casco',COR,(.42,.29,.14),perto=1)
# canhões, três por lado, com portinholas
for s,l in((1,'l'),(-1,'r')):
    for i in(32,42,52):
        p=ponto(i,.72);o=torno('canhao',[(0,-.10),(.020,-.10),(.026,-.09),(.024,-.02),(.028,-.018),(.022,.0),(.019,.10),(.026,.108),(.026,.120),(.015,.122),(.013,.06),(0,.06)],20);move(o,Matrix.Translation((s*(p[0]+.0),p[1],p[2]))@Matrix.Rotation(s*math.pi/2,4,'Y'));por(o,'canhoes_'+l,LAT,(.42,.26,.10),longe=.6);q=caixa('port',(.008,.075,.070),(s*(p[0]+.020),p[1],p[2]+.058),.003);por(q,'casco',M2,(.9,.9,.9),1.,longe=.4);por(caixa('vao',(.012,.070,.064),(s*(p[0]+.006),p[1],p[2]),.001),'casco',obra('0',90),(.01,.008,.006),longe=.4)
# ---------------- mastros, vergas e velas latinas
n=1024;X_,Y_=np.meshgrid(np.arange(n)/n,1-np.arange(n)/n);im=np.full((n,n,3),(.90,.86,.74));rg=np.random.default_rng(3);suj=np.asarray(Image.fromarray((rg.random((14,14))*255).astype(np.uint8)).resize((n,n),Image.BICUBIC),float)/255;im*=(.86+.18*suj)[...,None];im[(X_*7%1)<.012]*=.80;cz=cruz_cristo(X_,Y_,.60,.40,.235);im[cz]=(.10,.20,.86);dx,dy=np.abs(X_-.60)/.235,np.abs(Y_-.40)/.235;im[((dx<.055)&(dy<.80))|((dy<.055)&(dx<.80))]=(.93,.90,.82)
textura(Image.fromarray((im*255).clip(0,255).astype(np.uint8)),'caravela_vela_eq',1024,None,.03)
for i,(y,h,r) in enumerate(MA):
    zb=.54 if i<2 else .70;por(tubo('mastro',[(0,y,zb-.03),(0,y,h),(0,y,h+.10)],[r,r*.72,r*.35],14),'casco',M2,(.42,.22,.09),longe=.6)
    por(tubo('anel',[(math.cos(q)*r*.98,y+math.sin(q)*r*.98,zb+.02) for q in np.linspace(0,2*np.pi,19)],.007,6),'casco',FER,(.10,.09,.08),perto=1)
    if i==1:por(torno('cesto',[(0,0),(.055,.0),(.075,.055),(.080,.060),(.074,.062),(.052,.008),(0,.008)],20),'casco',M2,CAR,longe=.5);G[('casco',M2,0)][-1][0].data.transform(Matrix.Translation((0,y,h-.02)))
    C=h-.62*0;Lv=(h-zb)*1.12;d=norm(np.array([0,.50,.86]));cen=np.array([.045,y,h-.10-.16*Lv]);A=cen-d*Lv*.60;B_=cen+d*Lv*.50;por(tubo('verga',[A,cen,B_],[.010,.017,.008],10),f'vela{i}',M2,(.40,.21,.085),longe=.5)
    E_=np.array([.16,y+.50*Lv*.98,zb+.13]);A2,B2=A+d*.02,B_-d*.02;V=[];U=[];m=34
    for a in np.linspace(0,1,m):
        topo=A2+(B2-A2)*a
        for c in np.linspace(0,1,m):
            baixo=A2+(E_-A2)*a;p=topo*(1-c)+baixo*c;bo_=math.sin(math.pi*min(1,a*1.0))**.8*math.sin(math.pi*c*.93)**.9;p=p+np.array([1,-.06,0])*(.17*Lv*bo_*a**.4)+np.array([1,0,0])*.004*math.sin(c*26+a*5);V.append(p)
    V=np.array(V);v=grelha('vela',V.reshape(m,m,3));yy=(V[:,1]-A2[1])/(max(E_[1],B2[1])-A2[1]);zz=(V[:,2]-V[:,2].min())/(V[:,2].max()-V[:,2].min());por_uv(v,np.stack([yy*.98+.01,zz*.98+.01],1));tinge(v,(1,1,1));G.setdefault((f'vela{i}',obra('caravela_vela_eq',88,0,'linho',6),0),[]).append((v,.8))
    por(tubo('bainha',V.reshape(m,m,3)[:,-1],.0045,6),f'vela{i}',COR,(.45,.33,.18),longe=.3);por(tubo('escota',[E_,(.10,min(Y1-.02,E_[1]+.06),zb+.02)],.0035,5),f'vela{i}',COR,(.35,.24,.12),longe=.3)
    for q in np.linspace(.04,.96,15):p=A2+(B2-A2)*q;por(tubo('ata',[p+.013*np.array([math.cos(w),0,math.sin(w)]) for w in np.linspace(0,6.28,10)],.003,5),f'vela{i}',COR,(.40,.28,.14),perto=1)
    # flâmula da equipa
    F=[[(0,y+.02+.30*q+.0,h+.085+(.030*(1-q*.85))*w+.010*math.sin(q*8)) for w in np.linspace(-1,1,5)] for q in np.linspace(0,1,24)];F=np.array(F);F[...,0]=.018*np.sin(np.linspace(0,1,24)*9)[:,None]*np.linspace(0,1,24)[:,None];por(grelha('flam',F),f'flam{i}',PAN,(.95,.95,.95),1.,longe=.7,sujo=0)
    # enxárcias com enfrechates
    if i<2:
        for s in(1,-1):
            k0=int(np.argmin(abs(y_-y)));pe=[ponto(k0+k,1.0,.012)*[s,1,1]+[0,0,.0] for k in(-1,3,7,11)];cim=np.array([s*r*.8,y,h-.05]);[por(tubo('enx',[p,cim],.0042,5),'casco',COR,(.10,.07,.045),longe=.3) for p in pe]
            for q in np.linspace(.06,.86,15):por(tubo('enf',[p+(cim-p)*q for p in pe],.0024,4),'casco',COR,(.12,.085,.05),perto=1)
            for p in pe:o=torno('bigota',[(0,.007),(.013,.006),(.013,-.006),(0,-.007)],12);move(o,Matrix.Translation(p+[0,0,.03])@Matrix.Rotation(math.pi/2,4,'Y'));por(o,'casco',M2,ESC,perto=1)
por(tubo('estai',[(0,Y0-.04,.87),(0,MA[0][0],MA[0][1])],.0042,5),'casco',COR,(.10,.07,.045),longe=.3);por(tubo('estai2',[(0,MA[0][0],MA[0][1]-.02),(0,MA[1][0],MA[1][1]-.05)],.0042,5),'casco',COR,(.10,.07,.045),longe=.3);por(tubo('estai3',[(0,MA[2][0],MA[2][1]),(0,Y1+.02,bor[-1]+.02)],.0042,5),'casco',COR,(.10,.07,.045),longe=.3)
# âncora à proa
an=[tubo('a',[(0,0,.09),(0,0,-.09)],.008,8,cima=(0,1,0)),tubo('t',[(-.05,0,.07),(.05,0,.07)],.007,8),tubo('b',[(math.sin(q)*.075,0,-.02-math.cos(q)*.07) for q in np.linspace(-1.2,1.2,15)],.008,8,cima=(0,1,0))];an=junta_pecas('ancora',an);p=ponto(12,.80);move(an,Matrix.Translation((p[0]+.03,p[1],p[2]-.03))@Matrix.Rotation(math.radians(70),4,'Z'));por(an,'casco',FER,(.12,.10,.09),longe=.5)
# ---------------- berço: lajes de pedra, vigas e escoras
textura(Image.open(AQUI+'/../../realista/tex/lisa_diff.jpg').convert('RGB'),'caravela_pedra',1024,lambda x:.80+(np.repeat(x.mean(2,keepdims=True),3,2)-x.mean())*1.6,.08);PE=obra('caravela_pedra',85);rg=np.random.default_rng(8)
for ix in range(3):
    for iy in range(5):dx,dy=.25,.31;o=caixa('laje',(dx-.008,dy-.008,.10+.012*rg.random()),((ix-1)*dx,(iy-2)*dy,.045),.012);por(o,'base',PE,np.array((.50,.46,.39))*(.8+.35*rg.random()),k=1.6,longe=.5)
for y in(-.42,0.,.42):
    i=int(np.argmin(abs(y_-y)));por(caixa('viga',(.60,.075,.075),(0,y,.135),.008),'base',M2,(.24,.13,.06),longe=.5)
    for s in(1,-1):p=ponto(i,.42)*[s,1,1];por(tubo('escora',[(s*.29,y,.16),(p[0]+s*.012,y,p[2]-.02)],.024,8),'base',M2,(.28,.15,.07),longe=.5);por(caixa('cunha',(.05,.09,.05),(s*.055,y,.190),.006),'base',M2,(.30,.17,.08),longe=.4)
todos=[]
for (osso,m,pt),l in G.items():
    o=junta_pecas('p_'+osso,[q for q,_ in l]);b.veste_osso(o,osso,max(q for _,q in l),m)
    if pt:o['so_perto']=1
    todos.append(o)
cs=[o for o in todos if o.name.startswith(('p_casco','p_base')) and not o.get('so_perto')]
for o in cs:acrescenta_ao(o,b.sombra_propria(o,[o]+[q for q in cs if q is not o][:2],.12,6))
exporta(b,mov)
