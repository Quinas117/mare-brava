"""Queijo da Serra a rolar: casca torrada, creme a escorrer da face aberta e a cinta de pano da cor da equipa."""
import sys,os;AQUI=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,AQUI)
exec(open(AQUI+'/gente.py').read());exec(open(AQUI+'/coisas.py').read())
from movimentos import sen,cos_,chaves
def cola(o,V):o.data.vertices.foreach_set('co',np.asarray(V,np.float32).ravel());o.data.update()
b=Coisa('queijo',{'roda':(None,(0,0,.45),(0,0,.85))})
VOLTA=2*math.pi*.465*1.85*1.15/6.0   # segundos de uma volta, para rolar sem patinar à velocidade da carta (rapidez, em scripts/cartas.gd)
rola=lambda t:{'roda':(360*t/VOLTA,2.5*sen(t/VOLTA),0,.012*sen(t/VOLTA,.2),0,.012*abs(sen(t/VOLTA)))}
quieto=lambda t:{'roda':(0,0,0)}
mov=Passos(b,dict(parado=(quieto,1.0),correr=(rola,VOLTA),atacar=(rola,VOLTA),cair=(lambda t:{'roda':(0,min(1,t/.5)**2*86,0,.12*min(1,t/.5),0,-.30*min(1,t/.5)**2)},.8)))
R,E_=.45,.150   # raio e meia largura; o eixo é x
rn=lambda P,k,s,c=0:ruido_suave(np.asarray(P,float),k,s)[:,c]
# perfil da casca; a face esquerda (+x) está aberta e mostra o creme
rr=[(0,-E_+.012),(R*.6,-E_+.004),(R*.86,-E_+.006),(R*.95,-E_+.030),(R*.99,-E_+.070),(R,0),(R*.99,E_-.070),(R*.96,E_-.030),(R*.90,E_+.000),(R*.84,E_+.004),(R*.80,E_-.004),(R*.785,E_-.022),(R*.5,E_-.024),(0,E_-.024)]
tt=np.linspace(0,1,170);pf=np.stack([np.interp(tt,np.linspace(0,1,len(rr)),[x[i] for x in rr]) for i in(0,1)],1)
pf[4:-4]=np.stack([np.convolve(pf[:,i],np.ones(9)/9,'valid') for i in(0,1)],1);o=torno('casca',pf.tolist(),220);V=pontos(o.data);a=np.arctan2(V[:,1],V[:,0]);r=np.hypot(V[:,0],V[:,1]);w=1+.010*rn(V,9,2)+.006*rn(V,28,5);V[:,:2]*=w[:,None];V+=normais(o.data)*(.0035*rn(V,70,8)*(r>R*.8))[:,None]
g=V[:,2];P=np.stack([g,V[:,0],V[:,1]+.45],1);cola(o,P);arruma_normais(o)
cr=sm(R*.80,R*.775,r)*(g>0);c=np.array((.62,.28,.055))*(1+.30*rn(V,16,4)+.22*rn(V,60,6))[:,None];c=c*(1-cr[:,None])+np.array((.97,.83,.48))*cr[:,None];tinge(o,c);uv_caixa(o,2);b.veste_osso(o,'roda',.5,obra('0',58,0,'couro',3))
# creme amanteigado: enche a face e escorre
dc=[(0,E_-.06),(R*.80,E_-.06),(R*.815,E_-.01),(R*.80,E_+.012),(R*.72,E_+.024),(R*.40,E_+.032),(0,E_+.034)];tq=np.linspace(0,1,60);dc=np.stack([np.interp(tq,np.linspace(0,1,7),[x[i] for x in dc]) for i in(0,1)],1);cm=torno('creme',dc.tolist(),160);v=pontos(cm.data);v[:,2]+=.010*rn(v,11,7)*(v[:,2]>E_);cola(cm,np.stack([v[:,2],v[:,0],v[:,1]+.45],1));arruma_normais(cm);L=[cm]
for y,comp,l in((-.02,.40,.050),(.12,.26,.036),(-.15,.31,.040),(.215,.17,.028),(-.245,.14,.026),(.05,.20,.030)):
    z0=.45-math.sqrt(max(0,(R*.80)**2-y*y))+.05;n=40;Q=[];ra=[]
    for t in np.linspace(0,1,n):
        z=z0-comp*t*.62;rq=math.hypot(y,z-.45);x=E_+.004 if rq<R*.86 else E_+.004-.30*(max(0,rq-R*.86));Q.append((x+.008*math.sin(t*3),y+.010*math.sin(t*4+y*20),max(z,.03)));ra.append(l*(1-.35*t)+.014*math.exp(-((t-.92)/.07)**2))
    ra=np.array(ra)*np.sqrt(np.clip(np.minimum(np.linspace(0,1,n)/.05,(1-np.linspace(0,1,n))/.08),.02,1));L.append(tubo('pingo',Q,ra,18,cima=(1,0,0)))
cm=junta_pecas('creme',L);m=cm.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.007;aplica(cm);alisa(cm,7,.6);v=pontos(cm.data);ou=copia(cm,'creme2');v2=v*[-1,1,1];cola(ou,v2);ou.data.flip_normals();cm=junta_pecas('creme',[cm,ou]);v=pontos(cm.data);arruma_normais(cm);tinge(cm,np.array((.93,.56,.13))*(1+.06*rn(v,14,3))[:,None]);uv_caixa(cm,1);b.veste_osso(cm,'roda',.5,obra('0',22))
# faixa de pano à volta, da cor da equipa, com o laço
pn=[(R*1.012,-.088),(R*1.030,-.084),(R*1.034,0),(R*1.030,.084),(R*1.012,.088)];tt=np.linspace(0,1,30);pn=np.stack([np.interp(tt,np.linspace(0,1,5),[x[i] for x in pn]) for i in(0,1)],1);f=torno('faixa',pn.tolist(),260);V=pontos(f.data);a=np.arctan2(V[:,1],V[:,0]);k=1+.010*rn(np.c_[np.cos(a),np.sin(a),V[:,2]*0]*R,9,2)+.0045*np.sin(V[:,2]*210+3*np.sin(a*4))+.004*np.sin(a*31+V[:,2]*40);V[:,:2]*=k[:,None];cola(f,np.stack([V[:,2],V[:,0],V[:,1]+.45],1));arruma_normais(f);tinge(f,(.85,.85,.85),1.);uv_caixa(f,2);b.veste_osso(f,'roda',.4,obra('0',90,0,'linho',6))
exporta(b,mov)
