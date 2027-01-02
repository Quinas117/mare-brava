# Cenário de cada carta de tropa, sem a figura, feito no Blender (pip install bpy==5.3.1).
# python ferramentas/cartas/cenarios.py <pasta de trabalho> [qualidade 0-1] [carta ...]; depois correr juntar.py.
# A figura fica em y=0, a câmara olha para +y. Ao centro cabe a janela da carta; os lados só se veem na página do baralho.
import bpy,sys,os,math,random
import numpy as np
from PIL import Image
AQUI=os.path.dirname(os.path.abspath(__file__));TEX=os.path.join(AQUI,'../../realista/tex/')
SAIDA=sys.argv[1];QUAL=float(sys.argv[2]) if len(sys.argv)>2 else 1
pi=math.pi;L=(1000,600)

def cor(h):  # cor como se vê no ecrã, passada a luz linear
    if not isinstance(h,str):return (*h,1)
    return (*[(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c in [int(h[i:i+2],16)/255 for i in(0,2,4)]],1)

# --- materiais ---------------------------------------------------------------
_m={}
def mat(c='808080',rug=.8,luz=0,tex=None,esc=1.0,metal=0,varia=0,ruido=6,relevo=0,c2=None):
    """c: cor; tex: textura de realista/tex multiplicada pela cor; varia: manchas de ruído até c2 (ou mais escuro); relevo: altura do ruído."""
    k=(c,rug,luz,tex,esc,metal,varia,ruido,relevo,c2)
    if k in _m:return _m[k]
    m=bpy.data.materials.new('m');m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links.new;p=n['Principled BSDF']
    p.inputs['Roughness'].default_value=rug;p.inputs['Metallic'].default_value=metal;p.inputs['Base Color'].default_value=cor(c)
    if luz:p.inputs['Emission Color'].default_value=cor(c);p.inputs['Emission Strength'].default_value=luz
    g=n.new('ShaderNodeNewGeometry');sai=None
    def esc_(s):v=n.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[3].default_value=s;l(g.outputs['Position'],v.inputs[0]);return v.outputs[0]
    def mistura(a,b,f,modo='MIX'):
        x=n.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type=modo
        for s,v in((x.inputs[0],f),(x.inputs[6],a),(x.inputs[7],b)):
            if hasattr(v,'links'):l(v,s)
            else:s.default_value=v
        return x.outputs[2]
    if tex:
        def im(f,cs):
            t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(TEX+f,check_existing=True);t.image.colorspace_settings.name=cs;t.projection='BOX';t.projection_blend=.2;l(esc_(esc),t.inputs[0]);return t.outputs[0]
        plano=tex.startswith('azulejo');sai=mistura(im(tex+('.png' if plano else '_diff.jpg'),'sRGB'),cor(c),1.0,'MULTIPLY')
        if not plano:
            nm=n.new('ShaderNodeNormalMap');nm.inputs[0].default_value=1.2;l(im(tex+'_nor_gl.jpg','Non-Color'),nm.inputs[1]);l(nm.outputs[0],p.inputs['Normal'])
    if varia or relevo:
        r=n.new('ShaderNodeTexNoise');r.inputs['Detail'].default_value=6;l(esc_(ruido),r.inputs['Vector'])
        if varia:
            q=n.new('ShaderNodeMapRange');q.inputs[1].default_value=.35;q.inputs[2].default_value=.68;q.inputs[4].default_value=varia;l(r.outputs[0],q.inputs[0])
            sai=mistura(sai or cor(c),cor(c2) if c2 else tuple(v*.35 for v in cor(c)[:3])+(1,),q.outputs[0])
        if relevo and not tex:
            b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=relevo;l(r.outputs[0],b.inputs['Height']);l(b.outputs[0],p.inputs['Normal'])
    if sai:
        l(sai,p.inputs['Base Color'])
        if luz:l(sai,p.inputs['Emission Color'])
    _m[k]=m;return m

# --- formas --------------------------------------------------------------------
def malha(V,F,m,liso=False,nome='o'):
    me=bpy.data.meshes.new(nome);me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F]);me.materials.append(m);o=bpy.data.objects.new(nome,me);bpy.context.collection.objects.link(o)
    if liso:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def chanfro(o,r=.01,n=2):
    b=o.modifiers.new('b','BEVEL');b.width=r;b.segments=n;return o
def caixa(x,y,z,lx,ly,lz,m,rot=0,ch=0):
    """x,y: centro; z: base."""
    V=[(a*lx/2,b*ly/2,c*lz) for c in(0,1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];o=malha(V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m);o.location=(x,y,z);o.rotation_euler.z=rot
    return chanfro(o,ch) if ch else o
def torno(perfil,m,onde=(0,0,0),rot=(0,0,0),n=32,esc=(1,1,1)):
    """perfil: pares raio, altura."""
    V=[(r*math.cos(2*pi*i/n),r*math.sin(2*pi*i/n),z) for r,z in perfil for i in range(n)];k=len(perfil)
    F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range((k-1)*n,k*n))]
    o=malha(V,F,m,True);o.location=onde;o.rotation_euler=rot;o.scale=esc;o.data.set_sharp_from_angle(angle=.7);return o
def bola(x,y,z,r,m,esc=(1,1,1),rot=0,n=20):
    return torno([(max(1e-4,r*math.sin(pi*i/n)),-r*math.cos(pi*i/n)) for i in range(n+1)],m,(x,y,z),(0,0,rot),24,esc)
def tubo(pts,r,m):
    c=bpy.data.curves.new('t','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for a,b in zip(s.points,pts):a.co=(*b,1)
    c.materials.append(m);o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);return o
def fbm(n,f,oit,sem):
    r=np.random.default_rng(sem);s=np.zeros((n,n));k=1;t=0
    for i in range(oit):
        q=int(f*2**i)+2;s+=np.asarray(Image.fromarray(r.random((q,q)).astype(np.float32)).resize((n,n),Image.BICUBIC))*k;t+=k;k*=.5
    return s/t
def terreno(x0,x1,y0,y1,alt,m,n=220):
    """alt: função de X,Y em matriz que dá as alturas."""
    X,Y=np.meshgrid(np.linspace(x0,x1,n),np.linspace(y0,y1,n));Z=alt(X,Y);V=np.stack([X,Y,Z],-1).reshape(-1,3);i=np.arange((n-1)*n).reshape(n-1,n)[:,:-1].ravel()
    return malha(V,np.stack([i,i+1,i+n+1,i+n],1),m,True)
def chao(m,z=0):return malha([(-300,-20,z),(300,-20,z),(300,600,z),(-300,600,z)],[(0,1,2,3)],m)
def mar(c='0e5a6b',alt=.12,sem=1,longe=400,c2=None,rug=.12):
    r=np.random.default_rng(sem);on=[(r.normal(0,.5),l_,r.uniform(0,6)) for l_ in(1.3,1.9,2.7,4.1,6.5,9.5)]
    def h(X,Y):
        Z=0
        for a,l_,f in on:
            s=np.sin((X*math.sin(a)+Y*math.cos(a))*2*pi/l_+f+.6*np.sin(X/l_));Z=Z+(1-np.abs(s))**1.5*l_*alt*.16
        return Z*np.exp(-np.maximum(Y,0)/60)
    m=mat(c,rug,relevo=.05,ruido=3.5,varia=.5 if c2 else 0,c2=c2)
    terreno(-14,14,-5,24,h,m,420);return malha([(-900,23,0),(900,23,0),(900,longe*4,0),(-900,longe*4,0)],[(0,1,2,3)],m)
