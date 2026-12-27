# Cena do cartão da autopeças: planilha de um lado, cadastro do outro, e a mercadoria esperando em volta. Marcas inventadas.
# Uso: blender -b --factory-startup -P tools/cena_bling.py -- <largura> <amostras> <arquivo.png> <pasta das embalagens>
import sys, os; sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from cena_caixa import *
random.seed(9); mundo("interior",.42,.35)
FILEIRAS=[[1]*13+[1.6],[1]*13+[1.6],[1.4]+[1]*12+[1.2],[1.7]+[1]*12+[.9],[1.2]+[1]*12+[1.4],[1.3,1,1,1,5.6,1,1,.9,.9,.9]]  # as mesmas larguras da arte
TECLAS=[(sum(l[:i])/sum(l),r/6,q/sum(l),1/6) for r,l in enumerate(FILEIRAS) for i,q in enumerate(l)]
def papelao():
    s=No("papelao"); w_=s.n.new("ShaderNodeTexWave"); w_.inputs["Scale"].default_value=42; w_.inputs["Distortion"].default_value=.6; s.l.new(s.local,w_.inputs["Vector"]); a=s.ruido(9,8,.65); f=s.ruido(320,3,.6,0,(1,1,.15)); s.relevo(w_.outputs["Fac"],.10,.0006); s.relevo(a,.25,.0025)
    c=s.mix(a,(.33,.205,.105),(.43,.280,.155)); c=s.mix(s.conta("MULTIPLY",f,.22),c,(.22,.13,.06)); c=s.mix(s.rampa(s.quina(.003),(.05,0.),(.3,.35)),c,(.56,.42,.28)); return s.liga(cor=c,aspero=.82,metal=0.)
KRAFT=papelao(); FITA=liso("fita",(.40,.27,.12),.22); DENTRO=liso("dentro",(.27,.165,.085),.85)
def volume(t,et=None,lado=0):
    """Caixa de papelão lacrada com fita, etiqueta colada na mão."""
    x,y,z=t
    def monta():
        caixa((0,0,z/2),t,KRAFT,.004); caixa((0,0,z+.0002),(.0012,y*.985,.0006),DENTRO,0); caixa((random.uniform(-.004,.004),0,z+.0004),(.048,y+.0006,.0006),FITA,.0002); caixa((0,-y/2-.0002,z-.028),(.048,.0006,.058),FITA,.0002)
        if et: girado(placa(.100,.0625,arte(et,.5,coat=.2)),(lado+random.uniform(-.01,.01),-y/2-.0012,z*.46),(math.pi/2,random.uniform(-.05,.05),0))
    return monta
def aberta(t):
    x,y,z=t; e=.004
    def monta():
        for c,d in (((0,-y/2,z/2),(x,e,z)),((0,y/2,z/2),(x,e,z)),((-x/2,0,z/2),(e,y,z)),((x/2,0,z/2),(e,y,z)),((0,0,.003),(x,y,e))): caixa(c,d,KRAFT,.001)
        for s,ang in ((-1,.95),(1,.55)):
            o=caixa((0,s*y*.24,0),(x-.004,y*.47,e),KRAFT,.001); g=grupo(lambda:None); o.parent=g; g.location=(0,s*y/2,z); g.rotation_euler=(-s*ang,0,0)
            o=caixa((s*x*.13,0,0),(x*.26,y-.004,e),KRAFT,.001); g=grupo(lambda:None); o.parent=g; g.location=(s*x/2,0,z); g.rotation_euler=(0,s*(ang+.3),0)
    return monta
def peca(k,t,cor):
    a=arte("bl_"+k,.34,coat=.25); return molde(lambda: caixote(t,{"frente":a,"topo":a,"dir":a},liso("lado"+k,cor,.36)))
