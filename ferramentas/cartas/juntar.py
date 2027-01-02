# Junta cada figura (figuras/carta_<carta>.png) ao cenário dela e grava as imagens das cartas em realista/.
# python ferramentas/cartas/juntar.py <pasta com os cenários de cenarios.py> [carta ...]
#   janela_<carta>.png      janela da carta nos menus
#   janela_<carta>_mao.png  a mesma, na mão
#   vista_<carta>.webp      quadro grande da página do baralho
import sys,os
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
AQUI=os.path.dirname(os.path.abspath(__file__));REAL=os.path.join(AQUI,'../../realista/')
# 3 píxeis por cada píxel do jogo nas janelas e 2 no quadro: tamanho, raio dos cantos
JANELA,MAO,VISTA=((348,324),30),((294,306),30),((1000,600),52)
# altura da figura (1 = janela toda), onde fica o meio dela, onde assenta (1 = em baixo), sombra no chão
FIG={'craque':(.90,.50,.965,1),'padeira':(.94,.50,1,0),'caretos':(.95,.50,1,0),'adamastor':(.95,.50,1,0),'mister':(.93,.50,1,0),'viriato':(.95,.50,1,0),
 'galo':(.88,.50,.965,1),'fadista':(.90,.52,1,0),'sardinhas':(.56,.50,.80,0),'eletrico':(.86,.50,.96,1),'caravela':(.97,.50,1.0,0),'sebastiao':(.97,.50,1,0),
 'zepovinho':(.91,.50,1,0),'forcados':(.95,.50,1,0),'varina':(.93,.50,1,0),'queijo':(.70,.50,.95,1),'baleeiro':(.88,.50,1,0)}
def nevoa(im,n,forca):
    a=Image.open(os.path.join(AQUI,n)).convert('RGBA').resize(im.size,Image.BICUBIC);a.putalpha(a.getchannel('A').point(lambda v:int(v*forca)));im.alpha_composite(a)
def brilho(im):  # as luzes fortes espalham-se um pouco, e os cantos escurecem
    a=np.asarray(im.convert('RGB'),np.float32)/255;w,h=im.size;q=np.clip((a.max(-1,keepdims=True)-.80)/.2,0,1)*a;e=sum(np.asarray(Image.fromarray((q*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(h*s)),np.float32)/255*k for s,k in((.012,.30),(.05,.30)))
    a=1-(1-a)*(1-np.clip(e,0,1));Y,X=np.mgrid[0:h,0:w];d=np.hypot((X/w-.5)*1.2,Y/h-.48)[...,None];c=a.mean(-1,keepdims=True);a=np.clip(c+(a-c)*1.18,0,1);return Image.fromarray((np.clip(a*(1-.45*np.clip(d-.30,0,1)),0,1)*255).astype(np.uint8)).convert('RGBA')
def junta(carta,cena,medida):
    (w,h),raio=medida;k=2;W,H=w*k,h*k;c=Image.open(os.path.join(cena,carta+'.png')).convert('RGB');e=max(W/c.width,H/c.height);c=c.resize((round(c.width*e),round(c.height*e)),Image.LANCZOS);x=(c.width-W)//2;y=(c.height-H)//2
    im=brilho(c.crop((x,y,x+W,y+H)));f=Image.open(os.path.join(AQUI,'figuras',f'carta_{carta}.png')).convert('RGBA');f=f.crop(f.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox());alt,cx,base,chao=FIG[carta]
    t=min(H*alt/f.height,W*.97/f.width);f=f.resize((round(f.width*t),round(f.height*t)),Image.LANCZOS);px=round(min(max(W*cx-f.width/2,W*.01),W*.99-f.width));py=round(H*base-f.height)
    if carta=='sebastiao':nevoa(im,'nevoa1.png',.8)
    a=Image.new('L',(W,H));a.paste(f.getchannel('A'),(px,py))
    if chao:  # sombra de contacto
        s=Image.new('L',(W,H));r=H*.035;q=np.asarray(f.getchannel('A'))[int(f.height*.88):].max(0);i=np.nonzero(q>90)[0];ImageDraw.Draw(s).ellipse((px+i[0]-r*.6,py+f.height-r*1.9,px+i[-1]+r*.6,py+f.height+r*.5),fill=190);im.paste((14,16,20),(0,0),s.filter(ImageFilter.GaussianBlur(r*.55)))
    s=a.filter(ImageFilter.GaussianBlur(H*.035)).point(lambda v:int(v*.42));im.paste((8,12,20),(0,0),s)  # destaca a figura do fundo
    im.alpha_composite(f,(px,max(0,py)),(0,max(0,-py)))
    if carta=='sebastiao':nevoa(im,'nevoa2.png',.8)
    m=Image.new('L',(W,H));ImageDraw.Draw(m).rounded_rectangle((0,0,W-1,H-1),raio*k,fill=255);im=im.resize((w,h),Image.LANCZOS);im.putalpha(m.resize((w,h),Image.LANCZOS));return im
if __name__=='__main__':
    cena=sys.argv[1]
    for c in sys.argv[2:] or FIG:
        if not os.path.exists(os.path.join(cena,c+'.png')):print('falta o cenário de',c);continue
        junta(c,cena,JANELA).save(REAL+f'janela_{c}.png',optimize=True);junta(c,cena,MAO).save(REAL+f'janela_{c}_mao.png',optimize=True);junta(c,cena,VISTA).save(REAL+f'vista_{c}.webp',quality=90,method=6)