def penedo(x,y,z,r,m,sem=0,esc=(1,1,1),duro=.35):
    n=48;t=np.linspace(0,pi,n);V=[];g=fbm(n,3,4,sem);g[:,-1]=g[:,0]
    k=np.linspace(0,1,n)**6;g=g*(1-k)+g[:,:1]*k;g[0]=g[0,0];g[-1]=g[-1,0]
    for i in range(n):
        for j in range(n-1):
            a=2*pi*j/(n-1);q=r*(1-duro+2*duro*g[i,j]);V.append((q*math.sin(t[i])*math.cos(a)*esc[0],q*math.sin(t[i])*math.sin(a)*esc[1],q*math.cos(t[i])*esc[2]))
    w=n-1;F=[(i*w+j,(i+1)*w+j,(i+1)*w+(j+1)%w,i*w+(j+1)%w) for i in range(n-1) for j in range(w)];o=malha(V,F,m,True);o.location=(x,y,z);return o
def arco(x,y,z,raio,pe,m,n=13,larg=.16,fundo=.14):
    """Aduelas de um arco virado para a câmara, com ombreiras até z-pe."""
    for i in range(n):
        a=pi*(i+.5)/n;w=pi*(raio+larg/2)/n*.95;o=caixa(0,0,-larg/2,w,fundo,larg,m,ch=.008);o.location=(x+math.cos(a)*(raio+larg/2),y,z+math.sin(a)*(raio+larg/2));o.rotation_euler=(0,pi/2-a,0)
        for v in o.data.vertices:v.co.z-=larg/2
        o.location=(x+math.cos(a)*(raio+larg),y,z+math.sin(a)*(raio+larg))
    for s in(-1,1):
        for i in range(int(pe/.22)):caixa(x+s*(raio+larg/2),y,z-.22*(i+1),larg,fundo,.21,m,ch=.008)
def semicirculo(x,y,z,raio,pe,m,n=24):
    V=[(x-raio,y,z-pe),(x+raio,y,z-pe)]+[(x+raio*math.cos(pi*i/n),y,z+raio*math.sin(pi*i/n)) for i in range(n+1)];return malha(V,[tuple(range(len(V)))],m)
def telhado(x,y,z,lx,ly,h,m,rot=0,ao_lado=True):
    """Duas águas; a cumeeira corre ao longo de x, ou de y se ao_lado for falso."""
    if not ao_lado:lx,ly=ly,lx
    a,b=lx/2,ly/2;o=malha([(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0),(-a,0,h),(a,0,h)],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(3,2,1,0)],m);o.location=(x,y,z);o.rotation_euler.z=rot+(0 if ao_lado else pi/2);return o
TELHA=dict(c='b5532f',rug=.85,varia=.7,ruido=3,relevo=.05,c2='7d3a24')
def casa(x,y,lx,ly,h,m,tel=None,rot=0,andares=2,jan=2,acesas=0,caixilho='efe9dc',ao_lado=True,vidro='1b2b38',telh=.9,porta='3c5a4a'):
    """Fachadas com janelas nos quatro lados."""
    caixa(x,y,0,lx,ly,h,m,rot);c,s=math.cos(rot),math.sin(rot);P=lambda a,b:(x+a*c-b*s,y+a*s+b*c)
    telhado(x,y,h,lx+.35,ly+.35,telh,tel or mat(**TELHA),rot,ao_lado);r=random.Random(int(x*13+y*7));am=mat(caixilho,.6);pa=h/andares
    for face in range(4):
        la=lx if face%2==0 else ly;pr=ly if face%2==0 else lx;fr=rot+face*pi/2;q=max(1,round(jan*la/lx))
        for an in range(andares):
            for i in range(q):
                a=(i+.5)/q*la-la/2;b=-pr/2;A,B=[(a,b),(-b,a),(-a,-b),(b,-a)][face];w=.62;e_porta=an==0 and i==q//2;hh=1.9 if e_porta else 1.05;z=0 if e_porta else an*pa+pa*.36
                X,Y=P(A,B);caixa(X,Y,z,w+.2,.08,hh+.12,am,fr)
                for dx in([-1,1] if not e_porta else [0]):
                    nx,ny=X+math.cos(fr)*dx*w*.26+math.sin(fr)*.05,Y+math.sin(fr)*dx*w*.26-math.cos(fr)*.05
                    caixa(nx,ny,z+.06,w*(.46 if dx else 1),.03,hh-.06,mat(porta,.5) if e_porta else (mat('ff9a3c',.5,1.5) if r.random()<acesas else mat(vidro,.12)),fr)
def pao(x,y,z,r,rot=0,sem=0):return penedo(x,y,z+r*.42,r,mat('a8642c',.75,varia=.8,ruido=9,relevo=.02,c2='d9a25e'),sem,(1,1,.62),.08)
def pipa(x,y,z,r,c,eixo=(pi/2,0,0),madeira='d09058'):
    p=[(r*(.80+.20*math.sin(pi*i/12)),-c/2+c*i/12) for i in range(13)];torno(p,mat(madeira,.6,tex='tabuas',esc=1.4),(x,y,z),eixo,28)
    R=bpy.data.objects[-1] if False else None
    for t in(.04,.24,.76,.96):
        q=r*(.80+.20*math.sin(pi*t))+.006;o=torno([(q,-.022),(q+.008,-.022),(q+.008,.022),(q,.022)],mat('3b3634',.45,metal=.9),(0,0,0),eixo,28)
        from mathutils import Euler,Vector
        o.location=Vector((x,y,z))+Euler(eixo).to_matrix()@Vector((0,0,-c/2+c*t))
def barco(x,y,z,c,m,m2,rot=0,larg=.34,alt=.3,incl=0):
    """Casco aberto com as pontas levantadas."""
    n,k=22,9;V=[]
    for esp in(1,.9):
        for i in range(n):
            t=i/(n-1)*2-1;w=larg*(1-abs(t)**2.4)**.8*c/2*esp+.004;sobe=abs(t)**3*alt*c*.55
            for j in range(k):
                a=pi*j/(k-1);V.append((t*c/2*(1 if esp==1 else .97),-math.cos(a)*w,sobe+alt*c*.5*(1-math.sin(a)**.8)+(0 if esp==1 else .02*c*math.sin(a))))
    F=[];B=n*k
    for i in range(n-1):
        for j in range(k-1):F+=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j)];F+=[(B+i*k+j,B+(i+1)*k+j,B+(i+1)*k+j+1,B+i*k+j+1)]
        for j in(0,k-1):F.append((i*k+j,(i+1)*k+j,B+(i+1)*k+j,B+i*k+j))
    o=malha(V,F,m,True);o.data.materials.append(m2);o.location=(x,y,z);o.rotation_euler=(incl,0,rot)
    for p in o.data.polygons:
        if p.index%1==0 and min(v%k for v in p.vertices if v<B) in(0,k-2) if all(v<B for v in p.vertices) else False:p.material_index=1
    return o

# --- luz e câmara ------------------------------------------------------------------
def mundo(alto,baixo,forca=1,nuvens=0,c_nuvem='ffffff',esc=2.2,sem=0,meio=.28,corte=.5):
    w=bpy.context.scene.world=bpy.data.worlds.new('w');w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links.new;bg=n['Background'];bg.inputs[1].default_value=forca
    t=n.new('ShaderNodeTexCoord');s=n.new('ShaderNodeSeparateXYZ');l(t.outputs['Generated'],s.inputs[0]);q=n.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';q.inputs[1].default_value=-.02;q.inputs[2].default_value=meio;l(s.outputs[2],q.inputs[0])
    x=n.new('ShaderNodeMix');x.data_type='RGBA';x.inputs[6].default_value=cor(baixo);x.inputs[7].default_value=cor(alto);l(q.outputs[0],x.inputs[0]);sai=x.outputs[2]
    if nuvens:
        v=n.new('ShaderNodeVectorMath');v.operation='MULTIPLY_ADD';v.inputs[1].default_value=(esc,esc,esc*3.2);v.inputs[2].default_value=(sem*3.1,sem,0);l(t.outputs['Generated'],v.inputs[0])
        r=n.new('ShaderNodeTexNoise');r.inputs['Detail'].default_value=8;r.inputs['Distortion'].default_value=.3;l(v.outputs[0],r.inputs['Vector']);k=n.new('ShaderNodeMapRange');k.interpolation_type='SMOOTHSTEP';k.inputs[1].default_value=corte;k.inputs[2].default_value=corte+.18;k.inputs[4].default_value=nuvens;l(r.outputs[0],k.inputs[0])
        y=n.new('ShaderNodeMix');y.data_type='RGBA';l(k.outputs[0],y.inputs[0]);l(sai,y.inputs[6]);y.inputs[7].default_value=cor(c_nuvem);sai=y.outputs[2]
    l(sai,bg.inputs[0])
