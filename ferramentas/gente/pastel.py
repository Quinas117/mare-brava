"""Pastel de nata: massa folhada em espiral, creme queimado e canela, num prato de faiança com a cor da equipa."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read());exec(open(AQUI+'/coisas.py').read())
from movimentos import sen,chaves
b=Coisa('pastel',{'prato':(None,(0,0,0),(0,0,.1)),'pastel':('prato',(0,0,.06),(0,0,.4))})
par=lambda t:{'pastel':(0,0,0,0,0,.012*abs(sen(t/2)))}
mov=Passos(b,dict(parado=(par,1.0),correr=(par,1.0),atacar=(lambda t:{'pastel':(0,0,360*t)},1.0),cair=(lambda t:{'prato':(0,0,0,0,0,0,max(.01,1-t))},1.1)))
rn=lambda P,k,s:ruido_suave(P,k,s)[:,0]
# ---------------- massa folhada: camadas finas e irregulares, tostadas nas pontas
R0,R1,H,Z0=.235,.345,.170,.062;na=560;nz=90;a=np.linspace(0,2*np.pi,na,endpoint=False);z=np.linspace(0,1,nz);A_,Q=np.meshgrid(a,z);cp=np.stack([np.cos(A_),np.sin(A_),Q*1.3],2).reshape(-1,3);r1=rn(cp,2.2,1).reshape(nz,na);r2=rn(cp,7,2).reshape(nz,na);r3=rn(cp,22,3).reshape(nz,na)
cam=Q*15+A_/(2*np.pi)*3+1.5*r1+.8*r2+.30*r3;fo=cam%1;deg=(1-fo)**.55;R=R0+(R1-R0)*Q**.85+.0055*deg*(.4+1.6*np.abs(r2))+.014*r1+.006*r2+.0035*r3;topo=.028*r1+.016*r2;zz=Z0+Q*H+topo*Q+.007*r2
ext=np.stack([np.cos(A_)*R,np.sin(A_)*R,zz],2);cor=np.array((.80,.45,.13))[None,None]*(.66+.42*fo)[...,None];tost=np.clip(sm(.55,1,Q)*.75+.75*sm(.05,.65,r1+r2)+.35*(1-sm(0,.12,fo)),0,1)[...,None];cor=cor*(1-tost)+tost*np.array((.30,.105,.022));cor*=(.9+.35*r3)[...,None]
# beira: folhas soltas viradas para dentro
nb=26;q=np.linspace(0,1,nb)[:,None];Rt=R[-1][None];zt=zz[-1][None];cb=np.stack([np.cos(np.tile(a,(nb,1))),np.sin(np.tile(a,(nb,1))),q*.8+0*np.tile(a,(nb,1))],2).reshape(-1,3);rb=rn(cb,14,5).reshape(nb,na);lam=(q*6+rb*.6)%1;Rb=Rt-.052*q-.004*rb;zb=zt+.012*np.sin(q*np.pi)+.010*(1-lam)*np.sin(np.pi*q)-.034*q**2+.005*rb
bei=np.stack([np.cos(a)[None]*Rb,np.sin(a)[None]*Rb,zb],2);cb_=np.array((.50,.21,.040))[None,None]*(.45+.75*lam)[...,None]*(1+.5*rb)[...,None];ma=grelha('massa',np.concatenate([ext,bei[1:]]),True);tinge(ma,np.concatenate([cor,cb_[1:]]).reshape(-1,3).clip(0,1),0,.0);uv_caixa(ma,5);arruma_normais(ma);b.veste_osso(ma,'pastel',.5,obra('0',62,0,'couro',1))
# ---------------- creme: abaulado, com pele, bolhas e manchas queimadas
nr=130;q=np.linspace(0,1,nr);X=[];
for i in range(nr):
    rr=(R[-1]-.046)*q[i]**.8;X.append(np.stack([np.cos(a)*rr,np.sin(a)*rr,0*a],1))
X=np.array(X);P=X.reshape(-1,3);f=np.repeat(q,na);g1,g2,g3=rn(P,11,7),rn(P,30,8),rn(P,90,9);man=sm(-.02,.26,g1+.55*g2-.06*(1-f))*sm(1.05,.90,f)+.45*sm(.88,1,f);h=Z0+H-.016+.040*(1-f**2.2)+.007*g1+.0035*g2+.005*man*(1+g3)-.004*sm(.4,.6,g2)
P[:,2]=h;cr=grelha('creme',P.reshape(nr,na,3),True);am=np.array((.80,.37,.025))*(1+.22*g2+.12*g3)[:,None];am=np.where((g1<-.15)[:,None],am*np.array((1.03,1.08,1.35)),am);k=man[:,None].clip(0,1);meio=np.array((.42,.13,.018));qm=np.array((.045,.014,.006));c=am*(1-sm(.0,.5,k))+sm(.0,.5,k)*meio;c=c*(1-sm(.55,1,k))+sm(.55,1,k)*qm;tinge(cr,c.clip(0,1),0,.35);uv_caixa(cr,4);arruma_normais(cr);b.veste_osso(cr,'pastel',.5,obra('0',36,0,'couro',1))
# canela e açúcar em pó: grãos
def graos(nome,n,cor,t,sem):
    r=np.random.default_rng(sem);g=[];V=[];F=[]
    for i in range(n):
        an=r.random()*6.28;d=np.clip(abs(r.normal(0,.085)),0,.24);p=np.array([math.cos(an)*d+.03,math.sin(an)*d-.02,0]);j=np.argmin((P[:,0]-p[0])**2+(P[:,1]-p[1])**2);s=t*r.uniform(.5,1.4);k=len(V);V+=[P[j]+s*np.array(q_) for q_ in((1,0,.2),(-.5,.8,.2),(-.5,-.8,.2),(0,0,1.3))];F+=[(k,k+1,k+3),(k+1,k+2,k+3),(k+2,k,k+3)]
    o=objeto(nome,V,F);arruma_normais(o);tinge(o,cor);uv_caixa(o,3);b.veste_osso(o,'pastel',1,obra('0',95));o['so_perto']=1
graos('canela',2600,(.27,.085,.022),.0019,1);graos('acucar',900,(.92,.90,.86),.0016,2)
# ---------------- prato de faiança com a beira pintada
pf=[(0,.030),(.20,.030),(.26,.032),(.30,.040),(.335,.056),(.36,.064),(.47,.078),(.505,.086),(.514,.082),(.508,.074),(.46,.062),(.35,.044),(.30,.018),(.22,.010),(.215,.0),(.200,.0),(.195,.012),(0,.012)]
t=np.linspace(0,1,len(pf));tt=np.linspace(0,1,120);pf=np.stack([np.interp(tt,t,[x[i] for x in pf]) for i in(0,1)],1);pr=torno('prato',pf.tolist(),180);v=pontos(pr.data);r_=np.linalg.norm(v[:,:2],axis=1);an=np.arctan2(v[:,1],v[:,0]);cima=v[:,2]>.03+.085*np.clip(r_-.30,0,1)
n=1024;Y_,X_=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1,1,n),indexing='ij');rr=np.hypot(X_,Y_);aa=np.arctan2(Y_,X_);im=np.full((n,n,3),(.93,.92,.88));az=(.10,.20,.86);ma_=lambda q,c:im.__setitem__(q,c)
ma_((rr>.955)&(rr<.985),az);ma_((rr>.705)&(rr<.715),az);ma_((rr>.925)&(rr<.933),az)
u=(aa/(2*np.pi)*20)%1-.5;vv=(rr-.82)/.075;fl=np.hypot(u*2.6,vv);pt=np.arctan2(vv,u*2.6);ma_(fl<.95*(.55+.45*np.abs(np.cos(pt*2))),az);ma_(fl<.26,(.90,.62,.12));ma_(np.hypot((np.abs(u)-.5)*2.6,vv*1.2)<.30,az);ma_(np.abs(vv-.55*np.sin(u*2*np.pi))*.9<.075+0*u,az)
im*=(1-.05*np.random.default_rng(3).random((n//8,n//8)).repeat(8,0).repeat(8,1))[...,None];textura(Image.fromarray((im*255).clip(0,255).astype(np.uint8)),'pastel_prato_eq',1024,None,.012);por_uv(pr,np.stack([.5+v[:,0]/1.03,.5+v[:,1]/1.03],1));tinge(pr);b.veste_osso(pr,'prato',.4,obra('pastel_prato_eq',14))
# pau de canela encostado e migalhas
pc=[]
for s in(1,-1):
    G=[]
    for x in np.linspace(-.17,.17,40):
        q=np.linspace(0,4.6,30);rq=.021-.0036*q;G.append(np.stack([0*q+x,s*(.020+0*q)-s*np.cos(q)*rq*1.0,np.sin(q)*rq+.02+.0012*np.sin(x*60+q)],1))
    pc.append(grelha('c',G))
pa=junta_pecas('pau',pc);engrossa(pa,.0022);move(pa,Matrix.Translation((.10,-.395,.072))@Matrix.Rotation(math.radians(14),4,'Z')@Matrix.Rotation(math.radians(-3),4,'X'));v=pontos(pa.data);tinge(pa,np.array((.36,.13,.045))*(1+.6*ruido_suave(v*[.4,1,1],90,2)[:,:1]));uv_caixa(pa,9);b.veste_osso(pa,'prato',.35,obra('0',78,0,'madeira',1))
mg=[];r=np.random.default_rng(5)
for i in range(46):
    an=r.random()*6.28;d=r.uniform(.35,.47);s=r.uniform(.004,.013);o=torno('m',[(0,s*.5),(s,s*.25),(s*.8,0),(0,0)],6);move(o,Matrix.Translation((math.cos(an)*d,math.sin(an)*d,.064+.10*(d-.36)))@Matrix.Rotation(r.random()*3,4,'Z')@Matrix.Rotation(r.normal()*.3,4,'X')@Matrix.Diagonal((1.6,1,1,1)));mg.append(o)
mg=junta_pecas('migalhas',mg);tinge(mg,np.array((.70,.38,.11))*(1+.7*ruido_suave(pontos(mg.data),40,2)[:,:1]));uv_caixa(mg,6);b.veste_osso(mg,'prato',.3,obra('0',80))
for o,l in((ma,[ma,pr]),(cr,[ma]),(pr,[ma,pr])):acrescenta_ao(o,b.sombra_propria(o,l,.10,10))
exporta(b,mov)
