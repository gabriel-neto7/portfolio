# Cena do cartão do atendimento: a mesa vista de quem senta para ser atendido. Sem brasão nem nome de órgão, conteúdo inventado.
# Uso: blender -b --factory-startup -P tools/cena_poupatempo.py -- <largura> <amostras> <arquivo.png> <pasta das embalagens>
import sys, os; sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from cena_caixa import *
random.seed(6); mundo("interior",0); H=.745
FOLHA=liso("folha",(.70,.69,.66),.72); TAMPO_=plastico("tampo",(.46,.455,.44),.36,.10,.2); PE=plastico("pe",(.24,.245,.25),.45,.1); AZ=plastico("painel azul",(.030,.085,.135),.5,.15)
def mesa(giro=math.pi-.62,x=.36,y=.02):
    caixa((0,0,-.0125),(1.40,.70,.025),TAMPO_,.0025); caixa((0,.30,-.40),(1.32,.018,.62),AZ,.002)
    for x in (-.66,.66): caixa((x,0,-.385),(.045,.60,.72),PE,.003)
    junto(tela("po_tela",.527,.296,1.05,.010,altura=.12,incl=.05),(x,y,0),giro)
    caixa((-.70,.05,.14),(.018,.62,.33),AZ,.003)
def pilha(n_,topo,esp=.0009):
    """Papéis juntados na mão: cada folha um pouco fora do lugar."""
    for i in range(n_): o=papel(.210,.297,FOLHA if i<n_-1 else arte(topo,.62),.0 if i<n_-1 else .005,3 if i<n_-1 else 20,.0003 if i<n_-1 else .0008); girado(o,(random.gauss(0,.0022),random.gauss(0,.0022),.0004+i*esp),(0,0,random.gauss(0,.014)))