PC=dict(oleo=(peca("oleo",(.082,.082,.112),(.40,.09,.015)),.086,.113),freio=(peca("freio",(.165,.080,.103),(.02,.06,.20)),.169,.104),vela=(peca("vela",(.088,.030,.123),(.18,.012,.015)),.091,.124),corr=(peca("corr",(.150,.034,.150),(.02,.06,.20)),.154,.151))
def poe(k,x,y,z,g=0): por(PC[k][0],x,y,z,g)
def filtro():
    """Filtro de óleo de rosca: caneco de chapa com gomos no topo."""
    L_=plastico("lata",(.60,.60,.57),.30,.05); vs,fs=[],[]; na=120
    pr=[(.0375,0),(.0385,.003),(.0385,.052),(.0375,.056),(.0372,.080),(.034,.088),(.024,.0905),(.0,.0905)]
    for k,(r,z) in enumerate(pr):
        for i in range(na): a=i/na*6.28318; q=1-.045*(max(0,math.cos(a*15))**.5)*(k in (3,4)); vs.append((r*q*math.cos(a),r*q*math.sin(a),z))
        if k: fs+=[((k-1)*na+i,(k-1)*na+(i+1)%na,k*na+(i+1)%na,k*na+i) for i in range(na)]
    malha("filtro",vs,fs,L_); torno([(.0385,.012),(.03875,.0121),(.03875,.044),(.0385,.0441)],plastico("faixa",(.42,.095,.015),.32,.05)); torno([(.036,-.0025),(.0375,-.0025),(.0375,.001)],BORRACHA)
def leitor():
    """Leitor de código de barras de pistola, deitado na mesa."""
    o=extrusao([(-.062,.004),(-.066,.018),(-.060,.034),(-.020,.040),(.022,.034),(.030,.018),(.034,-.020),(.044,-.075),(.040,-.098),(.012,-.098),(.004,-.075),(-.002,-.022),(-.010,-.006)],.036,PRETO,.009,5); o.rotation_euler=(0,math.pi/2,0); o.location=(0,0,.020)
    for z in (.020,): q=caixa((.019,-.064,z),(.026,.004,.024),liso("janela",(.05,.002,.003),.08),.001); q=caixa((.012,-.008,z),(.028,.006,.012),plastico("gatilho",(.50,.10,.015),.4,.1),.003)
def caneca():
    m=plastico("louca",(.60,.58,.54),.22,.0); torno([(0,.004),(.036,.004),(.0385,.010),(.0395,.092),(.0405,.094),(.0418,.0925),(.0410,.004),(.0385,0),(0,0)],m); torno([(0,.076),(.0392,.076)],liso("cafe",(.018,.008,.004),.06)); o=tubo([(.039,0,.074),(.062,0,.078),(.070,0,.050),(.060,0,.024),(.040,0,.026)],.0052,m); o.scale.y=1.3
