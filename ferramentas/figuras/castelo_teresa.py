"""Castelo de D. Teresa: granito à vista, ameias em bico como nos castelos do século XII, torre de menagem com varanda, onde ela aparece. Corre só as funções de arena_jogo.py."""
import sys,os;F_=os.path.join(os.path.dirname(os.path.abspath(__file__)),'arena_jogo.py');SAI=sys.argv[-1]
t_=open(F_).read();i=t_.index("for t in'ab':\n    G='guarita_'");sys.argv=['x',SAI];exec(t_[:i])
LADOS=[k*math.pi/2 for k in range(4)];BR=(1,1,1);TINTA={'a':(.014,.070,.36),'b':(.80,.155,.012)}
def bloco(m,x,y,z,a,b,c,an=0,ch=.03,cor=None):caixa(m,x,y,z,a,b,c,an,ch,cor or (R.uniform(1.0,1.25),)*3)
def bico(x,y,z,an,l=.26,h=.30,g_=.17):
    """merlão rematado em pirâmide"""
    bloco('granito',x,y,z,g_,l,h,an,.018);c,s=math.cos(an),math.sin(an);T=lambda p,q_,h_:(x+p*c-q_*s,y+p*s+q_*c,z+h_);A,B=g_/2+.02,l/2+.02;p=[(-A,-B),(A,-B),(A,B),(-A,B)]
    for k in range(4):q('granito',[T(*p[k],h),T(*p[(k+1)%4],h),T(0,0,h+.21)],None,(1.2,)*3)
def silhares(x,y,a,z0,z1,h=.30):
    """pano de parede em fiadas de pedra desencontradas"""
    n=round((z1-z0)/h);h=(z1-z0)/n;caixa('xisto_fino',x,y,z0,2*a-.05,2*a-.05,z1-z0,0,.005,(.75,)*3)
    for i in range(n):
        for w in range(4):
            c,s=math.cos(w*math.pi/2),math.sin(w*math.pi/2);u=-a+(0 if (i+w)%2 else .14)
            while u<a-.02:
                l=min(R.uniform(.34,.62),a-u)
                if a-u-l<.16:l=a-u
                m=u+l/2;d=a-.05+R.uniform(-.006,.010);caixa('granito',x+c*d-s*m,y+s*d+c*m,z0+i*h,.12,l-.014,h-.014,w*math.pi/2,.018,(R.uniform(.92,1.32),)*3);u+=l
def ameias(x,y,a,z,n):
    for w in range(4):
        an=w*math.pi/2;c,s=math.cos(an),math.sin(an)
        for k in range(n):u=-a+.13+(2*a-.26)*k/(n-1);bico(x+c*(a-.06)-s*u,y+s*(a-.06)+c*u,z,an) if 0<k<n-1 or w%2==0 else None
def pendao(t,x,y,z,an,l=.42,h=1.0):
    c,s=math.cos(an),math.sin(an);T=lambda u,v,d:(x+c*d-s*u,y+s*d+c*u,z+v);N=10;cor=tuple(v for v in TINTA[t]);O=(.72,.44,.10)
    for i in range(N):
        for j in range(6):
            P=lambda i,j:T((j/6-.5)*l,-h*i/N-(0 if i<N else .16*(1-abs(j/6-.5)*2)),.05+.02*math.sin(i*.8+j*.5));q1('pintada',[P(i+1,j),P(i+1,j+1),P(i,j+1),P(i,j)],[(0,0)]*4,O if j in(0,5) or i in(0,N-1) else cor,True)
    caixa('madeira_escura',x+c*.05,y+s*.05,z-.02,.05,l+.12,.05,an,.01)
def seteira(x,y,z,a):janela(x,y,z,a,.10,.50)
def castelo_teresa(t):
    a=1.62;bloco('pedra',0,0,0,2*a+.36,2*a+.36,.34,0,.06,BR);silhares(0,0,a,.3,1.95);caixa('lajes',0,0,1.93,2*a-.3,2*a-.3,.04,0,.01,BR);ameias(0,0,a,1.92,6)
    for k in range(26):an=tau*k/26;r=(a+.2)/max(abs(math.cos(an)),abs(math.sin(an)));bloco('pedra',r*math.cos(an),r*math.sin(an),-.03,R.uniform(.22,.4),R.uniform(.24,.4),R.uniform(.14,.36),an,.05)
    for sx in(-1,1):
        for sy in(-1,1):   # cubelos dos cantos
            X,Y_=sx*a,sy*a;alto=2.62;torno('pedra',X,Y_,[(.62,0),(.58,.25),(.52,.5)],20);torno('cantaria',X,Y_,[(.52,.5),(.48,alto)],20);torno('granito',X,Y_,[(.48,alto-.06),(.57,alto+.05),(.57,alto+.14),(0,alto+.15)],20)
            for k in range(6):b=tau*(k+.5)/6;bico(X+.47*math.cos(b),Y_+.47*math.sin(b),alto+.13,b,.24,.24,.14)
            for w in LADOS:seteira(X+.50*math.cos(w),Y_+.50*math.sin(w),1.45,w)
    b_=.98;silhares(0,0,b_,1.95,4.35);bloco('granito',0,0,4.33,2*b_+.16,2*b_+.16,.12,0,.03,BR);caixa('lajes',0,0,4.45,2*b_-.1,2*b_-.1,.03,0,.01,BR);ameias(0,0,b_+.06,4.45,5)
    # porta, janelas e pendões, dos dois lados que se veem
    for an in LADOS:
        c,s=math.cos(an),math.sin(an);janela(c*(a+.02),s*(a+.02),.32,an,.72,1.15,'madeira')
        for u in(-.80,.80):pendao(t,c*(a+.03)-s*u,s*(a+.03)+c*u,1.72,an)
        for k in range(3):bloco('granito',c*(a+.30+.2*k),s*(a+.30+.2*k),0,.26,1.3-.1*k,.30-.1*k,an,.025,BR)
        for u in(-.52,.52):janela(c*(b_+.02)-s*u,s*(b_+.02)+c*u,3.02,an,.24,.56)
    # mastro
    caixa('madeira_escura',-1.55,1.55,2.7,.06,.06,3.15,0,.01,BR);bola('ouro',-1.55,1.55,5.88,.08,10)
for t in'b':G='castelo_'+t;castelo_teresa(t)
G='castelo_b';base=None
fim=t_[t_.index('def ocluir():'):]
exec(fim)