def _lampada(tipo,c,f,onde,rot=(0,0,0),**k):
    d=bpy.data.lights.new('l',tipo);d.color=cor(c)[:3];d.energy=f
    for a,b in k.items():setattr(d,a,b)
    o=bpy.data.objects.new('l',d);o.location=onde;o.rotation_euler=rot;bpy.context.collection.objects.link(o);return o
def sol(c='fff0d8',f=4,alt=45,az=-35,ang=.02):
    """az: graus à volta; negativo vem da esquerda, de trás da câmara."""
    return _lampada('SUN',c,f,(0,0,10),(math.radians(90-alt),0,math.radians(az)),angle=ang)
def lampada(x,y,z,c='ffb060',f=60,r=.12):return _lampada('POINT',c,f,(x,y,z),shadow_soft_size=r)
def painel(x,y,z,c,f,t,rot):return _lampada('AREA',c,f,(x,y,z),rot,size=t)
def camara(z=1.4,mira=1.35,dist=4,fov=33,abre=.12,foco=None):
    c=bpy.data.cameras.new('c');c.sensor_fit='VERTICAL';c.angle=math.radians(fov);c.clip_end=3000;c.dof.use_dof=True;c.dof.focus_distance=foco or dist+.6;c.dof.aperture_fstop=c.lens/1000/abre*1
    o=bpy.data.objects.new('c',c);o.location=(0,-dist,z);o.rotation_euler=(pi/2+math.atan2(mira-z,dist),0,0);bpy.context.collection.objects.link(o);bpy.context.scene.camera=o

# --- cenários ------------------------------------------------------------------------
def craque():  # estádio à noite
    camara(1.35,1.2,6,28,.14);mundo('0a1430','1d3560',.7)
    g=mat('2f7d34',.9,varia=.35,ruido=40,c2='1f5d28');g2=mat('3f9640',.9,varia=.35,ruido=40,c2='2c7434')
    for i in range(16):malha([(-60,-8+i*3.2,0),(60,-8+i*3.2,0),(60,-4.8+i*3.2,0),(-60,-4.8+i*3.2,0)],[(0,1,2,3)],g if i%2 else g2)
    br=mat('f4f4f0',.8);caixa(0,10,0,60,.14,.006,br);caixa(0,22,0,60,.16,.006,br)
    for a in(-3.6,3.6):tubo([(a,21.9,0),(a,21.9,2.5)],.07,br)
    tubo([(-3.6,21.9,2.5),(3.6,21.9,2.5)],.07,br);rede=mat('dfe6ea',.9)
    for i in range(25):tubo([(-3.6+i*.3,22,2.5),(-3.6+i*.3,23.6,0)],.010,rede)
    for i in range(9):tubo([(-3.6,22+i*.2,2.5-i*.3125),(3.6,22+i*.2,2.5-i*.3125)],.010,rede)
    for i,c in enumerate(['ffc857','1f4e9e','eef3f5','c43a31']*5):caixa(-38+i*4,27,0,3.9,.2,1.0,mat(c,.5,1.2))
    r=random.Random(2);cs=[mat(c,.9,.10) for c in('e9e4d8','2f6fc4','2f6fc4','eef3f5','173f7d','c98f6a','b8402f','20242e')]
    for f in range(17):
        caixa(0,30+f*.9,1.1+f*.5,90,.9,.1,mat('3a4256',.9))
        for i in range(120):bola(-27+i*.45+r.uniform(-.1,.1),30+f*.9,1.65+f*.5+r.uniform(-.06,.1),.2,r.choice(cs),(1,1,1.5),n=6)
    caixa(0,40,12.2,90,14,.5,mat('141a2a',.8))
    for x in(-11,-4,4,11):
        for a in range(4):bola(x-1.1+a*.75,32.8,11.9,.26,mat('fff6dc',.5,60),n=8)
    sol('dfe9ff',2.2,60,-20);lampada(-6,8,9,'e6efff',2500,1)
