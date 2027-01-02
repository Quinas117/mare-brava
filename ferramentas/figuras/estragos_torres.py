"""Onde cada torre se parte. Corre dentro de estragos.py.
Ângulos: 0 é o lado do inimigo, 90 é a câmara. Alturas em metros do jogo. A câmara vê de cima, por isso o que mais conta são as cúpulas e as ameias da frente."""
AZUL=(.02,.09,.40);OCRE=(.80,.26,.05)
ARENAS={
    'cais':dict(de='arena.glb',pedra='pedra_lisa',tinta=(.95,.90,.80),cupula='cupula_',parede=1.02,aba=(1.10,2.05),topo=(2.86,.30),
        torre=3.1,zimb=4.72,cubelo=(1.55,3.35,.64),muro=1.25,muro_x=.72),
    'douro':dict(de='arena_douro.glb',pedra='pintada',tinta=(.30,.16,.07),fundo=(.035,.004,.010),cupula='pintada',parede=1.38,aba=None,topo=None,
        torre=2.95,zimb=4.5,cubelo=(1.42,1.55,.40),muro=1.30,muro_x=.72),
    'serra':dict(de='arena_serra.glb',pedra='pedra_lisa',tinta=(.52,.55,.63),cupula='telha_',parede=.98,aba=(1.08,2.25),topo=(2.86,.34),
        torre=2.95,zimb=4.45,cubelo=(1.42,3.0,.62),muro=1.05,muro_x=.72),
    'vulcao':dict(de='arena_vulcao.glb',pedra='pedra_lisa',tinta=(.40,.37,.38),fundo=(.035,.02,.018),brasa='luzquente',cupula='cupula_',parede=1.05,aba=(1.04,2.25),topo=(3.0,.32),
        torre=3.0,zimb=4.6,cubelo=(1.45,3.05,.52),muro=1.15,muro_x=.74),
    'teresa':dict(de='castelo_teresa.glb',pedra='pedra',tinta=(1.2,1.15,1.05),cupula='pintada',
        torre=3.4,zimb=None,cubelo=(1.62,2.62,.56),muro=1.15,muro_x=.55),
}
def cores(t,A,lado):
    c=A['cupula']+lado if A['cupula'].endswith('_') else A['cupula'];eq=AZUL if lado=='a' else OCRE;return [(t.pedra,A['tinta']),(t.pedra,A['tinta']),(c,eq if c!='telha_b' else (.60,.20,.07))]
def guarita(t,A,fase,lado):
    k=dict(tinta=A['tinta'],fundo=A.get('fundo',(.03,.028,.026)))
    if A['aba']:
        r,y=A['aba'];P=lambda az,dy=0.:(r*math.cos(math.radians(az)),y+dy,r*math.sin(math.radians(az)));h,e=A['topo']
        t.no(0,0,62,h,e*(1. if fase==1 else 1.35),11,fora=.10 if fase==1 else -.02,traves=0 if fase==1 else 3,**k)
        t.buraco(P(100),.25,12,**k);t.buraco(P(18),.22,13,**k)
        if fase==2:
            t.no(0,0,128,h-.05,e*.75,14,fora=.10,**k);t.buraco(P(58,-.05),.36,15,**k);t.buraco(P(150),.27,16,**k);t.buraco(P(-35),.25,17,**k)
            t.no(0,0,72,A['parede'],(.42,.46,.40),18,fora=-.04,traves=2,**k)
    else:   # tonel: aduelas rebentadas e tampa metida dentro
        t.no(0,0,66,1.95,.25 if fase==1 else .40,11,fora=.06 if fase==1 else -.05,traves=0,**k);t.buraco((.28,2.42,.34),.24 if fase==1 else .40,12,traves=0 if fase==1 else 3,**k)
        if fase==2:t.no(0,0,92,1.25,(.34,.42,.34),18,fora=-.05,traves=2,**k);t.no(0,0,12,1.75,.27,14,fora=.02,**k)
    t.fazer();y=A['parede']
    for az,dy,l,rumo in((96,.52,.95,-95),(28,.50,.75,-80)) if fase==1 else ((110,.5,1.0,-95),(28,.5,.95,-80),(52,-.05,.55,-60),(95,-.15,.6,-120),(160,.4,.8,-90),(75,.3,.5,70)):t.racha(0,0,az,y+dy,l,rumo,.066 if fase==1 else .078)
    c=cores(t,A,lado);t.entulho(0,0,15,125,1.22,1.5,7,c);fase==2 and t.entulho(0,0,10,130,1.18,1.62,20,c,(.08,.22))
def castelo(t,A,fase,lado):
    k=dict(tinta=A['tinta'],fundo=A.get('fundo',(.03,.028,.026)));a,yc,rc=A['cubelo']
    if A['zimb']:t.no(0,0,70,A['zimb'],.40 if fase==1 else .54,21,fora=.10 if fase==1 else -.02,traves=0 if fase==1 else 3,**k)
    t.no(a,a,70,yc,rc*(.52 if fase==1 else .85),22,de=1.2,fora=.06 if fase==1 else -.05,traves=0 if fase==1 else 2,**k)
    m=A['muro_x'];zm=t.bvh.ray_cast(V((-.5,A['muro'],5)),V((0,0,-1)),5)[0].z;ym=t.bvh.ray_cast(V((-.45,3.,zm-.10)),V((0,-1,0)),3)[0].y
    t.buraco((-.45,ym,zm-.08),.24,23,**k)
    if fase==2:
        t.buraco((m-.1,A['muro']+.05,zm-.02),(.40,.46,.38),24,traves=2,**k);t.buraco((.25,ym,zm-.08),.27,25,**k);t.no(a,-a,40,yc,rc*.5,26,de=1.2,fora=.06,**k);t.no(0,0,42,A['torre'],.34,27,de=1.45,fora=0,**k)
        if A['zimb']:t.no(0,0,128,A['zimb']-.15,.30,28,fora=.08,**k)
    t.fazer();y=A['muro'];R_=[(0,0,80,A['torre']+.35,.8,-95),(a,a,80,y+.9,1.,-90),(0,0,112,y+.55,.9,-80)]
    if fase==2:R_+=[(0,0,55,A['torre']+.4,.9,-85),(0,0,105,A['torre']+.2,.7,-100),(a,a,20,y+.7,.9,-95),(0,0,70,y-.05,.6,-120),(-a,a,80,y+.9,.9,-90),(0,0,12,y+.6,.8,-95),(a,-a,30,y+.9,.9,-90)]
    for x,z,az,h,l,rumo in R_:t.racha(x,z,az,h,l,rumo,.070 if fase==1 else .085,de=1.2 if x else(1.5 if h>2 else 3.))
    c=cores(t,A,lado)
    t.entulho(.9,zm+.15,-60,120,.15,.6,7,c)
    if fase==2:t.entulho(.9,zm+.15,-80,140,.1,.75,22,c,(.09,.24));t.entulho(a+.3,a+.2,-60,90,.35,.7,9,c)
