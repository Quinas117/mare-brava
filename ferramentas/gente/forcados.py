"""Forcados: o da cara, de barrete verde e jaqueta de ramagens da cor da equipa, que se atira ao inimigo e o agarra."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read());exec(open(AQUI+'/coisas.py').read());exec(open(AQUI+'/povo.py').read())
from movimentos import *
from PIL import ImageDraw
NOME='forcados'
molda(0,.5)
b=Boneco(NOME,dict(gender=1,age=.52,muscle=.85,weight=.58,race=dict(african=.05,asian=0,caucasian=.95)),dict(noseWidth=.1,chinWidth=.4,headWidth=.05,cheekbones=.3,noseHump=.2),['eyebrow007','short02','male_elegantsuit01','shoes04','rehmanpolanski_beard_viking'],.10)
pele_tex(NOME,.08,'young',cor=1.08,tinta=(1.03,.945,.90))
zc=b.osso('head').head_local.z;zo,cyh,rxh,ryh,zth=medidas();zcin=b.osso('spine_01').head_local.z;zcal=b.osso('calf_l').head_local.z
# ---------------- animações
PAR=dict(tl=-6,cl=8,tr=4,cr=8,tyl=6,tyr=6,s1=-5,s2=-3,pz=6,hz=-6,hx=2,al=22,ar=30,bl=-8,br=-6,el=-30,er=-24,ml=.6,mr=.6,ancas=1)
def nas_ancas(P,V):
    for l,s in(('r',-1),('l',1)):pose_mao(l,P((s*(float(R[:,45].max())+.045),cy-.015,zcin-.035)),V((-s*.2,-1,.35)),P((s*.95,.30,1.2)),(64,72,40))
maos=Maos(ancas=('pelvis',PAR,'lr',nas_ancas))
def parado(t):   # mãos nas ancas, peito para fora, a citar
    a,s=sen(t/4),sen(t/2);return dict(PAR,s1=-5-2*s,s2=-3-1.2*sen(t/2,-.08),pz=6+5*a,py=2*a,sz=-3*a,hz=-4+12*sen(t/4,-.12),hx=1+3*sen(t/2,.15),cl=8-6*a,tl=-6+4*a,cr=8+6*a,tr=4-4*a)
def correr(t):
    f=t/.62;C=lambda d:cos_(f+d)
    return dict(PAR,ancas=0,px=9,s1=3+2*cos_(2*f+.1),s2=0,pz=9*C(0),py=2.5*sen(f),sz=-9*C(.03),hz=7*C(.05),hx=-10+2*cos_(2*f+.2),tl=-16-33*C(0),tr=-16-33*C(.5),cl=22+62*max(0,C(.31))**1.2,cr=22+62*max(0,C(.81))**1.2,fl=11*C(.4),fr=11*C(.9),al=22,ar=22,bl=-6+38*C(.02),br=-6+38*C(.52),el=-76+18*C(.08),er=-76+18*C(.58),ml=1.2,mr=1.2,salto=5*abs(sen(f,.05)),tyl=3,tyr=3)
Z0=dict(PAR,px=0,py=0,sz=0,salto=0,dl=0,dr=0)
atacar=chaves([(0,Z0),(.20,dict(ancas=0,px=-8,s1=-10,s2=-4,hx=4,pz=-6,al=52,ar=52,bl=34,br=34,el=-52,er=-52,ml=.2,mr=.2,tl=-30,cl=46,tr=10,cr=30,salto=0)),(.40,dict(px=20,s1=14,s2=6,hx=-24,pz=4,al=22,ar=22,bl=-84,br=-84,el=-14,er=-14,dl=8,dr=8,tl=-60,cl=46,tr=8,cr=12,salto=2)),(.54,dict(px=24,s1=16,s2=6,hx=-26,al=20,ar=20,bl=-70,br=-70,el=-52,er=-52,dl=-32,dr=-32,tl=-68,cl=60,tr=7,cr=18,salto=0)),(.78,dict(ancas=.15,px=6,s1=0,s2=-1,hx=-4,pz=6,al=34,ar=34,bl=-18,br=-18,el=-50,er=-50,dl=0,dr=0,tl=-20,cl=26,tr=12,cr=14)),(1.0,Z0)])   # atira-se de peito e braços abertos
def pega(t):   # agarrado, cabeça de lado, a aguentar os puxões
    a,c=sen(t),sen(t*2,.1);return dict(PAR,ancas=0,px=24+3*c,s1=20+2*sen(t*2,.25),s2=7,pz=7*a,py=3*sen(t,.1),sz=5*sen(t,.2),hx=-26+3*c,hz=26,al=22,ar=22,bl=-46+4*c,br=-46-4*c,el=-34+5*a,er=-34-5*a,dl=-40,dr=-40,ml=.9,mr=.9,tl=-72+7*c,cl=62-9*c,tr=8+5*a,cr=16+9*a,tyl=9,tyr=9)
tomba=queda(PAR);bracos=chaves([(0,dict(bl=PAR["bl"],br=PAR["br"])),(.5,dict(bl=-34,br=-44)),(.85,dict(bl=30,br=24)),(1.1,dict(bl=44,br=40))])   # os braços acabam no chão
mov=Movimentos(b,fecha,dict(parado=(parado,4.0),correr=(correr,.62),atacar=(atacar,1.0),pega=(pega,1.0),cair=(lambda t:dict(tomba(t),ancas=max(0,1-t/.2),**bracos(t)),1.1)),maos)
# ---------------- jaqueta de ramagens, camisa e gravata
N_=2048;TI=512
def ramagens(fundo,cores,sem):
    """padrão de ramagens que se repete"""
    r=np.random.default_rng(sem);I=Image.new('RGB',(TI*3,TI*3),tuple(int(255*c) for c in fundo));d=ImageDraw.Draw(I);c_=lambda k,f=1.:tuple(int(255*min(1,x*f)) for x in cores[k])
    def rep(f):
        for i in range(3):
            for j_ in range(3):f(i*TI,j_*TI)
    for k,(x0,y0,fl) in enumerate(((60,130,1),(316,386,-1),(316,120,1),(60,390,-1))):
        def ramo(ox,oy):
            P=[(ox+x0+fl*(70*math.sin(t*2.6)+t*46),oy+y0+(-1)**k*(t*120-60)) for t in np.linspace(-.6,1.5,40)];d.line(P,fill=c_(2),width=7,joint='curve')
            for q in range(4,38,6):
                (x1,y1),(x2,y2)=P[q],P[q+1];a=math.atan2(y2-y1,x2-x1)+(1 if q%12==4 else -1)*1.0;L=44;f=[(x1+math.cos(a)*L*t+math.cos(a+1.57)*w*13,y1+math.sin(a)*L*t+math.sin(a+1.57)*w*13) for t,w in((0,0),(.25,.8),(.55,1),(.8,.6),(1,0),(.8,-.6),(.55,-1),(.25,-.8))];d.polygon(f,fill=c_(2,1.1 if q%4 else .85));d.line((x1,y1,f[4][0],f[4][1]),fill=c_(2,.6),width=2)
        rep(ramo)
    for k,(x0,y0,q,c) in enumerate(((128,128,46,0),(384,384,46,0),(384,128,36,1),(128,384,36,1),(256,256,20,0),(20,250,18,1),(256,20,20,1))):
        def flor(ox,oy):
            x,y=ox+x0,oy+y0
            for n,(rr,f) in enumerate(((q,1.),(q*.66,.78),(q*.36,1.1))):
                for i in range(6):a=i*math.pi/3+n*.5+k;d.ellipse((x+math.cos(a)*rr*.62-rr*.46,y+math.sin(a)*rr*.62-rr*.46,x+math.cos(a)*rr*.62+rr*.46,y+math.sin(a)*rr*.62+rr*.46),fill=c_(c,f),outline=c_(c,f*.62),width=3)
            d.ellipse((x-q*.17,y-q*.17,x+q*.17,y+q*.17),fill=c_(2))
        rep(flor)
    return np.asarray(I.crop((TI,TI,2*TI,2*TI)).resize((292,292),Image.LANCZOS),np.float32)/255
pad=ramagens((.10,.20,.86),((.88,.80,.66),(.78,.22,.16),(.80,.62,.26)),3)
Y_,X_=np.mgrid[0:N_,0:N_]
def fato(x):
    g=x.mean(2,keepdims=True);esc_=sm(.40,.28,g);sat=(x.max(2)-x.min(2))
    gr=((X_>.33*N_)&(X_<.43*N_)&(Y_>.045*N_)&(Y_<.19*N_)&(sat>.045))[...,None];gr=np.asarray(Image.fromarray((gr[...,0]*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9)),np.float32)[...,None]/255
    P=np.tile(pad,(N_//292+1,N_//292+1,1))[:N_,:N_];t=P*(.75+.35*(g/.17).clip(.5,1.4));bot=((x.max(2)<.05))[...,None];im=x*(1-esc_)+t*esc_;return im*(1-gr)+np.array((.36,.03,.028))*(.8+.8*g)*gr
textura('male_elegantsuit01.jpg',NOME+'_jaqueta_eq',2048,fato,.05);textura('shoes04.jpg',NOME+'_sapatos',1024,lambda x:x*1.15)
fa=b.itens['male_elegantsuit01'];fa.modifiers.clear();solda(fa,.0001);P=pontos(fa.data);x,y,z=P.T;ax=np.abs(x);corta_campo(fa,np.where((ax>.24)&(z>.80),-1,zcin-.005-z));maior=fa
fa=item(b,'male_elegantsuit01',obra(NOME+'_jaqueta_eq',80,0,'linho',22),1,.5);P=pontos(fa.data);N=normais(fa.data);r=ruido_suave(P,30,4);x,y,z=P.T;j=lambda n,l,ra:np.exp(-((P-np.array(b.osso(n+'_'+l).head_local))**2).sum(1)/ra**2);dob=sum(j('lowerarm',l,.10) for l in 'lr')+.5*sum(j('upperarm',l,.09) for l in 'lr')
cola(fa,P+N*(.0045*dob*np.sin(z*150+r[:,0]*6+x*40)+.0015*r[:,1]+.003+.010*sm(zcin+.10,zcin-.01,z)*(np.abs(x)<.24))[:,None])
# ---------------- calção, com carcela e botões de lado
mao=sum(b.W0[:,b.nomes.index(n)] for n in b.nomes if n.startswith(('hand','thumb','index','middle','ring_','pinky','lowerarm')))
def cam_(P):return np.maximum(np.maximum(P[:,2]-(zcin+.03),zcal-.075-P[:,2]),(mao-.3)*.1)
ca=do_corpo('calcao',cam_,.004,10);P=pontos(ca.data);N=normais(ca.data);x,y,z=P.T;r=ruido_suave(P,24,7);cola(ca,P+N*(.010+.010*sm(zcal-.02,zcal+.16,z)+.0045*np.sin(z*85+r[:,0]*6+x*25)*(np.exp(-((z-zcal)/.09)**2)+.8*np.exp(-((z-.86)/.07)**2)+.25)+.002*r[:,1])[:,None])
BE=(.52,.40,.25);tinge(ca,BE);uv_caixa(ca,1);b.veste(ca,b.pesos_do_corpo(pontos(ca.data)),.3,obra('0',84,0,'linho',14));borda(ca,.0075,(.46,.35,.21),obra('0',84,0,'linho',14),fica=lambda Q:Q[:,2].mean()<zcal+.05)
pts=[];tb=arvore(ca)
for s in(1,-1):
    for k in range(5):
        zz=zcal-.060+.032*k;K=b.osso('calf_l').head_local.lerp(b.osso('thigh_l').head_local,max(0,(zz-zcal)/.42)) if zz>zcal else b.osso('calf_l').head_local.lerp(b.osso('foot_l').head_local,(zcal-zz)/.40);h=tb.ray_cast(Vector((s*(abs(K.x)+.3),K.y-.015,zz)),Vector((-s,0,0)))
        if h[0]:pts.append((np.array(h[0]),np.array(h[1])))
espalha('botoes',pts,.0085,(.62,.60,.56),obra('0',28,92))
# meias brancas de renda e sapatos
me_=do_corpo('meias',lambda P:np.maximum(np.maximum(P[:,2]-(zcal-.04),.055-P[:,2]),(mao-.3)*.1),.005,4,1,2);P=pontos(me_.data);por_uv(me_,np.stack([np.arctan2(P[:,1],np.abs(P[:,0])-.13)*.10,P[:,2]],1))
n=512;yy,xx=np.mgrid[0:n,0:n]/n;lo=np.abs(((xx*6+yy*6)%1)-.5)+np.abs(((xx*6-yy*6)%1)-.5);im=np.repeat((.80+.14*sm(.25,.5,lo)-.30*(lo<.16))[...,None],3,2)*np.array((1,.985,.94));textura(Image.fromarray((im.clip(0,1)*255).astype(np.uint8)),NOME+'_renda',512,None,.10);uv=np.empty(len(me_.data.loops)*2,np.float32);me_.data.uv_layers[0].data.foreach_get('uv',uv);me_.data.uv_layers[0].data.foreach_set('uv',uv*9);tinge(me_);b.veste(me_,b.pesos_do_corpo(P),.3,obra(NOME+'_renda',90))
sh=b.itens['shoes04'];sh.modifiers.clear();corta(sh,(0,0,.098),(0,0,1));sa=item(b,'shoes04',obra(NOME+'_sapatos',34),1,.3)
# ---------------- cinta
eqc=0.;cc=(.36,.018,.018);MC=obra('0',86,0,'malha',7)
ci,R,cy=cintura([ca,fa],zcin-.085,zcin+.055,cc,MC,eqc,.006,5);ponta_cinta(ci,-.95,zcin-.06,.20,cc,MC,eqc,.045)
# ---------------- barrete verde com barra vermelha: malha comprida, com borla
def barrete():
    n=80;rx,ry=rxh+.012,ryh+.012;zb=zo.z+.050;V=[];cor=[];VD=np.array((.012,.085,.034));VM=np.array((.34,.016,.016));al=zth-zb
    for i,(q,h) in enumerate(((1.00,-.010),(1.055,-.012),(1.07,.0),(1.07,.022),(1.055,.034),(1.035,.036),(1.04,.05),(1.02,.066),(.97,.084),(.88,.098))):
        a=np.linspace(0,2*np.pi,n,endpoint=False);V.append(np.stack([np.sin(a)*q*rx,cyh-np.cos(a)*q*ry,np.full(n,zb+h*al/.10)],1))
    p0=np.array((0,cyh,zb+.105*al/.10));C=np.array([p0,p0+(.022,.03,.030),p0+(.066,.055,.028),p0+(.104,.068,-.030),p0+(.118,.066,-.110),p0+(.120,.050,-.190)]);rr=[.80,.62,.46,.37,.30,.16]
    t=np.linspace(0,1,len(C));T_=np.linspace(0,1,46)[1:]
    def spl(Y):
        Y=np.asarray(Y,float);u=T_*(len(Y)-1);i=np.minimum(u.astype(int),len(Y)-2);f=(u-i)[:,None] if Y.ndim>1 else u-i;p=lambda k:Y[np.clip(k,0,len(Y)-1)];return .5*(2*p(i)+(p(i+1)-p(i-1))*f+(2*p(i-1)-5*p(i)+4*p(i+1)-p(i+2))*f**2+(-p(i-1)+3*p(i)-3*p(i+1)+p(i+2))*f**3)
    Cs=spl(C);rs=spl(np.array(rr));Tn=norm(np.gradient(Cs,axis=0));a=np.linspace(0,2*np.pi,n,endpoint=False);chato=.95
    for i in range(len(Cs)):
        fr=np.array((0,-1.,0));u=fr-Tn[i]*(fr@Tn[i]);u=norm(u) if np.linalg.norm(u)>.1 else np.array((0,-1.,0));v=np.cross(u,Tn[i]);k=float(sm(.0,.9,T_[i]));Rx=rx*rs[i];V.append(Cs[i]+u*(np.cos(a)*(ry*rs[i])*(1-.25*k))[:,None]-v*(np.sin(a)*Rx*(1-.45*k))[:,None]*(1))
    o=grelha('barrete',V,True);P=pontos(o.data);nl=len(V);ln=np.repeat(np.arange(nl),n);barra=ln<5;r=ruido_suave(P,38,6);k=np.repeat(np.linspace(0,1,nl),n);o.data.update();no_=normais(o.data);cola(o,P+no_*(.0035*r[:,0]+.004*np.sin(k*26+np.tile(a,nl)*2)*sm(.2,.5,k))[:,None]);tinge(o,np.where(barra[:,None],VM,VD)*(1+.25*r[:,1:2]));por_uv(o,np.stack([np.tile(a/6.283*1.0,nl),k*.8],1))
    pass
    osso='head';b.veste_osso(o,osso,.6,obra('0',94,0,'malha',11));engrossa(o,.003)
    q=Cs[-1];bo=torno('bola',[(0,.012),(.011,.008),(.014,0),(.010,-.010),(0,-.013)],16);move(bo,Matrix.Translation(q));tinge(bo,VM);uv_caixa(bo,8);b.veste_osso(bo,osso,.5,obra('0',94,0,'malha',9));m=500;S0=q+rng.normal(size=(m,3))*(.005,.005,.002);dd=norm(rng.normal(0,.20,(m,3))+(0,0,-1.));S=S0[:,None]+dd[:,None]*(np.linspace(0,1,5)[None,:,None]*rng.uniform(.045,.06,m)[:,None,None]);poe_fios(b,S,.0011,np.tile(VM*.8,(m,1)),osso);return o,zb
bt,zb=barrete()
# ---------------- cabelo
base=np.array((.030,.018,.011));corf=lambda S:base*rng.lognormal(0,.22,(len(S),1))
esc=cabelo_zona(b,'short02',1.45);bpy.data.objects.remove(b.itens.pop('rehmanpolanski_beard_viking'));P=pontos(b.pele.data);x,y,z=P.T;ax=np.abs(x);pl=Pelo(b,zc-.09)
esc=esc*sm(zb+.030,zb+.006,z)*sm(cyh-.052,cyh-.034,y)
cima=lambda n:sm(.2,.7,n[:,2])[:,None]
pelos(pl,esc,14000,lambda g:(.014)+.016*sm(zo.z+.04,zo.z+.09,g[:,2]),lambda g,n:n*.3+cima(n)*np.array([.1,.5,.2])+(1-cima(n))*np.array([0,.4,-.9]),lambda g,n:cima(n)*np.array([0,.6,-.2])+(1-cima(n))*np.array([0,.4,-.9]),corf,guias=2600,solto=.0012,ruido=.25,afasta=(.0010,.004))
B,c=sobrancelhas(b,pl,'eyebrow007',base*.7,2000,(.004,.007));poe_fios(b,B,rng.uniform(.00012,.00019,len(B)),c,so_perto=1);poe_fios(b,B[::8][:,[0,2,4]],.0008,c[::8],so_longe=1);olhos(b)
acaba_pele(b,esc,[fa,ca,me_,sa],[fa,ca,me_,sa,bt],longe=.2,tira=lambda P:P[:,2]<.09);[acrescenta_ao(o,b.sombra_propria(o,[fa,ca,ci],raios=10)) for o in(ci,bt)]
exporta(b,mov)
