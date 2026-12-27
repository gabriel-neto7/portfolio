# Cena do cartão de suporte: impressora aberta na bancada, cabo de rede recém-crimpado e o ping voltando a responder.
# Uso: blender -b --factory-startup -P tools/cena_suporte.py -- <largura> <amostras> <arquivo.png> <pasta das embalagens>
import sys, os; sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from cena_caixa import *
random.seed(5)
FILEIRAS=[[1]*13+[1.6],[1]*13+[1.6],[1.4]+[1]*12+[1.2],[1.7]+[1]*12+[.9],[1.2]+[1]*12+[1.4],[1.3,1,1,1,5.6,1,1,.9,.9,.9]]  # as mesmas larguras da arte
TECLAS=[(sum(l[:i])/sum(l),r/6,q/sum(l),1/6) for r,l in enumerate(FILEIRAS) for i,q in enumerate(l)]
AZUL=(.015,.075,.36); LARANJA=plastico("laranja",(.62,.11,.012),.42,.2); ACOF=inox("aco ferramenta",.40,(.34,.34,.35)); OURO=liso("contato",(.70,.46,.12),.3,1.)
CRISTAL=vidro("policarbonato",(.93,.95,.96),0,.12,1.45)
def notebook(art,forca=1.3,abre=1.92):
    L,Pr=.356,.236; CINZA=plastico("cinza note",(.085,.087,.092),.42,.25)
    def monta():
        extrusao([(-Pr/2,.003),(-Pr/2+.02,0),(Pr/2,0),(Pr/2,.018),(-Pr/2,.0145)],L,CINZA,.003)
        def tec():
            vs,fs=[],[]; l_,p_=.292,.104
            for x,y,w_,h_ in TECLAS:
                x0,x1,y0,y1=(x-.5)*l_+.001,(x+w_-.5)*l_-.001,(.5-y-h_)*p_+.001,(.5-y)*p_-.001; b=len(vs); vs+=[(x0,y0,-.001),(x1,y0,-.001),(x1,y1,-.001),(x0,y1,-.001),(x0+.0004,y0+.0004,.0012),(x1-.0004,y0+.0004,.0012),(x1-.0004,y1-.0004,.0012),(x0+.0004,y1-.0004,.0012)]
                fs+=[(b+4,b+5,b+6,b+7)]+[(b+i,b+(i+1)%4,b+4+(i+1)%4,b+4+i) for i in range(4)]
            uvs(malha("t",vs,fs,arte("su_teclado",.5,poeira=.12)),lambda c:(c.x/l_+.5,c.y/p_+.5)); caixa((0,0,-.0006),(l_+.006,p_+.006,.001),PRETO,.0004)
        e=grupo(tec); e.location=(0,.034,.0172); e.rotation_euler=(.0148,0,0)
        o=caixa((-.01,-.070,.0156),(.108,.062,.0008),plastico("touch",(.070,.072,.077),.32,.1),.0003); o.rotation_euler=(.0148,0,0)
        def tampa():
            caixa((0,.0035,.116),(L,.0065,.232),CINZA,.003); caixa((0,-.0002,.116),(L-.004,.002,.227),PRETO,.001); girado(placa(.330,.206,arte(art,.28,forca,.4)),(0,-.0015,.119),(math.pi/2,0,0)); cil((0,.004,0),.0055,L*.72,PRETO,(1,0,0))
        t=grupo(tampa); t.location=(0,Pr/2-.004,.0185); t.rotation_euler=(-(abre-math.pi/2),0,0)
    return monta
