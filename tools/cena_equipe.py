# Cena do cartão da equipe: os 4 caixas que ele supervisionava, com a escala e o roteiro de treino na prancheta.
# Uso: blender -b --factory-startup -P tools/cena_equipe.py -- <largura> <amostras> <arquivo.png> <pasta das embalagens>
import sys, os; sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from cena_caixa import *
random.seed(4); mundo("interior",0); PK=pacotes(); ALT=.86
VERDE=plastico("faixa",(.018,.115,.045),.42,.1)
def completo():
    balcao(-ALT,visor="eq_tela"); caixa((-.10,.0285,-.30),(3.0,.003,.11),VERDE,.0005); caixa((-.10,.030,-.80),(3.0,.004,.10),PRETO,.0005)
CX=molde(completo); CAD=molde(cadeira()); CAD2=molde(cadeira((.10,.018,.016)))
def poe(k,x,y,z,g=0): c,dx,dy=random.choice(PK[k]); por(c,x-dx*math.cos(g)+dy*math.sin(g),y-dx*math.sin(g)-dy*math.cos(g),z,g)
AC=plastico("poste",(.30,.30,.31),.4,.1)
for k in range(4):
    y=1.05+1.72*k; x=1.05+random.uniform(-.03,.03); por(CX,x,y,ALT,random.uniform(-.008,.008))
    por(CAD if k!=2 else CAD2,x+(.10,-.25,.35,.0)[k],y-(.42,.36,.55,.40)[k],0,(2.7,3.5,2.2,3.0)[k])
    # placa do número: caixa de luz no poste; a do 3 está apagada, é o caixa do treino
    px,pz=x-.62,1.80+random.uniform(-.01,.01); cil((px,y+.62,.95),.019,1.9,AC); caixa((px,y+.615,pz),(.31,.085,.31),PRETO,.006); girado(placa(.285,.285,arte(f"eq_n{k+1}",.4,1.5 if k!=2 else .05,.3)),(px,y+.5715,pz),(math.pi/2,0,random.uniform(-.01,.01)))
    if k==0: caixa((px,y+.588,pz-.225),(.46,.012,.135),PRETO,.003); girado(placa(.45,.130,arte("eq_rapido",.45)),(px,y+.5815,pz-.225),(math.pi/2,0,0))
    # compra na esteira: sorteia o lugar e desiste do que cairia em cima de outro
    ja=[]
    for _ in range((16,12,0,16)[k]):
        a,b=x+random.uniform(-1.05 if k else -.95,-.42),y+random.uniform(.16,.50)
        if all((a-c)**2+(b-d)**2>.0245 for c,d in ja): ja.append((a,b)); poe(random.choice(("leite","leite","alta_trad","sabao","mir_extra","sache","filtro_b","zefa_forte")),a,b,ALT,random.uniform(-.6,.6))
piso(0)
gondola(PK,-3.6,-1.55,3.4,0,5); gondola(PK,-4.2,4.6,9.3,0,6); gondola(PK,3.1,5.6,6.4,0,5); caixa((6.3,3,1.8),(.05,16,3.8),liso("parede l",(.60,.58,.53),.7),0); caixa((0,-4.2,1.8),(18,.05,3.8),liso("parede f",(.60,.58,.53),.7),0); caixa((-5.6,3,1.8),(.05,16,3.8),liso("parede e",(.60,.58,.53),.7),0); caixa((0,10.4,1.8),(18,.05,3.8),liso("parede",(.60,.58,.53),.7),0)
# forro com luminárias compridas: aparecem no alto da foto e no reflexo do piso
caixa((0,4,3.35),(18,16,.04),liso("forro",(.62,.61,.58),.8),0); LUZ=luz_led("tubo",(1,.97,.91),7)
for y in range(6):
    for x in (-2.3,.7,3.6): caixa((x,.6+1.75*y,3.27),(1.25,.17,.05),LUZ,.004); softbox((x,.6+1.75*y,3.22),1.2,.16,58,(1,.965,.90),(x,.6+1.75*y,0))
softbox((-.4,-2.4,3.0),3.0,1.0,34,(1,.97,.93),(-.6,.2,.9)); eixo.rotation_euler=(0,0,0)
# prancheta no balcão do fiscal
MD=madeira("mdf",(.30,.19,.10),(.24,.145,.075),.0040,solto=False,aspero=.5); caixa((-1.05,-.05,1.005),(1.15,.86,.03),plastico("tampo fiscal",(.20,.205,.21),.38,.1),.004)
def prancheta():
    caixa((0,0,.0015),(.232,.330,.003),MD,.001); papel(.210,.297,arte("eq_escala",.6),.004,24,.0010).location=(.002,-.010,.0034); o=papel(.210,.297,liso("folha",(.70,.69,.66),.7),.0,4); girado(o,(-.002,-.0125,.0032),(0,0,.018))
    caixa((0,.146,.0075),(.105,.030,.0025),INX,.001); cil((0,.1585,.0100),.0042,.095,INX,(1,0,0),32); caixa((0,.131,.0062),(.105,.004,.0055),INX,.001); tubo([(-.030,.160,.010),(-.034,.172,.017),(0,.178,.020),(.034,.172,.017),(.030,.160,.010)],.0016,INX)
def caneta(): cil((0,0,.0044),.0042,.130,liso("corpo caneta",(.012,.05,.32),.35),(1,0,0),32,.0008); torno([(.0008,0),(.0036,.014),(.0042,.018)],INX,(-.082,0,.0044),(1,0,0),32); caixa((.045,0,.0094),(.040,.003,.0012),INX,.0004)
caixa((-.752,.312,1.0775),(.27,.10,.115),GRAFITE,.004).rotation_euler.z=-.13; junto(prancheta,(-.780,.115,1.0865),-.13,.40); junto(caneta,(-.585,.05,1.0245),1.25)
if __name__=="__main__": foto((-.66,-.84,1.62),(-.12,1.65,.99),27,(-.78,.10,1.09),5.0,.12,"AgX - High Contrast",rola=.004)
