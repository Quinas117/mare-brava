"""Zé Povinho: barrigudo de barba em colar e chapéu preto, com a cinta da cor da equipa, que faz o manguito."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read());exec(open(AQUI+'/coisas.py').read());exec(open(AQUI+'/povo.py').read())
from movimentos import *
from PIL import ImageDraw
NOME='zepovinho'
idade=.66;peso=.93
molda(1.75,1.1)
b=Boneco(NOME,dict(gender=1,age=idade,muscle=.55,weight=peso,race=dict(african=.03,asian=0,caucasian=.97)),dict(noseSize=.55,noseWidth=.55,noseHump=.15,noseTip=.3,chinWidth=.35,headWidth=.40,cheekbones=.35,lips=.0,mouthWidth=.35,earSize=.45,earWing=.4),['eyebrow009','short02','rehmanpolanski_beard_viking','rehmanpolanski_moustache_viking','male_casualsuit03','shoes01'],.14)
pele_tex(NOME,.13,'middleage',cor=1.12,tinta=(1.06,.93,.87))
zc=b.osso('head').head_local.z;zo,cyh,rxh,ryh,zth=medidas();zcin=b.osso('spine_01').head_local.z
# ---------------- animações
PAR=dict(tl=-6,cl=10,tr=4,cr=9,tyl=6,tyr=6,s1=-3,pz=6,hz=-5,hx=-2,al=22,ar=30,bl=-8,br=-6,el=-30,er=-24,ml=.6,mr=.6,cintl=1,cintr=1)
MAN=dict(PAR,s1=-4,hx=1,hz=-8,sz=3,ar=36,br=-72,er=-104,mr=1.45,pz=8,cintl=0,cintr=0)
def na_cinta(s):   # polegares na cinta
    return lambda l:lambda P,V:pose_mao(l,P((s*(float(R[:,45].max())+.040),cy-.01,zcin-.035)),V((-s*.2,-1,.35)),P((s*.85,.35,1.15)),(70,60,30))
def manguito(P,V):   # punho direito para cima e mão esquerda na dobra do braço
    pb=b.arm.pose.bones;pose_mao('r',P((-.27,-.33,1.52)),V((-.85,-.52,0)),P((-.42,-.62,.95)),(84,98,62));roda(b.p,'thumb_01_r',V((0,0,1)),-40);roda(b.p,'thumb_02_r',V((0,0,1)),-50)
    la,hr=pb['lowerarm_r'],pb['hand_r'];M=hr.matrix.copy();q=hr.matrix_basis.to_quaternion();t=math.degrees(2*math.atan2(q.y,q.w));t=(t+180)%360-180;roda(b.p,'lowerarm_r',(la.tail-la.head).normalized(),t*.62);hr.matrix=M;bpy.context.view_layer.update()   # o antebraço roda com o punho
    e=la.head.copy();u=pb['upperarm_r'].head.copy();d=(la.tail-e).normalized();pose_mao('l',e+d*.045+(u-e).normalized()*.065+V((.030,-.030,0)),V((.25,.1,1)),P((.7,.1,.9)),(42,46,28))
maos=Maos(cintl=('pelvis',PAR,'l',na_cinta(1)('l')),cintr=('pelvis',PAR,'r',na_cinta(-1)('r')),mang=('spine_03',MAN,'lr',manguito))
def parado(t):   # muda o peso de perna, respira com a barriga e olha para os lados
    a,s=sen(t/4),sen(t/2);return dict(PAR,s1=-3+1.8*s,s2=.8*sen(t/2,-.08),pz=6+7*a,py=2.4*a,sz=-4*a,hz=-4+15*sen(t/4,-.10)+3*s,hx=-1+3*sen(t/2,.2),cl=10-5*a,tl=-6+3*a,cr=9+5*a,tr=4-3*a)
def correr(t):   # passo gingão, de barriga para a frente
    f=t/.8;C=lambda d:cos_(f+d)
    return dict(PAR,cintl=0,cintr=0,px=1,s1=1+2*cos_(2*f+.1),pz=10*C(0),py=4*sen(f),sz=-9*C(.03),hz=8*C(.05),hx=-3+3*cos_(2*f+.2),tl=-10-25*C(0),tr=-10-25*C(.5),cl=14+48*max(0,C(.31))**1.2,cr=14+48*max(0,C(.81))**1.2,fl=9*C(.4),fr=9*C(.9),al=30,ar=30,bl=-4+32*C(.02),br=-4+32*C(.52),el=-58+16*C(.08),er=-58+16*C(.58),ml=1.2,mr=1.2,salto=3.5*abs(sen(f,.05)))
Z0=dict(PAR,px=0,py=0,sz=0,s2=0,salto=0,cintl=1,cintr=1)
atacar=chaves([(0,Z0),(.20,dict(px=-5,pz=-30,sz=-17,hz=30,s1=-6,hx=0,ar=84,br=30,er=-34,mr=.1,tl=-22,cl=30,tr=8,cr=22,cintl=1,cintr=0)),(.40,dict(px=7,pz=28,sz=15,hz=-22,s1=8,hx=-4,ar=66,br=-74,er=-10,tl=-36,cl=36,tr=12,cr=12)),(.53,dict(px=10,pz=42,sz=21,hz=-32,s1=12,ar=22,br=-88,er=-46,tl=-40,cl=42,tr=12,cr=16)),(.76,dict(px=2,pz=20,sz=6,hz=-12,s1=0,ar=30,br=-30,er=-50,cintl=1,cintr=.2)),(1.0,Z0)])   # bofetada de mão aberta
M0=dict(MAN,mang=0,px=0,salto=0,cintl=1,cintr=1)
gesto=chaves([(0,dict(M0,**{k:PAR[k] for k in('s1','hx','hz','pz')},sz=0)),(.13,dict(mang=.12,cintl=.3,cintr=.1,px=6,s1=11,sz=-7,hx=9,hz=2,tl=-20,cl=36,tr=-10,cr=36,salto=0)),(.31,dict(mang=1,cintl=0,cintr=0,px=-5,s1=-12,sz=5,hx=-7,hz=-10,tl=-4,cl=4,tr=6,cr=4,salto=5)),(.43,dict(px=0,s1=-3,hx=3,tl=-10,cl=18,tr=0,cr=17,salto=0)),(.57,dict(px=-4,s1=-10,hx=-4,tl=-5,cl=6,tr=5,cr=6)),(.72,dict(px=-1,s1=-5,hx=2,hz=-6,tl=-7,cl=12,tr=3,cr=11)),(.88,dict(mang=1,cintl=0,cintr=0,s1=-6,hx=0)),(1.1,dict(M0,**{k:PAR[k] for k in('s1','hx','hz','pz','tl','cl','tr','cr')},sz=0))])
tomba=queda(PAR);bracos=chaves([(0,dict(bl=PAR["bl"],br=PAR["br"])),(.5,dict(bl=-34,br=-44)),(.85,dict(bl=30,br=24)),(1.1,dict(bl=44,br=40))])   # os braços acabam no chão
mov=Movimentos(b,fecha,dict(parado=(parado,4.0),correr=(correr,.8),atacar=(atacar,1.0),manguito=(gesto,1.1),cair=(lambda t:dict(tomba(t),cintl=max(0,1-t/.2),cintr=max(0,1-t/.2),**bracos(t)),1.1)),maos)
# ---------------- camisa e calças: tecido novo sobre o molde
r_=np.random.default_rng(5);N_=2048
def trama(s,k=1.2):return np.asarray(Image.fromarray(np.random.default_rng(s).integers(0,255,(N_,N_),np.uint8)).filter(ImageFilter.GaussianBlur(k)),np.float32)[...,None]/255-.5
Y_,X_=np.mgrid[0:N_,0:N_]/N_
def pano(x):
    gan=(((x[...,2]-x[...,0])>.05)*(Y_<.60)*255).astype(np.uint8);gan=np.asarray(Image.fromarray(gan).filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.MinFilter(15)).filter(ImageFilter.GaussianBlur(1)),np.float32)[...,None]/255;l=x.mean(2,keepdims=True)
    cam=np.array((.90,.87,.79))*(1+.12*trama(1))
    cor=np.array((.40,.27,.17));cal=cor*(.62+.38*(l/np.median(l[gan[...,0]>.5])).clip(.5,1.25))*(1+.28*trama(3,1.0)+.02*np.sin(X_*N_*.9)[...,None]);im=cam*(1-gan)+cal*gan
    rem=[(.185,.355,.050,.062,(.20,.27,.42),5),(.735,.345,.052,.060,(.55,.40,.22),-8),(.30,.19,.040,.045,(.48,.20,.14),7)]
    I=Image.fromarray((im.clip(0,1)*255).astype(np.uint8))
    for cx,cy,w,h,c,g in rem:   # remendos cosidos à mão
        W_,H_=int(w*2*N_),int(h*2*N_);p=Image.new('RGBA',(W_,H_));a=(np.array(c)*(1+.6*trama(int(cx*99))[:H_,:W_]));a[:,::14]*=.86;p=Image.fromarray(np.dstack([(a.clip(0,1)*255).astype(np.uint8),np.full((H_,W_),255,np.uint8)]));d=ImageDraw.Draw(p)
        for i in range(8,W_-8,22):[d.line((i,yy,i+11,yy+3),fill=(236,226,200,255),width=4) for yy in(9,H_-13)]
        for i in range(8,H_-8,22):[d.line((xx,i,xx+3,i+11),fill=(236,226,200,255),width=4) for xx in(9,W_-13)]
        p=p.rotate(g,expand=True,resample=Image.BICUBIC);I.paste(p,(int(cx*N_-p.width/2),int(cy*N_-p.height/2)),p)
    return np.asarray(I,np.float32)/255
textura('male_casualsuit03.jpg',NOME+'_pano',2048,pano,.05)
fa=b.itens['male_casualsuit03'];fa.modifiers.clear();P=pontos(fa.data);ax=np.abs(P[:,0]);h=np.array(b.osso('lowerarm_l').head_local);t_=np.array(b.osso('lowerarm_l').tail_local)
d=norm(t_-h);corta_campo(fa,np.where((ax>.25)&(P[:,2]>.95),np.stack([ax,P[:,1],P[:,2]],1)@d-h@d-.085,-1))   # mangas arregaçadas
fa=item(b,'male_casualsuit03',obra(NOME+'_pano',88,0,'linho',18),1,.5);P=pontos(fa.data);N=normais(fa.data);r=ruido_suave(P,26,4);x,y,z=P.T;j=lambda n,l,ra:np.exp(-((P-np.array(b.osso(n+'_'+l).head_local))**2).sum(1)/ra**2)
dob=sum(j(n,l,.12) for n in('lowerarm','calf') for l in 'lr')+1.0*np.exp(-((z-.11)/.10)**2)+.6*sum(j('upperarm',l,.12) for l in 'lr')+.35
cola(fa,P+N*(.005+.0055*dob*np.sin(z*120+r[:,0]*7+x*50)+.0035*r[:,1]+.010*sm(.75,.3,z)+.008*sm(.26,.34,np.abs(x)))[:,None])
W=b.le_pesos(fa);t=borda(fa,.0135,(.80,.77,.70),obra('0',90,0,'linho',5),W=W,fica=lambda Q:np.abs(Q[:,0]).min()>.25)
sa=item(b,'shoes01',obra(NOME+'_sapatos',60),1,.3);textura('shoes01.jpg',NOME+'_sapatos',1024,lambda x:x.mean(2,keepdims=True)*np.array((.72,.50,.36))*1.15)
# ---------------- colete e cinta
LIN=obra('0',90,0,'linho',9);roup=[fa]
co=colete(fa,zcin-.03,zcin+.17,.035,(.055,.045,.042),0,obra('0',92,0,'linho',8))
if co:
    roup.append(co);pts=[]
    for k in range(4):
        q=na_frente(co,.055,zcin+.03+.055*k)
        if q:pts.append((q[0]+q[1]*.001,q[1]))
    espalha('botoes',pts,.0085,(.46,.33,.16),obra('0',36,85))
eqc=1.;cc=(.85,.85,.85)
ci,R,cy=cintura([o for o in roup],zcin-.118,zcin+.035,cc,obra('0',88,0,'malha',7),eqc,.016,5);ponta_cinta(ci,.95,zcin-.075,.25,cc,obra('0',88,0,'malha',7),eqc,.048,'pelvis')
# ---------------- chapéu
ch,zb=chapeu(1.75,.058,(.018,.016,.017),obra('0',94),.046,-2,.022,1.02,(.03,.027,.027))
# ---------------- cabelo e barba
base=np.array((.022,.013,.008));corf=lambda S:base*rng.lognormal(0,.22,(len(S),1))*1+np.array((.07,.068,.065))*(rng.random((len(S),1))<.10)
esc=cabelo_zona(b,'short02',1.40,.03,4);bb=cabelo_zona(b,'rehmanpolanski_beard_viking',b.osso('neck_01').head_local.z,.022,3);mo_=cabelo_zona(b,'rehmanpolanski_moustache_viking',zc,.018,2);P=pontos(b.pele.data);x,y,z=P.T;ax=np.abs(x);bb=bb*(y<cyh+.012);pl=Pelo(b,zc-.09)
esc=esc*sm(zb+.035,zb+.010,z)*sm(cyh-.050,cyh-.030,y);mo_=sm(zo.z-.079,zo.z-.072,z)*sm(zo.z-.049,zo.z-.054,z)*sm(.040,.030,ax)*(y<cyh-.05)
pelos(pl,esc,6500,lambda g:.030+.02*sm(cyh,cyh+.06,g[:,1])+(.018),lambda g,n:np.array([0,.35,-.9])+n*.3,lambda g,n:np.array([0,.2,-1.])+n*(.45),corf,solto=.0025,afasta=(.001,.008))
qz=queixo_z();lz=zo.z-.090+.055*sm(.028,.066,ax);bb=sm(lz+.006,lz-.006,z)*(z>qz-.012-.02*sm(.02,.06,ax))*(y<cyh-.004)*(y<cyh-.02+.0*z)
# sobe pela patilha até ao cabelo
pat=sm(.052,.062,ax)*sm(cyh-.055,cyh-.035,y)*sm(cyh+.005,cyh-.010,y)*(z>zo.z-.07)*(z<zo.z+.05);bb=np.maximum(bb,pat)
pelos(pl,bb,13000,lambda g:.030+.022*sm(zo.z-.05,zo.z-.12,g[:,2]),lambda g,n:np.array([0,-.2,-.5])+n*.7,lambda g,n:np.array([0,-.25,-.9])+n*.55,corf,solto=.003,ruido=.7,rebelde=.12)
B,c=sobrancelhas(b,pl,'eyebrow009',base*.8,1150,(.004,.008));poe_fios(b,B,rng.uniform(.00015,.00024,len(B)),c,so_perto=1);poe_fios(b,B[::8][:,[0,2,4]],.0009,c[::8],so_longe=1);olhos(b)
acaba_pele(b,np.maximum(esc,bb*.7),[fa,sa],[fa]+roup[1:]+ch,longe=.2,tira=lambda P:P[:,2]<.10);[acrescenta_ao(o,b.sombra_propria(o,[b.pele,fa]+roup[1:]+[ci],raios=10)) for o in roup[1:]+ch[:1]];acrescenta_ao(fa,b.sombra_propria(fa,[ci]+roup[1:],raios=10))
exporta(b,mov)
