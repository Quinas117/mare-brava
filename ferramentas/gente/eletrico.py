"""Elétrico 28 de Lisboa: caixa de madeira pintada, janelas com caixilhos, lanternim, farol, para-choques e trólei."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read());exec(open(AQUI+'/coisas.py').read())
from PIL import ImageDraw,ImageFont
from movimentos import sen,chaves
L,Wd=2.36,.98;ZB,ZC,ZT=.30,.74,1.24   # comprimento, largura; base da caixa, peitoril, cimo das janelas
RD=(.46,-.46);RR=.165
b=Coisa('eletrico',{'chassi':(None,(0,.2,.17),(0,-.2,.17)),'caixa':('chassi',(0,.3,.35),(0,-.3,.35)),'trolei':('caixa',(0,-.05,1.52),(0,.75,1.86)),'eixo1':('chassi',(-.4,RD[1],RR),(.4,RD[1],RR)),'eixo2':('chassi',(-.4,RD[0],RR),(.4,RD[0],RR))})
def anda(v,ab):
    def f(t):r=v*t;s=sen(t/.5);q=sen(t/.25+.1);return {'eixo1':(r,0,0),'eixo2':(r,0,0),'caixa':(ab*.7*s,ab*q*.9,0,0,0,ab*.006*abs(q)),'trolei':(ab*1.2*q,0,ab*1.5*s)}
    return f
mov=Passos(b,dict(parado=(anda(0,.12),1.0),correr=(anda(360,1.0),1.0),atacar=(anda(360,1.6),1.0),cair=(lambda t:{'chassi':(0,0,0,0,0,0,max(.01,1-t))},1.1)))
CREME=(.80,.70,.47);MAD=(.30,.135,.045);ESC=(.035,.035,.04);LAT=(.80,.52,.16);PINT=obra('0',30,0,'lisa',1);MADE=obra('0',38,0,'madeira',1);FER=obra('0',48,60,'lisa',1);LATA=obra('0',24,92);G={}
def por(o,osso,mat_,cor,eq=0.,k=2.2,longe=.5,sujo=.06,perto=0):
    pinta(o,cor,k,eq,sujo);o['l']=longe;G.setdefault((osso,mat_,perto),[]).append((o,longe));return o
cx=lambda t,c,bis=.004:caixa('p',t,c,bis)
# planta com as pontas arredondadas
def planta(l,w,r,n=10):
    P=[]
    for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for q in np.radians(np.linspace(a0,a0+90,n)):P.append((sx*(w/2-r)+r*math.cos(q),sy*(l/2-r)+r*math.sin(q)))
    return np.array(P)
def sobe(nome,cam,mat_=None):
    """superfície por secções: (altura, comprimento, largura, raio)"""
    V=[np.c_[planta(l,w,r),np.full(40,z)] for z,l,w,r in cam];o=grelha(nome,V,True);bm=bmesh.new();bm.from_mesh(o.data)
    for z in(cam[0][0],cam[-1][0]):
        vs=[v for v in bm.verts if abs(v.co.z-z)<1e-6 and v.is_boundary]
        if len(vs)==40:vs.sort(key=lambda v:math.atan2(v.co.y/l_,v.co.x) if (l_:=2.4) else 0);bm.faces.new(vs)
    bm.to_mesh(o.data);bm.free();arruma_normais(o);m=o.modifiers.new('e','EDGE_SPLIT');m.split_angle=math.radians(38);aplica(o);return o
r=.20
por(sobe('saia',[(ZB,L-.05,Wd-.05,r-.02),(ZB+.012,L-.03,Wd-.03,r),(ZC-.30,L,Wd,r),(ZC-.03,L,Wd,r),(ZC,L-.02,Wd-.02,r)]),'caixa',PINT,(.9,.9,.9),1.,longe=1)
for z,h,e,c,m,eq in((ZC-.005,.022,.012,LAT,LATA,0),(ZC-.055,.010,.006,CREME,PINT,0),(ZB+.075,.010,.006,CREME,PINT,0),(ZB+.012,.026,.010,ESC,PINT,0),(ZT+.005,.022,.010,MAD,MADE,0)):por(sobe('friso',[(z-h/2,L+e*2-.001,Wd+e*2-.001,r+e),(z-h/2+.003,L+e*2,Wd+e*2,r+e),(z+h/2-.003,L+e*2,Wd+e*2,r+e),(z+h/2,L+e*2-.001,Wd+e*2-.001,r+e)]),'caixa',m,c,eq,longe=.6)
# vidros: faixa escura única por trás dos caixilhos; por dentro vê-se luz quente
vi=por(sobe('vidro',[(ZC,L-.05,Wd-.05,r-.02),(ZT,L-.05,Wd-.05,r-.02)]),'caixa',obra('0',5),(.030,.040,.045),longe=1,sujo=0)
v=pontos(vi.data)
por(sobe('verga',[(ZT,L-.012,Wd-.012,r),(ZT+.115,L-.012,Wd-.012,r)]),'caixa',PINT,CREME,longe=1)
nj=7;mont=[];cant=[];ys=np.linspace(-L/2+.235,L/2-.235,nj+1)
for s in(1,-1):
    for i,y in enumerate(ys):por(cx((.030,.052 if i not in(0,nj) else .075,ZT-ZC+.01),(s*(Wd/2-.013),y,(ZC+ZT)/2),.005),'caixa',PINT,CREME,longe=.5)
    for y0,y1 in zip(ys[:-1],ys[1:]):
        m=(y0+y1)/2;w=y1-y0-.052;zz=ZC+(ZT-ZC)*.66
        for t,c in(((.014,w,.016),(s*(Wd/2-.018),m,zz)),((.012,.014,ZT-ZC),(s*(Wd/2-.020),y0+.033,(ZC+ZT)/2)),((.012,.014,ZT-ZC),(s*(Wd/2-.020),y1-.033,(ZC+ZT)/2)),((.012,w,.014),(s*(Wd/2-.020),m,ZC+.012)),((.012,w,.014),(s*(Wd/2-.020),m,ZT-.012))):por(cx(t,c,.003),'caixa',MADE,MAD,longe=.4)
        # estores meio descidos e luz lá dentro
        if (i:=int(round((m+L/2)*10)))%3:por(cx((.004,w-.02,.075),(s*(Wd/2-.0245),m,ZT-.045),0),'caixa',obra('0',90,0,'linho',3),(.55,.48,.30),longe=.4)
        por(cx((.003,w*.55,.055),(s*(Wd/2-.0246),m,ZC+.20),0),'caixa',obra('0',40,0,'brasa',1),(.24,.13,.045),longe=.5,sujo=0)
        por(cx((.006,w-.05,.165),(s*(Wd/2+.002),m,ZB+.21),.003),'caixa',PINT,(.98,.98,.98),1.,longe=.4)   # almofadas da saia
# frente e traseira: três janelas, bandeira com o destino, farol, número e letreiro
def letras(nome,txt,tam,fundo,cor,w=512,h=128,bord=None):
    im=Image.new('RGB',(w,h),fundo);d=ImageDraw.Draw(im);f=ImageFont.truetype(next(p for p in('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') if os.path.exists(p)),tam);bb=d.textbbox((0,0),txt,font=f);d.text(((w-bb[2]-bb[0])/2,(h-bb[3]-bb[1])/2),txt,font=f,fill=cor)
    if bord:d.rectangle((5,5,w-6,h-6),outline=bord,width=6)
    textura(im.resize((512,512)),nome,512,None,.006)
letras('eletrico_destino','28 · GRAÇA',74,(16,16,18),(245,240,220));letras('eletrico_numero','28',210,(238,226,190),(20,20,24),256,256,(20,20,24));letras('eletrico_lado','CARRIS DO MAR',58,(238,226,190),(110,40,14),512,96)
def placa(tx,w,h,c,rz,osso='caixa',rug=45,brasa=0,longe=1):
    o=objeto('placa',[(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[(0,1,2,3)]);por_uv(o,[(0,0),(1,0),(1,1),(0,1)]);tinge(o);move(o,Matrix.Translation(c)@Matrix.Rotation(rz,4,'Z'));G.setdefault((osso,obra(tx,rug),0),[]).append((o,longe));return o
for s in(-1,1):
    y=s*L/2;rz=0 if s<0 else math.pi;f=lambda x,d,z:(x,y+s*d,z)
    for x,w in((-.205,.18),(0,.19),(.205,.18)):
        for t,c in(((.020,.022,ZT-ZC),(x-w/2-.004,-.012,(ZC+ZT)/2)),((.020,.022,ZT-ZC),(x+w/2+.004,-.012,(ZC+ZT)/2)),((w,.016,.016),(x,-.014,ZC+.014)),((w,.016,.016),(x,-.014,ZT-.014))):por(cx(t,f(*c),.003),'caixa',MADE,MAD,longe=.4)
    por(cx((.56,.050,.105),f(0,.006,ZT+.075),.012),'caixa',PINT,ESC,longe=.5);placa('eletrico_destino',.53,.082,f(0,.0325,ZT+.075),rz)
    placa('eletrico_numero',.15,.15,f(.235,.0035,ZC-.17),rz);placa('eletrico_numero',.0001,.0001,f(.235,.0,ZC-.17),rz)
    fa=torno('farol',[(0,.052),(.040,.050),(.060,.040),(.075,.034),(.080,.026),(.078,.0),(.060,-.035),(.030,-.05),(0,-.05)],28,'y');v=pontos(fa.data);v[:,1]*=1;fa.data.vertices.foreach_set('co',v.astype(np.float32).ravel());move(fa,Matrix.Translation(f(0,.045,ZC-.16))@Matrix.Rotation(0 if s<0 else math.pi,4,'Z'));por(fa,'caixa',LATA,LAT,longe=.6)
    vd=torno('lente',[(0,.030),(.03,.027),(.055,.016),(.066,.0)],28,'y');move(vd,Matrix.Translation(f(0,.080,ZC-.16))@Matrix.Rotation(0 if s<0 else math.pi,4,'Z'));por(vd,'caixa',obra('0',12,0,'brasa',2),(1.,.80,.45),longe=.8,sujo=0)
    for x in(-.335,.335):q=torno('pisca',[(0,.018),(.018,.013),(.026,0)],16,'y');move(q,Matrix.Translation(f(x,-.022,ZC-.235))@Matrix.Rotation(0 if s<0 else math.pi,4,'Z'));por(q,'caixa',obra('0',14,0,'brasa',1),(.75,.10,.03) if s>0 else (.95,.42,.05),longe=.4,sujo=0)
    # para-choques, engate, grelha salva-vidas e estribo
    a=np.linspace(-1,1,25);por(tubo('para',[(q*.44,y+s*(.085-.085*q*q),ZB-.005) for q in a],.027,10,1.0),'chassi',FER,ESC,longe=.5);por(cx((.07,.10,.045),f(0,.10,ZB-.005),.008),'chassi',FER,ESC,longe=.4)
    for x in np.linspace(-.36,.36,13):por(tubo('g',[(x,y+s*.01,ZB-.03),(x,y+s*.075,.055)],.008,6),'chassi',FER,ESC,longe=.4)
    por(tubo('g2',[(-.38,y+s*.078,.055),(.38,y+s*.078,.055)],.012,8),'chassi',FER,ESC,longe=.4);por(tubo('limpa',[f(.02,.012,ZC+.02),f(.075,.014,ZC+.27)],.004,6),'caixa',FER,ESC,longe=.3,perto=1)
    for x in(-.43,.43):   # portas nas plataformas, pegas de latão e degraus
        k=1 if x>0 else -1;yp=s*(L/2-.155);por(cx((.012,.20,ZC-ZB-.05),(k*(Wd/2+.001),yp-s*.02,(ZB+ZC)/2),.004),'caixa',MADE,MAD,longe=.4);por(tubo('pega',[(k*(Wd/2+.022),yp-s*.135,ZB+.12),(k*(Wd/2+.030),yp-s*.135,ZC),(k*(Wd/2+.022),yp-s*.135,ZT-.1)],.008,8),'caixa',LATA,LAT,longe=.4);por(cx((.10,.23,.018),(k*(Wd/2+.015),yp-s*.02,ZB-.085),.004),'chassi',MADE,MAD,longe=.4)
        for q in(-.09,.09):por(tubo('sup',[(k*(Wd/2-.03),yp-s*.02+q,ZB+.01),(k*(Wd/2+.02),yp-s*.02+q,ZB-.08)],.007,6),'chassi',FER,ESC,longe=.3)
for s in(1,-1):placa('eletrico_lado',.62,.10,(s*(Wd/2+.0065),0,ZT+.062),s*math.pi/2);placa('eletrico_numero',.13,.13,(s*(Wd/2+.0062),0,ZB+.215),s*math.pi/2)
# tejadilho: curvo, com lanternim e ventiladores
def telhado(nome,l,w,z,alt,r_,n=12):
    return sobe(nome,[(z,l,w,r_),(z+.012,l+.03,w+.03,r_+.015),(z+.026,l+.03,w+.03,r_+.015)]+[(z+.03+alt*math.sin(q),(l+.03)-(l*.30)*(1-math.cos(q)),(w+.03)-(w*.62)*(1-math.cos(q)),max(.03,(r_+.015)*(1-.55*(1-math.cos(q))))) for q in np.linspace(.05,1.40,n)])
por(telhado('teto',L-.01,Wd-.01,ZT+.112,.105,r),'caixa',obra('0',55,0,'lisa',1),(.20,.21,.20),longe=.8,sujo=.2)
zl=ZT+.215;por(cx((.50,1.66,.085),(0,0,zl),.012),'caixa',PINT,CREME,longe=.5)
for s in(1,-1):
    for y in np.linspace(-.70,.70,9):por(cx((.006,.125,.045),(s*.2505,y,zl+.004),.002),'caixa',obra('0',8),(.03,.045,.05),longe=.5,sujo=0)
por(telhado('teto2',1.72,.55,zl+.040,.045,.06),'caixa',obra('0',55,0,'lisa',1),(.22,.23,.22),longe=.6,sujo=.2)
for y in(-.95,.95):por(torno('vent',[(0,.05),(.045,.047),(.060,.03),(.040,.022),(.040,-.03),(0,-.03)],18),'caixa',FER,(.25,.25,.24),longe=.4);G[('caixa',FER,0)][-1][0].data.transform(Matrix.Translation((0,y,ZT+.235)))
# trólei: base com molas, vara e roldana
por(torno('base',[(0,.055),(.05,.05),(.09,.02),(.10,0),(0,0)],20),'caixa',FER,ESC,longe=.4);G[('caixa',FER,0)][-1][0].data.transform(Matrix.Translation((0,-.05,zl+.085)))
por(tubo('vara',[(0,-.05,1.555),(0,.35,1.72),(0,.98,1.965)],[.020,.014,.010],10),'trolei',FER,ESC,longe=.6);ro=torno('rold',[(0,.016),(.034,.016),(.026,.004),(.026,-.004),(.034,-.016),(0,-.016)],18);move(ro,Matrix.Translation((0,1.0,1.99))@Matrix.Rotation(math.pi/2,4,'Y'));por(ro,'trolei',LATA,LAT,longe=.5)
for s in(1,-1):por(tubo('mola',[(s*.045+.012*math.cos(q*9),-.05+.030*q+.0,1.56+.0125*q+.012*math.sin(q*9)) for q in np.linspace(0,5,90)],.0035,5),'trolei',FER,(.3,.3,.3),perto=1)
por(tubo('corda',[(0,.97,1.95),(0,1.10,1.55),(0,1.19,ZC+.05)],.0035,5),'trolei',obra('0',90),(.35,.26,.14),perto=1)
# chassi, rodas e molas de lâmina
por(cx((.62,1.75,.10),(0,0,.215),.01),'chassi',FER,ESC,longe=.5)
for s in(1,-1):
    por(cx((.035,1.35,.085),(s*.40,0,.19),.006),'chassi',FER,ESC,longe=.4)
    for q,y in enumerate(RD):
        por(cx((.05,.13,.12),(s*.425,y,RR),.01),'chassi',FER,(.06,.06,.06),longe=.4)
        for k in range(4):por(cx((.030,.42-.09*k,.010),(s*.44,y,RR+.085+.012*k),.002),'chassi',FER,(.08,.07,.06),longe=.2,perto=1)
        o=torno('roda',[(0,.045),(.045,.045),(.050,.028),(.125,.020),(.130,.034),(.158,.034),(.160,.0),(.176,-.002),(.178,-.014),(.150,-.018),(0,-.018)],40);v=pontos(o.data);rr=np.linalg.norm(v[:,:2],axis=1);move(o,Matrix.Translation((s*.365,y,RR))@Matrix.Rotation(s*math.pi/2,4,'Y'));por(o,'eixo2' if q==0 else 'eixo1',FER,np.where((rr>.145)[:,None],(.42,.41,.40),(.10,.09,.085)),longe=.6)
        for k in range(6):a=k*math.pi/3;c=cx((.022,.016,.075),(s*.392,y+math.sin(a)*.088,RR+math.cos(a)*.088),.004);move(c,Matrix.Translation((0,y,RR))@Matrix.Rotation(-a,4,'X')@Matrix.Translation((0,-y,-RR))@Matrix.Translation((0,-math.sin(a)*.088,.088-math.cos(a)*.088)));por(c,'eixo2' if q==0 else 'eixo1',FER,(.20,.19,.18),longe=.4)
# rebites da saia, só ao perto
rb=[]
for s in(1,-1):
    for y in np.linspace(-.92,.92,38):o=torno('r',[(0,.004),(.004,.003),(.006,0)],8);move(o,Matrix.Translation((s*(Wd/2-.001),y,ZB+.045))@Matrix.Rotation(s*math.pi/2,4,'Y'));rb.append(o)
por(junta_pecas('rebites',rb),'caixa',PINT,(.9,.9,.9),1.,perto=1)
todos=[]
for (osso,m,pt),l in G.items():
    lg=max(q for _,q in l);o=junta_pecas('p_'+osso,[q for q,_ in l]);b.veste_osso(o,osso,lg,m)
    if pt:o['so_perto']=1
    todos.append(o)
log('peças',len(todos))
for o in todos:
    if len(o.data.vertices)<90000 and not o.get('so_perto'):acrescenta_ao(o,b.sombra_propria(o,[o],.10,6))
exporta(b,mov)