# mesa e parede
s=No("mesa"); a=s.ruido(5,9,.65,.8); r=s.rampa(s.ruido(50,2,.5,2,(1,.05,1)),(.67,0.),(.70,1.)); s.relevo(s.ruido(500,2),.06,.0002); s.relevo(r,.12,.0002)
caixa((0,.22,-.0125),(2.2,.80,.025),s.liga(cor=s.mix(s.conta("MULTIPLY",r,.3),s.mix(a,(.30,.285,.26),(.40,.385,.355)),(.30,.28,.25)),aspero=s.conta("ADD",s.conta("MULTIPLY",a,.26),.28),metal=0.),.002)
if __name__=="__main__":
    junto(tela("bl_tela",.597,.336,1.35,.009,altura=.115,incl=.07),(.0,.300,0),.07)
    junto(teclado("bl_teclado",.300,.112,TECLAS,PRETO,.004,.07),(-.030,.060,0),.05)
    def mouse():
        vs,fs=[],[]; nx,ny=24,32
        for k in range(ny+1):
            for i in range(nx+1): u,v=i/nx*2-1,k/ny*2-1; r_=(1-abs(v)**2.6)**.5; vs.append((u*.031*max(r_,.02),v*.056,.034*(1-abs(u)**3.2)**.5*r_*(1-.18*v)+.0005))
        malha("mouse",vs,[(k*(nx+1)+i,k*(nx+1)+i+1,(k+1)*(nx+1)+i+1,(k+1)*(nx+1)+i) for k in range(ny) for i in range(nx)],GRAFITE); cil((0,.030,.0305),.0085,.006,BORRACHA,(1,0,0),32); caixa((0,.034,.0290),(.0012,.040,.006),liso("vao",(.004,.004,.004),.6),0).rotation_euler.x=-.22
    junto(mouse,(.205,.050,0),-.10); cabo([(.200,.105,.010),(.215,.16,.003),(.27,.22,.003),(.20,.36,.003),(.16,.50,.003)],(.012,.012,.013),.0018)
    # mercadoria: da esquerda (já cadastrada, empilhada) para a direita (caixa aberta, por fazer)
    junto(volume((.36,.27,.20),"bl_et3",-.06),(-.545,.330,0),.13); junto(volume((.27,.21,.15),"bl_et2",.03),(-.530,.325,.2005),-.07)
    for i,(x,y,g) in enumerate(((-.415,.115,.18),(-.505,.130,.10),(-.590,.118,.26))): poe("oleo",x,y,0,g)
    poe("oleo",-.470,.120,.1125,-.25); poe("vela",-.405,.012,0,.5)
    junto(aberta((.34,.27,.17)),(.560,.300,0),-.20)
    for k,x,y,z,g in (("corr",.47,.27,.05,-.25),("corr",.48,.31,.055,-.17),("freio",.63,.25,.075,-.12),("vela",.565,.21,.075,-.3),("vela",.56,.36,.08,-.25),("oleo",.64,.36,.09,.1)): poe(k,x,y,z,g)
    poe("freio",.430,.085,0,-.32); poe("freio",.436,.092,.1035,-.18); junto(filtro,(.305,.130,.0025),.4)
    junto(leitor,(.318,-.040,0),2.6); cabo([(.384,-.108,.020),(.415,-.140,.013),(.465,-.143,.004),(.53,-.10,.004),(.60,-.045,.004),(.72,-.05,.004),(.86,.02,.004)],(.012,.012,.013),.0024)
    junto(caneca,(-.275,.020,0),2.3)
    # estante de aço do estoque, desfocada
    ACE=liso("aco estante",(.30,.31,.33),.45,0,.3)
    for x0 in (-1.55,-.28,.99):
        for x in (x0,x0+1.2): caixa((x,1.55,.55),(.035,.035,2.9),ACE,.001); caixa((x,1.95,.55),(.035,.035,2.9),ACE,.001)
        for z in (-.72,-.28,.16,.60,1.04):
            caixa((x0+.6,1.75,z-.015),(1.2,.44,.03),ACE,.002); x=x0+.03
            while x<x0+1.0:
                if random.random()<.45: t=(random.uniform(.24,.36),.30,random.uniform(.16,.32)); junto(volume(t,random.choice(("bl_et1","bl_et2","bl_et3","bl_et4"))),(x+t[0]/2,1.72,z),random.uniform(-.06,.06)); x+=t[0]+.02
                else:
                    k=random.choice(list(PC)); _,l_,h_=PC[k]
                    for _ in range(random.choice((2,3))):
                        if x+l_<x0+1.18:
                            for q in range(random.choice((1,2,2))): poe(k,x+l_/2,1.60+random.uniform(-.01,.01),z+q*h_,random.uniform(-.05,.05))
                            x+=l_
                    x+=random.uniform(.0,.06)
    caixa((0,2.35,.6),(8,.03,4),liso("parede",(.55,.54,.50),.75),0)
    for x,y,W in ((-.8,.1,30),(.9,.5,24),(0,1.2,26)): softbox((x,y,1.55),1.2,.2,W,(1,.965,.91),(x*.5,y+.1,0))
    softbox((-1.9,-.3,.8),.9,1.2,16,(.80,.90,1),(0,.2,.1)); eixo.rotation_euler=(0,0,0)
    foto((.10,-.88,.50),(.01,.25,.155),33,(.0,.27,.25),3.2,-.05,"AgX - High Contrast",rola=.006)