if __name__=="__main__":
    M=molde(mesa); M1=molde(lambda: mesa(-1.42,.50,.03)); C1=molde(cadeira((.020,.045,.085))); C2=molde(cadeira((.030,.032,.036)))
    for x,y in ((0,0),(-2.05,1.9),(.55,2.35),(2.7,2.1)): por(M if y else M1,x,y,H,random.uniform(-.01,.01)); por(C1,x+.12+random.uniform(-.1,.1),y+.78,0,random.uniform(-.5,.3)); (y and por(C2,x+random.uniform(-.2,.2),y-.72,0,math.pi+random.uniform(-.4,.4)))
    # o que está em cima da mesa
    Zt=H
    def pasta(c):
        def monta(): caixa((0,0,.001),(.235,.330,.0014),liso("pasta"+str(c),c,.6),.0006); junto(lambda: pilha(9,"po_check"),(.003,-.004,.002)); 
        return monta
    junto(pasta((.42,.27,.10)),(-.33,-.150,Zt),.13)
    # pastas dos atendimentos do dia, empilhadas sem capricho
    for i,c in enumerate(((.42,.27,.10),(.05,.13,.30),(.42,.27,.10),(.40,.26,.10),(.30,.05,.04),(.42,.27,.10),(.05,.13,.30),(.41,.27,.11))): junto(pasta(c),(-.515+random.uniform(-.008,.008),.175+random.uniform(-.008,.008),Zt+.0125*i),.05+random.uniform(-.07,.07))
    def bandeja():
        for z in (.0,.075): caixa((0,0,z+.003),(.250,.340,.003),PRETO,.001); [caixa((x,0,z+.022),(.003,.340,.040),PRETO,.001) for x in (-.125,.125)]; [cil((x,y,.045),.004,.09,INX) for x in (-.118,.118) for y in (-.15,.15)] if not z else None; junto(lambda: pilha(14 if z else 22,"po_form"),(0,0,z+.005))
    junto(bandeja,(.10,.215,Zt),.06)
    def grampeador(): extrusao([(-.070,0),(.070,0),(.072,.008),(-.070,.008)],.034,PRETO,.002); e=extrusao([(-.066,.012),(.066,.026),(.070,.040),(.050,.048),(-.030,.036),(-.068,.022)],.032,AZ,.006); caixa((0,.064,.018),(.026,.018,.028),INX,.002)
    junto(grampeador,(.315,-.215,Zt),-1.1)
    junto(lambda: pilha(26,"po_form"),(-.055,-.160,Zt),-.09)
    girado(papel(.080,.104,arte("po_senha",.6),.010,16,.0012),(.135,-.225,Zt+.001),(0,0,.35))
    def caneta(): cil((0,0,.0042),.0041,.128,liso("corpo caneta",(.010,.04,.30),.32),(1,0,0),32,.0008); torno([(.0008,0),(.0036,.014),(.0041,.018)],INX,(-.081,0,.0042),(1,0,0),32); caixa((.045,0,.0092),(.040,.003,.0012),INX,.0004)
    junto(caneta,(-.020,-.205,Zt+.0275),.95)
    def carimbo(): torno([(0,0),(.012,0),(.012,.004),(.007,.012),(.0065,.034),(.012,.048),(.013,.058),(.009,.067),(0,.069)],PRETO,(0,0,.012)); caixa((0,0,.007),(.052,.022,.012),plastico("carimbo",(.30,.02,.018),.4,.1),.002)
    junto(carimbo,(.215,-.085,Zt),.5); caixa((.305,-.110,Zt+.007),(.110,.070,.014),PRETO,.003).rotation_euler.z=-.12
    def porta(): torno([(.034,0),(.036,.002),(.036,.098),(.034,.100),(.033,.098),(.033,.004),(0,.004)],plastico("porta caneta",(.030,.030,.033),.4,.1)); [cil((.014*math.cos(a),.014*math.sin(a),.085+.006*i),.0040,.135,liso("cp%d"%i,c,.35),(.18*math.cos(a),.18*math.sin(a),1),24,.001) for i,(a,c) in enumerate(((.3,(.010,.04,.30)),(2.2,(.30,.015,.015)),(4.0,(.02,.02,.022))))]
    junto(porta,(-.095,.120,Zt),0)
    def prisma(): extrusao([(-.032,0),(.032,0),(.002,.100),(-.002,.100)],.105,AZ,.001); girado(placa(.094,.094,arte("po_mesa",.45)),(0,-.0172,.0500),(math.pi/2-.291,0,0))
    junto(prisma,(-.265,.085,Zt),.22)
    # painel de senha pendurado no fundo
    PX,PY,PZ=.62,3.75,1.80
    caixa((PX,PY+.03,PZ),(1.27,.05,.735),PRETO,.004); girado(placa(1.232,.693,arte("po_painel",.35,1.35,.3)),(PX,PY+.0015,PZ),(math.pi/2,0,0)); [cil((PX+x,PY+.04,2.55),.012,.8,PE) for x in (-.35,.35)]
    s=No("piso"); g=s.ruido(1.2,9,.65,.8); m=s.ruido(170,4,.7); caixa((0,3,-.01),(16,14,.02),s.liga(cor=s.mix(s.rampa(m,(.44,0.),(.62,.6)),s.mix(g,(.30,.295,.28),(.38,.372,.355)),(.16,.16,.155)),aspero=s.conta("ADD",s.conta("MULTIPLY",g,.28),.12),metal=0.),0)
    PAR=liso("parede",(.60,.59,.56),.75,0,.4); caixa((0,5.6,1.5),(16,.05,3.2),PAR,0); caixa((0,-3.4,1.5),(16,.05,3.2),PAR,0); caixa((5.6,1,1.5),(.05,10,3.2),PAR,0); caixa((-5.6,1,1.5),(.05,10,3.2),PAR,0); caixa((0,5.565,.05),(16,.02,.10),PE,.002); caixa((0,5.57,1.02),(16,.012,.16),AZ,.002)
    # janela com persiana vertical e avisos na parede
    CEU=luz_led("ceu",(.80,.90,1),3.2); caixa((-1.55,5.56,1.62),(2.1,.02,1.25),CEU,0); LAMI=liso("lamina",(.55,.55,.52),.7,0,.4)
    for i in range(24): caixa((-2.58+.090*i,5.50,1.60),(.086,.0015,1.34),LAMI,0).rotation_euler.z=.62+random.uniform(-.05,.05)
    caixa((-1.55,5.50,2.29),(2.2,.06,.05),PE,.003)
    for a_,x in (("po_aviso1",2.30),("po_aviso2",2.98)): girado(placa(.50,.707,arte(a_,.5)),(x,5.572,1.62+random.uniform(-.01,.01)),(math.pi/2,0,0))
    caixa((0,3,2.95),(16,14,.04),liso("forro",(.62,.61,.59),.85),0); LUZ=luz_led("luminaria",(1,.98,.94),6)
    for x in (-2.6,-.4,1.9):
        for y in (.3,2.3,4.3): caixa((x,y,2.915),(1.2,.28,.03),LUZ,.004); softbox((x,y,2.89),1.15,.26,40,(1,.97,.92),(x,y,0))
    softbox((-2.2,-2.4,2.5),2.6,1.2,46,(.90,.95,1),(0,1.2,.6)); eixo.rotation_euler=(0,0,0)
    foto((-.20,-1.06,1.40),(.10,.90,.945),24.5,(-.08,-.10,H),3.6,.12,"AgX - High Contrast",rola=.005)