def rj45(cor=AZUL,capa=True):
    """Conector macho: corpo transparente, 8 contatos, trava e a capa do cabo entrando atrás (+y)."""
    def monta():
        caixa((0,0,.0040),(.0117,.0215,.0080),CRISTAL,.0005)
        for i in range(8): caixa(((i-3.5)*.00102,-.0085,.0076),(.00042,.0036,.0012),OURO,0); tubo([((i-3.5)*.00102,-.007,.0052),((i-3.5)*.00102,.004,.0050),((i-3.5)*.0006,.009,.0044)],.00042,liso("fio%d"%i,((.75,.36,.12),(.60,.17,.01),(.55,.70,.55),(.01,.05,.40),(.35,.45,.75),(.01,.22,.04),(.62,.52,.42),(.16,.06,.02))[i],.5),lados=8)
        o=caixa((0,.001,-.0012),(.0058,.0160,.0010),CRISTAL,.0002); o.rotation_euler=(.12,0,0)
        if capa: cil((0,.0085,.0042),.0029,.010,liso("capa"+str(cor),cor,.5),(0,1,0),24)
    return monta
def crimpador():
    """Alicate de crimpar RJ45: cabeça de chapa com a matriz, dois cabos de plástico e a catraca."""
    def monta():
        def chapa(pts,h,m,z,ch=.0008):
            o=extrusao(pts,h,m,ch); o.rotation_euler=(0,-math.pi/2,0); o.location=(0,0,z); return o   # perfil deitado na bancada
        cab=[(.030,.070),(.030,.118),(.016,.130),(-.020,.130),(-.030,.120),(-.030,.074),(-.018,.052),(.016,.052)]
        for z in (.006,.018): chapa([(y,-x) for x,y in cab],.0035,ACOF,z,.0006)
        caixa((.004,.100,.012),(.030,.030,.0095),PRETO,.0008); caixa((.004,.112,.012),(.013,.008,.020),liso("furo",(.003,.003,.003),.5),.0003); caixa((-.021,.095,.012),(.006,.045,.013),ACOF,.0005)
        for x,y in ((.0,.062),(-.022,.112),(.022,.112)): cil((x,y,.012),.0045,.0200,INX,(0,0,1),32,.0006)
        for s in (-1,1):
            pts=[(s*.010,.060,.012),(s*.022,.036,.012),(s*.031,.000,.012),(s*.035,-.040,.012),(s*.033,-.092,.012)]; tubo(pts[:3],.0048,ACOF)
            o=tubo([(s*.024,.028,0),(s*.031,.000,0),(s*.0355,-.030,0),(s*.0365,-.060,0),(s*.033,-.096,0)],.0078,LARANJA if s<0 else LARANJA,lados=32); o.location.z=.012; o.scale.z=1.12
            o=tubo([(s*.0385,.004,0),(s*.0425,-.030,0),(s*.0435,-.060,0),(s*.0395,-.090,0)],.0030,PRETO); o.location.z=.012; o.scale.z=2.2
        tubo([(-.006,.030,.012),(.004,.036,.012),(.014,.030,.012)],.0022,ACOF)
    return monta
def espiral(c,r,voltas,cor,sobe=.0050,esp=.0027):
    """Cabo enrolado na mão: voltas que não caem uma em cima da outra."""
    f=random.uniform(0,6); pts=[]
    for i in range(int(voltas*14)+1):
        a=i/14*2*math.pi; v=i/14; q=r*(1+.07*math.sin(v*2.1+f)+.035*math.sin(a*2+v)); pts.append((c[0]+q*math.cos(a)+.006*math.sin(v*3),c[1]+q*math.sin(a)*.93+.005*math.cos(v*2),.0030+esp*1.75*(v%3)*.9+.0014*math.sin(a*3+v)))
    return pts