def padeira():  # forno de lenha
    camara(1.45,1.3);mundo('3a2a20','3a2a20',.25);cal=mat('e2cfae',.95,varia=.35,ruido=2.5,relevo=.03,c2='a98660');tj=mat('b4623c',.9,varia=.6,ruido=12,relevo=.01,c2='7c3c26')
    caixa(0,3.35,0,12,.3,5,cal);chao(mat('b08a68',.9,tex='lajes',esc=.5));x=-.95;y=3.18
    arco(x,y-.03,1.35,.62,.45,tj);semicirculo(x,y-.01,1.35,.62,.42,mat('1d0d07',.95));caixa(x,y-.12,.78,2.0,.5,.14,mat('a39c90',.85,tex='pedra',esc=.8),ch=.02)
    r=random.Random(4)
    for i in range(34):
        a=r.uniform(-.48,.48);h=(.62-abs(a)*.75)*r.uniform(.5,1.15);q=r.choice([('ff3000',1.1),('ff6206',1.5),('ff9a14',2.1)]);torno([(.055*r.uniform(.7,1.3),0),(.075,h*.25),(.04,h*.65),(.004,h)],mat(q[0],.5,q[1]),(x+a,y-.04-r.uniform(0,.05),.93),(0,r.uniform(-.2,.2),0),10)
    for a in(-.35,-.05,.25):torno([(.05,-.3),(.05,.3)],mat('3a2014',.9),(x+a,y-.1,.98),(0,pi/2,.3*a),10)
    lampada(x,y-.45,1.35,'ff7a26',85,.25);lampada(2.2,1.2,2.9,'ffc88a',95,.3);painel(-2,-2,3,'ffe0b8',60,2,(.9,0,-.5))
    md=mat('a87444',.7,tex='tabuas',esc=.9)
    for z in(1.0,1.62,2.24):
        caixa(1.75,3.0,z,2.1,.5,.06,md,ch=.01)
        for i in range(5):pao(.92+i*.41,2.95,z+.06,.17+r.uniform(0,.03),sem=i+int(z*9))
    for i in range(5):torno([(.085,-.55),(.085,.55)],mat('6b4528',.9,varia=.5,ruido=9),(-2.6+(i%3)*.19+(i//3)*.1,2.9,.1+(i//3)*.17),(pi/2,0,0),12)
    torno([(.2,0),(.26,.3),(.22,.42),(.24,.46)],mat('c9a46a',.95,tex='linho',esc=3),(2.55,2.3,0),(0,0,0))
def rua_de_pedra(y,x,m,tel,ac,r):
    casa(x,y,3.2,4.2,r.uniform(2.9,3.8),m,tel,0,2,2,ac,'5a4636',ao_lado=False,porta='5b3a22',telh=1.1)
def caretos():  # aldeia de Podence ao anoitecer, com a fogueira do Entrudo
    camara(1.5,1.55,4,36);mundo('3a4f9a','ff9a62',1.5,.7,'7a5f90',3,2,.33);r=random.Random(5);x=mat('a89884',.95,tex='xisto',esc=.45);ard=mat('4a4e58',.8,tex='lajes',esc=.8)
    chao(mat('8d7a66',.95,tex='calcada',esc=.5))
    for i in range(4):rua_de_pedra(4.5+i*4.7,-3.5-i*.1,x,ard,.4,r);rua_de_pedra(5.5+i*4.7,3.6+i*.05,x,ard,.4,r)
    casa(.4,26,5,4,4.2,mat('b5a894',.95,tex='xisto',esc=.45),ard,0,2,3,.8,'5a4636',porta='5b3a22');caixa(-2.6,29,0,2.1,2.1,8.2,mat('c8bba4',.95,tex='pedra',esc=.4));telhado(-2.6,29,8.2,2.4,2.4,1.6,ard)
    a,b=1.45,4.4
    for i in range(9):
        t=i*2*pi/9;tubo([(a+.5*math.cos(t),b+.5*math.sin(t),0),(a+.06*math.cos(t),b+.06*math.sin(t),.95)],.05,mat('3a2216',.9))
    for i in range(60):
        q=abs(r.gauss(0,.2));t=r.uniform(0,2*pi);h=max(.15,1.5*(1-q*1.7))*r.uniform(.5,1);c=r.choice([('ff3000',1.1),('ff6206',1.5),('ff9a14',2.1)]);torno([(.07,0),(.10,h*.25),(.05,h*.65),(.004,h)],mat(c[0],.5,c[1]),(a+q*math.cos(t),b+q*math.sin(t),.1),(r.uniform(-.15,.15),r.uniform(-.15,.15),0),8)
    for i in range(70):bola(a+r.gauss(0,.5),b+r.gauss(0,.4),r.uniform(1.3,3.4),.009,mat('ff8a20',.5,5),n=5)
    lampada(a,b-.3,1.1,'ff7420',650,.35);sol('b8b0ff',1.5,40,-30)
def raio(p,q,r,m,prof=0):
    pts=[p];n=11
    for i in range(1,n):pts.append(tuple(p[k]+(q[k]-p[k])*i/n+(r.uniform(-1,1)*(1.5 if k==0 else .4) if k!=1 else 0) for k in range(3)))
    pts.append(q);tubo(pts,.17 if prof==0 else .07,m)
    if prof<1:
        for i in(3,5,7):s=pts[i];raio(s,(s[0]+r.choice([-1,1])*r.uniform(3,6),s[1],s[2]-r.uniform(4,7)),r,m,prof+1)
def adamastor():  # cabo das Tormentas
    camara(1.9,1.6,4.5,38,.05);mundo('2a3a50','8fb0b8',1.15,.9,'1a2434',2.6,4,.35,.42);mar('12424a',.34,3,c2='3c7a78',rug=.18);p=mat('3b4044',.9,varia=.6,ruido=.9,relevo=.3,c2='1f2428')
    for x,y,rr,e,s in((-9.5,20,5.4,(1,1,1.6),1),(-24,38,8,(1.2,1,1.5),2),(10,24,4.6,(1,1,1.25),3),(25,40,8,(1.3,1,1.25),4),(-4.6,13,1.2,(1.3,1,.8),5),(5.2,12,1.0,(1.2,1,.9),6)):penedo(x,y,0,rr,p,s,e,.5)
    es=mat('e8f2f2',.9);r=random.Random(3)
    for x,y,w in((-4.6,12,1.5),(5.2,11.2,1.3),(-9,15.2,4.5),(9.5,19.6,4)):
        for i in range(420):h=abs(r.gauss(0,1));bola(x+r.gauss(0,w*.45)*(1+.2*h),y+r.gauss(0,.3),.1+h*.55,r.uniform(.015,.07)*(1.3-.3*min(h,3)),es,n=5)
    m=mat('dfeaff',.5,45);raio((11,60,26),(13.5,60,0),random.Random(8),m);raio((-15,70,28),(-12,70,0),random.Random(12),m);lampada(6,50,14,'a8c8ff',60000,2);sol('b8d0e8',2.6,35,-50)
def mister():  # balneário
    camara(1.45,1.35);mundo('404a58','404a58',.5);chao(mat('7f8b94',.35,tex='lisa',esc=.6));caixa(0,3.6,0,14,.2,5,mat('dfe8ea',.5));caixa(0,3.47,0,14,.06,1.0,mat('ffffff',.25,tex='azulejo_a',esc=.9))
    az=mat('27518f',.5);esc=mat('1a3763',.6);w=1.02;r=random.Random(1)
    for i in range(-4,5):
        x=i*w;caixa(x-w/2,3.2,.45,.05,.62,2.15,az,ch=.008);caixa(x,3.44,.45,w,.05,2.15,esc);caixa(x,3.2,2.55,w,.62,.06,az,ch=.008);caixa(x,3.2,2.12,w,.5,.04,az)
        t=mat('f2f4f2',.85,varia=.15,ruido=5);a=mat('2f6fc4',.85);tubo([(x-.02,3.1,2.06),(x,3.1,1.99),(x+.22,3.1,1.90)],.012,mat('888888',.4,metal=1));tubo([(x,3.1,1.99),(x-.22,3.1,1.90)],.012,mat('888888',.4,metal=1))
        for k in range(6):caixa(x,3.08,1.22+k*.113,.46+.01*(k%2),.10,.113,a if k%2 else t,ch=.006)  # camisola às riscas
        for s in(-1,1):o=caixa(x+s*.27,3.08,1.56,.17,.09,.30,a,ch=.02);o.rotation_euler.y=-s*.45
        for s in(-.14,.12):o=caixa(x+s,2.98,.62,.10,.30,.10,mat(r.choice(['f0f0ec','1c1f26','e3a51f','c43a31']),.5),ch=.04)
        if r.random()<.6:bola(x+r.uniform(-.2,.2),3.15,2.72,.11,mat('f4f4ee',.5))
    caixa(0,2.85,.50,12,.5,.07,mat('c48d55',.5,tex='madeira',esc=.9),ch=.01)
    for i in range(-5,6):caixa(i*1.02+.5,2.85,0,.05,.4,.5,mat('9aa4ab',.3,metal=.9))
    for x in(-2.4,0,2.4):caixa(x,2.4,3.2,1.7,.18,.05,mat('f2f8ff',.5,7))
    painel(0,1.5,3.6,'eaf3ff',170,3,(0,0,0));painel(-2.5,-1,3,'fff0dc',80,2,(.9,0,-.6))
def viriato():  # castro lusitano nos montes Hermínios
    camara(1.7,1.55,4.2,36);mundo('5f97cf','e9dcc0',1,.75,'fffaf0',2.4,7,.3);h=fbm(220,3,6,9);erva=mat('7d8a48',.95,varia=.8,ruido=1.4,relevo=.05,c2='a8924e')
    terreno(-40,40,-6,70,lambda X,Y:(h-.5)*3*np.clip(Y/25,0,1)+np.maximum(Y-12,0)*.045,erva)
    f=fbm(220,4,6,21);terreno(-170,170,80,260,lambda X,Y:f*85*np.exp(-((Y-180)/60)**2)-8,mat('6d83a0',.95,varia=.5,ruido=.05,c2='8b9db4'))
    p=mat('c2b6a4',.95,tex='pedra',esc=.55);col=mat('a5803f',.98,varia=.8,ruido=7,relevo=.06,c2='6d5226')
    for x,y,e in((-2.7,6.5,1),(2.9,8.5,1.1),(-5.4,13,1.2),(.3,17,1.1),(6.3,15,1.2),(-9,20,1.2),(10.5,22,1.2)):
        z=max(0,y-12)*.045;torno([(1.45*e,-.5),(1.45*e,1.75*e)],p,(x,y,z));torno([(1.8*e,1.6*e),(1.72*e,1.75*e),(.9*e,2.75*e),(.06,3.55*e)],col,(x,y,z));caixa(x-.1,y-1.42*e,z,.72,.2,1.35,mat('2b1d12',.95));caixa(x-.1,y-1.46*e,z+1.35,1.05,.2,.16,mat('a89c8a',.9,tex='pedra',esc=.8))
    for x,y,r_,s in((-3.9,4.0,.8,1),(4.0,4.8,.95,2),(1.1,11,.7,3),(-7,10,1.3,4),(8,10.5,1.4,5)):penedo(x,y,.1,r_,mat('9c978c',.95,varia=.5,ruido=4,relevo=.06,c2='6f6c60'),s,(1.2,1,.85),.3)
    for i in range(9):tubo([(-2.1+i*.55+.05*(i%2),12.5,0),(-2.1+i*.55,12.5,1.45+.12*(i%3))],.07,mat('6a4a2c',.9))
    sol('ffdca0',4.6,26,-60)
def galo():  # eido minhoto, com o espigueiro
    camara(1.35,1.15,4.6,32);mundo('3f8fd8','d5ebf5',1.1,.8,'ffffff',2.5,3,.32);chao(mat('c9ad84',.95,varia=.45,ruido=2,relevo=.03,c2='a58a5e'))
    gr=mat('cbc3b4',.9,tex='pedra',esc=.7);md=mat('8a5630',.75)
    x0,y0=-1.2,7
    for a in(-1.5,0,1.5):
        for b in(-.45,.45):torno([(.16,0),(.11,.85)],gr,(x0+a,y0+b,0),n=12);torno([(.34,0),(.34,.1)],gr,(x0+a,y0+b,.85),n=20)
    caixa(x0,y0,.95,4.0,1.25,.18,gr,ch=.02)
    for i in range(27):caixa(x0-1.85+i*.142,y0-.52,1.13,.085,.06,1.15,md)
    for a in(-1.92,-.64,.64,1.92):caixa(x0+a,y0-.53,1.13,.15,.1,1.2,gr)
    caixa(x0,y0,1.13,3.7,.9,1.1,mat('4a2c18',.9));caixa(x0,y0,2.28,4.1,1.3,.12,gr,ch=.02);telhado(x0,y0,2.4,4.3,1.5,.62,mat(**TELHA))
    for a in(-2.05,2.05):caixa(x0+a,y0,3.0,.08,.1,.5,gr);caixa(x0+a,y0,3.25,.08,.32,.09,gr)
    casa(5.4,12,6,5,4.0,mat('f3efe4',.95,varia=.2,ruido=1,c2='d9d0bc'),None,-.25,2,3,0,'b9b0a0',telh=1.2,porta='2f6b45');vd=mat('4f8a34',.9,varia=.8,ruido=5,relevo=.1,c2='2c5a22')
    r=random.Random(7)
    for i in range(70):penedo(r.uniform(-14,14),r.uniform(15,19),r.uniform(.2,1.9),r.uniform(.6,1.1),vd,i%9,(1,1,1),.4)
    f=fbm(160,3,5,4);terreno(-90,90,40,140,lambda X,Y:f*26*np.exp(-((Y-90)/32)**2),mat('6fa35c',.95,varia=.6,ruido=.12,c2='3f7a4c'),160)
    for i in range(16):caixa(-7+i*.9,10.2,0,.82,.3,.75+.07*(i%3),gr,ch=.03)
    for i in range(14):torno([(.02,0),(.035,.05),(.02,.09)],mat('e9b440',.7),(r.uniform(-1.8,1.8),r.uniform(.2,2.2),0),(pi/2,0,r.uniform(0,6)),8)  # milho espalhado
    sol('fff0d0',4.6,45,-45)
def guitarra(x,y,z,e=1,rot=0):
    V=[];n=40
    for t in range(n):
        a=2*pi*t/n;r=.20+.022*math.cos(a)-.05*max(0,math.sin(a))**6;V.append((r*math.cos(a),0,r*math.sin(a)*1.12))
    V+=[(v[0]*.96,.09,v[2]*.96) for v in V];F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)];P=[malha(V,F,mat('c8823a',.28,varia=.3,ruido=5,c2='e0a95c'))]
    P+=[torno([(.055,0),(.055,.006)],mat('1a0e08',.9),(0,-.002,.03),(pi/2,0,0)),caixa(0,-.02,.15,.05,.03,.52,mat('2a160c',.5)),torno([(.075,0),(.075,.02)],mat('d8c08a',.3,metal=.6),(0,-.01,.72),(pi/2,0,0),esc=(1,.8,1)),caixa(0,-.015,-.12,.13,.02,.014,mat('efe6d0',.5))]
    pai=bpy.data.objects.new('g',None);bpy.context.collection.objects.link(pai)
    for o in P:o.parent=pai
    pai.location=(x,y,z);pai.scale=(e,e,e);pai.rotation_euler=(0,rot,0)
def fadista():  # casa de fados
    camara(1.45,1.35);mundo('2a1a18','2a1a18',.3);chao(mat('6b4228',.5,tex='tabuas',esc=.5));caixa(0,3.5,0,14,.2,5,mat('c98a4e',.95,varia=.45,ruido=1.6,relevo=.03,c2='9a5c34'));caixa(0,3.37,0,14,.08,1.12,mat('ffffff',.2,tex='azulejo_b',esc=1.1));caixa(0,3.34,1.12,14,.14,.06,mat('5a3018',.5),ch=.01)
    guitarra(-1.35,3.3,1.72,1.15,.12);guitarra(1.45,3.3,1.72,1.15,-.12);guitarra(3.3,3.3,1.8,1.15,.1)
    for x in(-.68,.72):  # candeeiros de parede
        torno([(.05,0),(.05,.05)],mat('b08a3c',.3,metal=1),(x,3.3,2.05),(pi/2,0,0));torno([(.10,0),(.07,.2)],mat('ffb050',.6,2.2),(x,3.15,2.08));lampada(x,2.95,2.2,'ffa850',38,.1)
    vel=mat('8e1a22',.95,varia=.4,ruido=3)
    for s in(-1,1):
        for i in range(9):torno([(.13,0),(.11,4)],vel,(s*(2.25+i*.17) if s>0 else -2.35-i*.17,2.7+.05*(i%2),0),n=14)
    for x,y in((-1.75,1.7),(1.85,1.9)):
        torno([(.52,0),(.50,.78),(.5,.8)],mat('7c1620',.9),(x,y,0));torno([(.51,.80),(.52,.81)],mat('f0e6d6',.9),(x,y,0));torno([(.03,.81),(.03,1.0)],mat('f4ead0',.6),(x,y,0),n=12);torno([(.012,1.01),(.022,1.04),(.003,1.10)],mat('ffb040',.5,9),(x,y,0),n=10);lampada(x,y-.08,1.12,'ff9a3c',16,.04)
        torno([(.03,.81),(.006,.82),(.006,.9),(.045,.94),(.04,1.02)],mat('5c0f1c',.1),(x+.2,y-.1,0),n=16);torno([(.05,.81),(.05,1.0),(.018,1.08),(.018,1.16)],mat('1e3a22',.15),(x-.2,y+.05,0),n=16)
    painel(-2,-2,3.2,'ffcf9a',70,2,(.9,0,-.5))
def rua_lisboa(cores,y0,passo,n,x,andares,r,ac=0):
    for i in range(n):
        for s in(-1,1):casa(s*(x+r.uniform(0,.15)),y0+i*passo+(s>0)*1.3,3.4,passo*.99,r.uniform(5.2,7.2),mat(cores[(i*2+(s>0))%len(cores)],.9,varia=.18,ruido=1.2),None,0,andares,2,ac,ao_lado=False,telh=1.0,porta=r.choice(['2f6b45','7c2a22','2a4a7c']))
def sardinhas():  # Santos Populares em Alfama
    camara(1.6,1.85,4,38);mundo('1a2c6c','5a54a8',1.5);painel(0,-3,4.5,'ffc890',260,3,(1.0,0,0));r=random.Random(11);chao(mat('a09484',.6,tex='calcada',esc=.6));rua_lisboa(['e8c070','d98a78','efe6d4','7fa8c0'],3.6,4.2,6,3.9,3,r,.55)
    casa(0,30,6,4,8,mat('efe6d4',.9),None,0,3,3,.6);cs=['e8362e','ffc21e','2f8fe0','38b55a','f06aa8','ff7e1e','f6f0e0'];ba=random.Random(3)
    for k,y in enumerate((2.6,4.2,6.0,8.2,11,14.5,19)):
        z=3.05+k*.22;pts=[(-2.5+5*i/24,y,z+.55*((i/12-1)**2)+.05*(k%2)) for i in range(25)];tubo(pts,.008,mat('40382e',.9))
        for i in range(24):
            a,b=pts[i],pts[i+1];c=cs[(i+k)%7];malha([(a[0]+.01,y,a[2]),(b[0]-.01,y,b[2]),((a[0]+b[0])/2,y+.03,(a[2]+b[2])/2-.27)],[(0,1,2)],mat(c,.9,.55))
        for i in(3,8,13,18,22):
            a=pts[i];c=cs[(i*3+k)%6];torno([(.05,-.16),(.13,-.11),(.15,0),(.13,.11),(.05,.16)],mat(c,.8,1.4),(a[0],y-.05,a[2]-.38),n=14);torno([(.055,-.18),(.055,-.15)],mat('f6f0e0',.9,1),(a[0],y-.05,a[2]-.38),n=12)
        lampada(0,y-.3,z-.2,'ffb870',75,.4)
    for x,y in((-1.9,3.4),(1.95,4.4),(-1.9,6.5)):  # manjericos à porta
        torno([(.11,0),(.15,.24)],mat('b8603a',.9),(x,y,0),n=18);penedo(x,y,.42,.24,mat('4c9a3a',.9,varia=.7,ruido=25,relevo=.03),3,(1,1,.95),.12);tubo([(x,y,.6),(x+.05,y,.95)],.008,mat('e8d8b0',.9));caixa(x+.05,y,.85,.16,.01,.11,mat('ffe06a',.9,.5))
def eletrico():  # rua de Lisboa a subir
    camara(1.8,1.55,7,26,.10);mundo('4a9be0','dceef8',1.7,.6,'ffffff',2.2,5,.35);r=random.Random(6);chao(mat('a8a096',.75,tex='calcada',esc=.45));rua_lisboa(['f0c24e','e58e7c','f5ecd8','8fc0b0','efa85a','f2dcb8'],2.2,4.4,9,5.0,3,r)
    for x in(-1.1,-.1,.9,1.9):caixa(x-.4,20,.0,.07,60,.012,mat('5a5a5c',.3,metal=.9))
    for s in(-1,1):caixa(s*2.9,20,0,.9,60,.13,mat('d8d0c2',.9,tex='lisa',esc=.5))
    casa(0,62,16,5,7,mat('f5ecd8',.9),None,0,2,7);torno([(1.2,0),(1.2,15),(1.35,15.2),(1.1,16.4),(.5,17.4),(.05,18)],mat('f7f2e6',.8),(3.2,50,0))
    for y in(4,9,15):tubo([(-3.3,y,4.6),(3.3,y,4.6)],.012,mat('2a2a2e',.6))
    tubo([(.2,-4,4.45),(.2,45,4.45)],.012,mat('2a2a2e',.6))
    for x,y,c in((-3.15,5,'e8362e'),(3.2,7.5,'f06aa8'),(-3.2,10,'ffc21e')):  # roupa a secar e vasos
        for i in range(4):caixa(x,y+i*.42,3.0,.03,.34,.5,mat(['f6f4ee',c,'7fb0dc','f6f4ee'][i],.9))
    sol('fff0cc',5,58,-18)
def caravela():  # mar alto ao nascer do sol
    camara(1.9,1.15,6,26,.05);mundo('2f74b8','ffc07a',1.1,.85,'ffe2c4',2.4,9,.26,.48);mar('0e6a78',.20,5,c2='1d8f92');bola(-21,150,13,5,mat('ffc060',.5,5));sol('ffcf90',3.4,20,-45);lampada(-6,60,5,'ffb060',20000,3)
    for x,y,e in((7.5,62,.9),):  # outra nau, ao longe
        barco(x,y,-.4,7*e,mat('4a3222',.8),mat('6a4a30',.8),.3,.3,.3)
        for a,h in((-1.5,5.2),(1.2,6.0)):tubo([(x+a,y,0),(x+a,y,h+.6)],.08,mat('4a3222',.8));malha([(x+a-1.3,y-.2,h),(x+a+1.3,y-.2,h),(x+a+1.5,y-.7,1.6),(x+a-1.5,y-.7,1.6)],[(0,1,2,3)],mat('fff4e0',.9,.3))
    gaivotas([(-2.3,14,4.4,.5),(-3.4,17,5.0,.45),(3.2,16,4.9,.5),(2.4,20,5.9,.45)])
def gaivotas(l_):
    b=mat('f7f9fa',.8,.25)
    for x,y,z,e in l_:bola(x,y,z,.11*e*2,b,(.8,2.2,.8),n=8);tubo([(x-.9*e,y,z+.12*e),(x-.45*e,y,z+.34*e),(x,y,z),(x+.45*e,y,z+.34*e),(x+.9*e,y,z+.12*e)],.05*e,b)
def sebastiao():  # areal no nevoeiro, com as lanças e os pendões da batalha
    camara(1.5,1.5,4,36);mundo('8fa6b8','f2e2cc',1,.4,'ffffff',2,2,.3);h=fbm(220,4,5,5);terreno(-40,40,-5,70,lambda X,Y:(h-.5)*1.7*np.clip(Y/8,0,1),mat('c9b48e',.95,varia=.4,ruido=3,relevo=.05,c2='a8936c'));r=random.Random(9);md=mat('4a3a2c',.9)
    for i,(x,y) in enumerate([(-1.9,3.2),(1.75,3.8),(-2.6,5.5),(2.9,6),(-1.0,8),(1.3,9.5),(-4.2,8.5),(4.6,10),(-2.6,13),(2.8,14),(-5,4.6),(5,5)]):
        t=r.uniform(-.16,.16);H=r.uniform(2.9,3.7);tubo([(x,y,-.2),(x+t*H,y,H)],.028,md);torno([(.045,0),(.05,.06),(.003,.3)],mat('b8c0c6',.3,metal=1),(x+t*H,y,H),n=8);c=['a8262a','efe4cc','1f4e9e','d39a2a'][i%4];n=14;w=.95;V=[];s=1 if x<0 else -1
        for a in range(n):
            u=a/(n-1)
            for q in(0,1):V.append((x+t*(H-.1)+s*u*w,y+.10*math.sin(u*7+i),H-.12-q*.62*(1-u*.55)-.10*u+.04*math.sin(u*6+i)))
        malha(V,[(2*a,2*a+1,2*a+3,2*a+2) for a in range(n-1)],mat(c,.9,varia=.2,ruido=6),True)
    penedo(-7,24,0,3,mat('8a8478',.95,tex='pedra',esc=.3),2,(1,1,1.3));caixa(6.5,26,0,4,4,8,mat('9a9082',.95,tex='pedra',esc=.3))
    for i in range(4):caixa(5+i*1.05,24.1,8,.6,.4,.8,mat('9a9082',.95,tex='pedra',esc=.3))
    sol('ffe2b8',2.4,18,-60)
def zepovinho():  # taberna
    camara(1.45,1.35);mundo('50402e','50402e',.35);chao(mat('a8845e',.9,tex='lajes',esc=.5));caixa(0,3.7,0,14,.2,5,mat('ece0c6',.95,varia=.3,ruido=1.8,relevo=.04,c2='c4a878'))
    for x,z in((-2.65,.62),(-1.42,.62),(1.42,.62),(2.65,.62),(-2.03,1.72),(2.03,1.72),(3.9,.62),(-3.9,.62),(-3.27,1.72),(3.27,1.72)):
        pipa(x,3.0,z,.58,1.1);torno([(.03,0),(.03,.12)],mat('c49a5a',.6),(x,2.42,z-.28),(pi/2,0,0),10)
    caixa(0,3.45,2.35,9,.4,.06,mat('7a4a28',.7,tex='tabuas',esc=.9),ch=.01);r=random.Random(3)
    for i in range(22):
        x=-4+i*.37+r.uniform(-.05,.05)
        if r.random()<.55:torno([(.055,0),(.06,.2),(.02,.3),(.02,.38)],mat(r.choice(['1e4a2a','3a2412','244a5a']),.12),(x,3.4,2.41),n=14)
        else:torno([(.06,0),(.11,.1),(.10,.19),(.05,.26),(.065,.32)],mat(r.choice(['b5602e','c97a42','e8dcc4']),.6),(x,3.4,2.41),n=16)
    semicirculo(0,3.58,1.6,.55,.9,mat('5a3a22',.8,tex='tabuas',esc=.9));arco(0,3.55,1.6,.55,.9,mat('bdb2a0',.9,tex='pedra',esc=.8),11,.15,.1)
    for x in(-.95,.98):
        for i in range(9):bola(x+.05*(-1)**i,3.5,2.28-i*.085,.05,mat('f2e8d8',.6),(1,1,.9),n=8)  # réstias de alhos
    lampada(-1.2,1.6,2.9,'ffc27a',130,.15);lampada(1.6,1.4,2.8,'ffb868',60,.15);painel(-3,-2,3,'fff0d4',260,2,(.9,0,-.7))
def forcados():  # praça de touros
    camara(1.6,1.6,4.2,37,.2);mundo('3b8ede','cfe8f6',1.1,.6,'ffffff',2.4,6,.35);chao(mat('dcb277',.95,varia=.4,ruido=1.5,relevo=.03,c2='c0935a'));R=15;cy=-4.5;r=random.Random(5)
    ver=mat('b02a22',.6,varia=.25,ruido=3);br=mat('f4efe2',.7);tij=mat('c4603c',.9,varia=.35,ruido=2,c2='9a4428');cl=mat('efe2c8',.9);esc=mat('2a1a18',.9);pel=mat('c98f6a',.9,.06);ps=[mat(c,.9,.06) for c in('f2ece0','d84a3a','ffc857','2f6fc4','3f8f78','e8a0a0','40302a','c98f6a')]
    def em(a,d,z,lx,ly,lz,m):caixa(math.sin(a)*d,cy+math.cos(a)*d,z,lx,ly,lz,m,-a)
    N=34
    for i in range(-N,N+1):
        a=i*.05;em(a,R,0,R*.05+.02,.12,1.35,ver);em(a,R-.07,.32,R*.05+.02,.05,.10,br);em(a,R-.02,1.35,R*.05+.04,.2,.07,br)
        if i%3==0:em(a,R-.07,0,.12,.1,1.35,ver)
        for f in range(7):
            d=R+2+f*.75;em(a,d,1.5+f*.42,d*.05+.03,.75,.1,mat('b8a68c',.9))
            for k in range(2):
                if r.random()<.9:q=a+(k-.5)*.025+r.uniform(-.004,.004);X,Y=math.sin(q)*d,cy+math.cos(q)*d;bola(X,Y,1.8+f*.42,.15,r.choice(ps),(1.15,.8,1.5),n=6);bola(X,Y,2.10+f*.42,.085,pel,n=6)
    D=R+8
    for i in range(-11,12):
        a=i*.14;w=D*.14;em(a,D,4.4,w+.1,.5,3.6,tij);em(a,D-.1,7.9,w+.15,.9,.25,cl);em(a+.07,D-.3,4.4,.34,.4,3.5,cl)
        x,y=math.sin(a)*(D-.27),cy+math.cos(a)*(D-.27);o=semicirculo(0,0,1.5,.95,1.5,esc);o.location=(x,y,4.9);o.rotation_euler.z=-a
        for t in range(11):
            u=pi*(t+.5)/11;b=caixa(0,0,0,.3,.12,.24,cl);c=math.cos(u)*1.05;b.location=(x+c*math.cos(-a),y+c*math.sin(-a),6.4+math.sin(u)*1.05);b.rotation_euler=(0,pi/2-u,-a)
    sol('fff0cc',4.6,48,-40)
def varina():  # cais da Ribeira
    camara(1.7,1.6,4.2,35);mundo('3a92dc','d8eef8',1.1,.7,'ffffff',2.3,8,.33);malha([(-30,-6,0),(30,-6,0),(30,4.6,0),(-30,4.6,0)],[(0,1,2,3)],mat('b8b0a2',.8,tex='lajes',esc=.45));caixa(0,4.5,0,60,.4,.10,mat('d6cebf',.9,tex='pedra',esc=.6))
    bpy.ops.object.select_all(action='DESELECT');a=malha([(-500,4.7,-.7),(500,4.7,-.7),(500,900,-.7),(-500,900,-.7)],[(0,1,2,3)],mat('1f7f96',.12,relevo=.10,ruido=1.3,varia=.5,c2='49a8b2'));r=random.Random(8)
    for x,y,c,c2,ro in((-2.5,7.0,'d8402e','f4efe2',.25),(2.7,8.2,'2b78c4','ffc857',-.3),(-.1,11.5,'2f9a62','f4efe2',.1),(-6.3,11,'ffc23a','2b5ea8',.2),(6.8,12.5,'e8e2d2','c43a31',-.15)):
        barco(x,y,-.85,4.4,mat(c,.45),mat(c2,.5),ro,.36,.52);tubo([(x+.2,y,-.6),(x+.25,y,3.4)],.045,mat('a8743e',.7));tubo([(x+.22,y,.9),(x+1.9*math.cos(ro),y+1.9*math.sin(ro),1.3)],.03,mat('a8743e',.7))
        bola(x+.9,y,1.05,.13,mat('efe6d0',.9),(7,1,1),ro)
    cs=['f5ecd8','f0c24e','e58e7c','f2dcb8','efa85a','ffffff','d9a0a0'];f=0
    for i in range(190):  # a colina com o casario
        x=r.uniform(-48,48);y=r.uniform(62,92);z=(y-62)*.42*(.75+.35*math.sin(x*.09+1));w=r.uniform(3,5.2);h=r.uniform(3,5.5);caixa(x,y,z-3,w,4,h+3,mat(r.choice(cs),.9));telhado(x,y,z+h,w+.3,4.4,1.3,mat(**TELHA))
        for k in range(3):caixa(x-w*.3+k*w*.3,y-2.02,z+h*.45,.5,.06,1.1,mat('3a4a58',.3))
    terreno(-120,120,58,130,lambda X,Y:np.clip(Y-62,0,32)*.42*(.75+.35*np.sin(X*.09+1))-.4,mat('5f8a4a',.95),100)
    for x,y,n_ in((-1.85,2.6,3),(1.9,2.9,2),(-3.1,3.2,2),(3.2,2.3,3)):  # caixas de sardinha
        for k in range(n_):
            caixa(x,y,k*.24,.95,.6,.05,mat('c89a5e',.8,tex='tabuas',esc=1.2))
            for s in(-1,1):caixa(x,y+s*.29,k*.24,.95,.03,.22,mat('c89a5e',.8,tex='tabuas',esc=1.2));caixa(x+s*.46,y,k*.24,.03,.6,.22,mat('c89a5e',.8,tex='tabuas',esc=1.2))
        for i in range(34):o=bola(x+r.uniform(-.36,.36),y+r.uniform(-.2,.2),n_*.24-.05+r.uniform(0,.06),.035,mat('9fb4c0',.2,metal=.8),(3.6,1,1),r.uniform(-.5,.5),8)
    gaivotas([(-2.2,9,3.5,.4),(2.0,12,4.3,.42),(3.5,10,3.7,.35)]);sol('fff0d0',4.4,46,-40)
def ovelha(x,y,z,rot=0,e=1,sem=0):
    la=mat('f3ece0',.98,varia=.35,ruido=14,relevo=.04,c2='cbbfa8');pr=mat('3a2e28',.9);c,s=math.cos(rot),math.sin(rot);P=lambda a,b,h:(x+(a*c-b*s)*e,y+(a*s+b*c)*e,z+h*e);o=penedo(*P(0,0,.62),.42*e,la,sem,(1.35,.85,.85),.14);o.rotation_euler.z=rot;penedo(*P(.52,0,.88),.17*e,la,sem+1,(1,1,1),.12);o=bola(*P(.68,0,.82),.12*e,pr,(1.5,.85,.95),rot)
    for a in(-.34,.34):
        for b in(-.15,.15):q=P(a,b,0);tubo([q,(q[0],q[1],q[2]+.4*e)],.04*e,pr)
    for b in(-.15,.15):bola(*P(.56,b,.90),.06*e,pr,(.6,1.3,.6),rot,8)
def queijo():  # pasto na Serra da Estrela
    camara(1.45,1.15,4.6,33);mundo('3d8fdc','d4ebf6',1.1,.8,'ffffff',2.3,11,.32);h=fbm(220,3,6,14);al=lambda X,Y:(h-.5)*2.4*np.clip((Y-1.5)/12,0,1)+np.maximum(Y-5,0)*.06
    terreno(-45,45,-6,60,al,mat('6fa044',.95,varia=.75,ruido=1.8,relevo=.06,c2='8fae4c'));f=fbm(240,4,7,33);k=mat('8a93a0',.95,varia=.6,ruido=.09,relevo=1.2,c2='5f7266')
    terreno(-170,170,80,260,lambda X,Y:f*78*np.exp(-((Y-175)/48)**2)-4,k,240);terreno(-170,170,80,260,lambda X,Y:np.where(f*78*np.exp(-((Y-175)/48)**2)>33,f*78*np.exp(-((Y-175)/48)**2)-3.4+np.minimum(1,(f*78*np.exp(-((Y-175)/48)**2)-33)*.1),-20),mat('f6fafc',.8),240)
    z=lambda x,y:float(al(np.full((220,220),x),np.full((220,220),y))[min(219,int((y+6)/66*219)),min(219,int((x+45)/90*219))])
    for i,(x,y,r_) in enumerate([(-1.75,4.6,.4),(1.9,5.4,2.7),(-3.6,7.5,2.9),(.5,9.5,.2),(3.9,8.4,2.5),(-1.6,12,3.0),(5.5,13,.3),(-6.2,11,.2),(2.3,14.5,.1)]):ovelha(x,y,z(x,y),r_,1,i)
    gr=mat('a8a498',.95,varia=.5,ruido=4,relevo=.06,c2='77756a')
    for x,y,r_,s in((-3.3,4.2,.55,1),(3.1,4.0,.6,2),(-5.2,14,1.5,3),(7,16,1.7,4),(.9,18,1.0,5)):penedo(x,y,z(x,y)+.1,r_,gr,s,(1.25,1,.85),.3)
    r=random.Random(2)
    for i in range(90):x,y=r.uniform(-3,3),r.uniform(.4,5);bola(x,y,z(x,y)+.09,.03,mat(r.choice(['fff4f0','ffd84a','c89ae0']),.8,.2),(1,1,.6),n=6)
    sol('fff0cc',4.6,44,-45)
def baleeiro():  # ao largo do Pico, com a baleia
    camara(1.7,1.55,4.5,36,.05);mundo('3f86c8','f6dfc0',1.05,.7,'fff4e6',2.3,13,.3);mar('0c4f72',.20,7,c2='1b7a92')
    f=fbm(240,7,6,3)
    def pico(X,Y):d=np.hypot((X+14)/1.35,Y-190);return 47*np.exp(-d/27)*(1+.16*(f-.5))+6*np.exp(-(d/75)**2)*f-1.2
    terreno(-150,130,90,290,pico,mat('4f7a5c',.95,varia=.8,ruido=.07,c2='5f5f68'),240);r=random.Random(4);nu=mat('ffffff',1,.35)
    for i in range(40):a=r.uniform(-1,1);penedo(-14+a*30,160+r.uniform(-3,3),15+r.uniform(-1.2,1.2)-abs(a)*3,r.uniform(1.4,3.4)*(1.1-abs(a)*.6),nu,i%7,(1.9,1,.55),.3)
    V=[(0,0,-3),(.34,0,-1.2),(.22,0,.1),(.55,0,.45),(1.25,0,.85),(1.85,0,1.25),(2.0,0,1.5),(1.45,0,1.42),(.75,0,1.22),(.18,0,.98),(0,0,.90)];E=V+[(-a,b,c) for a,b,c in V[-2:0:-1]];n=len(E);K=[]
    for s in(-1,1):K+=[(x,s*(.30 if z<-1 else .20 if z<.3 else .10)*(1 if abs(x)<.5 else .5),z) for x,y,z in E]
    o=malha(K,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],mat('24323e',.22,varia=.4,ruido=3,c2='465a66'),True);m=o.modifiers.new('s','REMESH');m.mode='SMOOTH';m.octree_depth=6;m=o.modifiers.new('a','SMOOTH');m.iterations=6;o.location=(3.1,11,1.25);o.scale=(1.05,1,1.05);o.rotation_euler=(-.25,.16,.22)
    es=mat('f2f8fa',.9,.1)
    for i in range(900):a=r.uniform(0,2*pi);d=abs(r.gauss(0,.55));bola(2.85+math.cos(a)*(.4+d),10.7+math.sin(a)*(.3+d*.5),.15+abs(r.gauss(0,.3))*max(0,1-d),r.uniform(.008,.035),es,n=5)
    barco(-3.3,12,-.05,4.6,mat('f4efe2',.5),mat('c43a31',.5),.22,.24,.26);tubo([(-3.3,12,.2),(-3.15,12,3.9)],.04,mat('a8743e',.7));malha([(-3.13,12,3.8),(-3.22,12,.95),(-5.1,11.6,1.0)],[(0,1,2)],mat('fbf4e4',.9,.15));malha([(-3.05,12,3.5),(-3.1,12,.95),(-1.6,12.3,.9)],[(0,1,2)],mat('fbf4e4',.9,.15))
    gaivotas([(-1.9,13,4.6,.4),(1.5,15,5.3,.4),(-5,14,5.2,.4)]);sol('ffdfb0',4,28,-50)

TODOS=[craque,padeira,caretos,adamastor,mister,viriato,galo,fadista,sardinhas,eletrico,caravela,sebastiao,zepovinho,forcados,varina,queijo,baleeiro]
def fotografa(f):
    bpy.ops.wm.read_factory_settings(use_empty=True);_m.clear();f();s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=int(24+24*QUAL);s.cycles.use_denoising=True;s.cycles.max_bounces=5
    s.cycles.sample_clamp_indirect=4;s.render.resolution_x,s.render.resolution_y=L;s.render.resolution_percentage=int(50+50*QUAL);s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=.25;s.render.filepath=os.path.join(SAIDA,f.__name__+'.png');bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    quais=sys.argv[3:]
    for f in TODOS:
        if not quais or f.__name__ in quais:fotografa(f);print('feito',f.__name__,flush=True)