mundo("interior",.42,.35)
# bancada de madeira usada e parede
TAMPO=madeira("bancada",(.40,.265,.150),(.255,.150,.075),.0062,(.02,-.16),solto=False,aspero=.50)
for k in range(8): tabua((random.uniform(-.2,.2),-.165+.132*k,-.015+random.uniform(-.0004,.0004)),(1,0,0),(0,1,0),(2.6,.1312,.030),TAMPO,.0014)
PAR=liso("parede",(.50,.52,.51),.75,0,.6); caixa((0,.84,.6),(4,.03,2.4),PAR,0)
if __name__=="__main__":
    junto(notebook("su_tela",1.5),(-.175,.150,0),.20)
    junto(impressora(1.45,None),(.200,.170,0),-.42)
    girado(papel(.079,.190,arte("su_teste",.55),.012,24,.0012),(.128,-.028,.001),(0,0,.36))
    junto(crimpador(),(.262,-.095,0),-.55)
    # cabo azul crimpado na frente, com a volta solta, indo até a impressora
    junto(rj45(),(-.070,-.128,.0),-.9,0); a=-.9; p0=(-.070-.013*math.sin(a),-.128+.013*math.cos(a),.0042); esp_=espiral((.060,-.108,0),.050,3.2,AZUL)
    cabo([p0,(p0[0]+.02,p0[1]+.012,.004),(p0[0]+.05,p0[1]+.030,.0035)]+esp_[6:]+[(.13,-.04,.004),(.20,.02,.004),(.32,.10,.004),(.36,.22,.004),(.30,.34,.004),(.24,.30,.03)],AZUL,.0027)
    for x,y,g_ in ((.155,-.178,.7),(.128,-.196,2.4),(.176,-.205,-.5)): junto(rj45(capa=False),(x,y,0),g_)
    # aparas de fio e capa cortada
    for i in range(9): c=random.choice(((.60,.17,.01),(.01,.05,.40),(.01,.22,.04),(.16,.06,.02))); x,y,g_=random.uniform(.08,.20),random.uniform(-.225,-.17),random.uniform(0,3); tubo([(x,y,.0008),(x+.006*math.cos(g_),y+.006*math.sin(g_),.0014),(x+.011*math.cos(g_+.4),y+.011*math.sin(g_+.4),.0008)],.0005,liso("apara%d"%i,c,.5),lados=8)
    cil((.090,-.205,.003),.0029,.020,liso("capa"+str(AZUL),AZUL,.5),(1,.4,0),24)
    # chave de fenda e potinho de parafusos atrás
    def chave(): tubo([(-.055,0,.011),(-.02,0,.0115),(.045,0,.011)],.0105,plastico("cabo chave",(.55,.40,.02),.35,.1),lados=32); cil((.095,0,.011),.0027,.105,INX,(1,0,0),24,.0004)
    junto(chave,(-.33,-.090,0),.5); torno([(0,.002),(.036,.002),(.038,.022),(.0395,.022),(.0375,0),(0,0)],plastico("pote",(.10,.10,.11)),(.45,.20,0))
    for i in range(14): cil((.45+random.uniform(-.024,.024),.20+random.uniform(-.024,.024),.006+random.uniform(0,.006)),.0024,.010,ZN,(random.uniform(-1,1),random.uniform(-1,1),.2),12,.0003)
    # parede: roteador, régua de tomada e cabo pendurado
    def rot(): caixa((0,0,.022),(.20,.13,.026),PRETO,.006); [cil((x,.055,.10),.0055,.16,PRETO,(x*.6,.0,1),24,.002) for x in (-.085,.085)]; [caixa((-.05+.014*i,-.0655,.024),(.004,.001,.002),luz_led("ledr%d"%i,(.15,.9,.25),3),0) for i in (0,1,2,4)]
    junto(rot,(.42,.55,0),-.15); cabo([(.40,.62,.02),(.38,.70,.01),(.20,.74,.006),(-.10,.70,.004),(-.40,.72,.004),(-.60,.60,.004)],(.62,.61,.58),.0027)
    for y,x,W,c in ((-.4,-.7,26,(1,.96,.90)),(.4,.6,16,(1,.95,.88))): softbox((x,y,1.35),1.1,.22,W,c,(0,.1,0))
    softbox((-1.7,.1,.75),.8,1.0,16,(.80,.90,1),(0,.1,.05)); eixo.rotation_euler=(0,0,0)
    foto((.0,-.62,.43),(.030,.050,.055),34,(.04,.02,.05),4.5,-.12,"AgX - High Contrast",rola=-.006)
