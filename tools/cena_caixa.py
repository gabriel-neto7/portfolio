# Cena do cartão do Favo: o caixa 2 sem falar com o servidor, visto do lugar do operador. Marcas inventadas.
# As outras cenas do cartão de experiência importam daqui os móveis, telas, papéis e a luz.
# Uso: blender -b --factory-startup -P tools/cena_caixa.py -- <largura> <amostras> <arquivo.png> <pasta das embalagens>
import sys, os; sys.path.append(os.path.dirname(os.path.abspath(__file__)))
# a gôndola aprovada monta e renderiza ao ser importada: aproveita só a parte das funções dela
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"cena_cafe.py"),encoding="utf8").read().split("INOX_=corpo")[0])

# --- materiais ---
def plastico(nome,cor,asp=.45,grao=.35,gasto=.5):
    """Plástico injetado: grão fino, marca de dedo e quina clareada pelo uso."""
    s=No(nome); a=s.ruido(9,8,.65,.8); f=s.ruido(1500,2); s.relevo(f,grao,.00012)
    c=s.mix(s.rampa(a,(.35,0.),(.75,1.)),tuple(x*.86 for x in cor),tuple(min(1,x*1.08+.003) for x in cor))
    c=s.mix(s.conta("MULTIPLY",s.rampa(s.quina(.0010),(.05,0.),(.30,.5)),gasto),c,tuple(min(1,x*1.5+.05) for x in cor)); s.p.inputs["Specular IOR Level"].default_value=.42
    return s.liga(cor=c,aspero=s.conta("ADD",s.conta("MULTIPLY",a,.26),asp-.13),metal=0.)
def inox(nome,asp=.33,cor=(.47,.465,.45),veio=(.02,1,1)):
    """Inox de balcão: escovado, riscado e com pano passado."""
    s=No(nome); f=s.ruido(520,3,.6,0,veio); g=s.rampa(s.ruido(6,9,.68,1.4),(.32,0.),(.70,1.)); r=s.rampa(s.ruido(60,2,.5,2.5,(1,.06,1)),(.63,0.),(.67,1.)); s.relevo(f,.10,.0002); s.relevo(r,.12,.0002)
    return s.liga(cor=s.mix(f,tuple(c*.84 for c in cor),cor),aspero=s.conta("ADD",s.conta("ADD",s.conta("MULTIPLY",f,.12),s.conta("MULTIPLY",g,.10)),asp-.06),metal=1.)
def arte(nome,asp=.5,brilho=0.,coat=0.,poeira=0.):
    """Impresso pelo UV da malha. Com brilho, vira tela acesa atrás de um vidro."""
    s=No(nome+str(brilho)); im=s.n.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(os.path.join(EMB,nome+".jpg"),check_existing=True); im.extension="EXTEND"
    s.p.inputs["Coat Weight"].default_value=coat; s.p.inputs["Coat Roughness"].default_value=.15
    if brilho:
        s.l.new(im.outputs[0],s.p.inputs["Emission Color"]); s.p.inputs["Emission Strength"].default_value=brilho; return s.liga(cor=(.01,.01,.012),aspero=s.conta("ADD",s.conta("MULTIPLY",s.ruido(8,6),.3),asp-.15),metal=0.)
    a=s.ruido(14,5,.6,.6); s.relevo(s.ruido(900,2),.08,.0001); c=im.outputs[0]
    if poeira: c=s.mix(s.conta("MULTIPLY",a,poeira),c,(.42,.39,.34))
    return s.liga(cor=c,aspero=s.conta("ADD",s.conta("MULTIPLY",a,.18),asp-.09),metal=0.)

# --- formas ---
def uvs(o,f):
    uv=o.data.uv_layers.new()
    for l in o.data.loops: uv.data[l.index].uv=f(o.data.vertices[l.vertex_index].co)
    return o
def papel(L,H,mat,curva=0.,n_=20,onda=0.):
    """Folha deitada, centro na origem, arte virada para cima. curva levanta a ponta de cima; onda amassa."""
    f=random.uniform(0,6); vs=[((i/n_-.5)*L,(k/n_-.5)*H,curva*(k/n_)**3+onda*(math.sin(i/n_*4+f)+math.sin(k/n_*5+f*2))*.5+abs(onda)) for k in range(n_+1) for i in range(n_+1)]
    return uvs(malha("papel",vs,[(k*(n_+1)+i,k*(n_+1)+i+1,(k+1)*(n_+1)+i+1,(k+1)*(n_+1)+i) for k in range(n_) for i in range(n_)],mat),lambda c:(c.x/L+.5,c.y/H+.5))
def placa(L,H,mat): return papel(L,H,mat,n_=1)
def caixote(t,faces,resto,ch=.0008):
    """Caixa com uma arte por face. faces = {"frente","topo","dir","esq"}: material; o que faltar recebe o material resto."""
    x,y,z=(q/2 for q in t); vs=[(-x,-y,0),(x,-y,0),(x,y,0),(-x,y,0),(-x,-y,2*z),(x,-y,2*z),(x,y,2*z),(-x,y,2*z)]
    F=(("frente",(0,1,5,4)),("dir",(1,2,6,5)),("tras",(2,3,7,6)),("esq",(3,0,4,7)),("topo",(4,5,6,7)),("base",(3,2,1,0)))
    o=malha("caixote",vs,[f for _,f in F],resto); uv=o.data.uv_layers.new()
    for p,(k,_) in zip(o.data.polygons,F):
        if k in faces: o.data.materials.append(faces[k]); p.material_index=len(o.data.materials)-1
        for l,q in zip(p.loop_indices,((0,0),(1,0),(1,1),(0,1))): uv.data[l].uv=q
    b=o.modifiers.new("b","BEVEL"); b.width,b.segments=ch,2; o.modifiers.new("n","WEIGHTED_NORMAL"); return o
def extrusao(perfil_,larg,mat,ch=.002,seg=3):
    """Perfil (y, z) puxado na largura x."""
    n_=len(perfil_); vs=[(s*larg/2,y,z) for s in (-1,1) for y,z in perfil_]
    o=malha("ext",vs,[tuple(range(n_)),tuple(range(n_,2*n_))[::-1]]+[(i,n_+i,n_+(i+1)%n_,(i+1)%n_) for i in range(n_)],mat)
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); o.select_set(False)
    b=o.modifiers.new("b","BEVEL"); b.width,b.segments,b.limit_method,b.angle_limit=ch,seg,"ANGLE",.5; o.modifiers.new("n","WEIGHTED_NORMAL").keep_sharp=True; return o
def junto(monta,pos,g=0.,inclina=0.):
    e=grupo(monta); e.location=pos; e.rotation_euler=(inclina,0,g); return e
def girado(o,pos,rot=(0,0,0)): o.location,o.rotation_euler=pos,rot; return o

# --- aparelhos ---
PRETO=plastico("preto",(.022,.022,.024)); GRAFITE=plastico("grafite",(.060,.061,.065)); BEGE=plastico("bege",(.52,.50,.45)); INX=inox("inox balcao"); BORRACHA=liso("borracha",(.018,.018,.019),.62,0,.5)
def tela(art,L,H,forca=1.6,moldura=.011,base_=True,altura=.12,incl=.10):
    """Monitor com a tela virada para -y; origem no tampo."""
    def monta():
        def corpo_():
            caixa((0,.013,0),(L+2*moldura,.022,H+2*moldura+.006),PRETO,.003); caixa((0,.034,0),(L*.62,.028,H*.60),PRETO,.008)
            girado(placa(L,H,arte(art,.30,forca,.35)),(0,.0014,.003),(math.pi/2,0,0)); caixa((L/2-.012,.0015,-H/2-.0065),(.004,.001,.0016),luz_led("led",(.1,.5,1),4),0)
        e=grupo(corpo_); e.location=(0,0,altura+H/2); e.rotation_euler=(-incl,0,0)
        if base_: caixa((0,.055,altura*.55+.01),(.055,.016,altura*1.3),PRETO,.004); extrusao([(-.07,0),(.13,0),(.13,.008),(.07,.014),(-.07,.007)],.21,PRETO,.004)
    return monta
def teclado(art,L,P,teclas,fundo=PRETO,alt=.0055,ang=.10,borda=.012):
    """Teclado: teclas = [(x, y, larg, prof)] de 0 a 1 na arte, y para baixo. A arte cobre o topo de todas."""
    def monta():
        def corpo_():
            extrusao([(-P/2-borda,-.014),(P/2+borda,-.014),(P/2+borda,.0004),(-P/2-borda,.0004)],L+2*borda,fundo,.004)
            vs,fs=[],[]
            for x,y,w_,h_ in teclas:
                x0,x1,y0,y1=(x-.5)*L,(x+w_-.5)*L,(.5-y-h_)*P,(.5-y)*P; f,t,b=.0007,.0026,len(vs); a=alt+random.uniform(-.0003,.0002)
                vs+=[(x0+f,y0+f,0),(x1-f,y0+f,0),(x1-f,y1-f,0),(x0+f,y1-f,0),(x0+t,y0+t,a),(x1-t,y0+t,a),(x1-t,y1-t*.8,a),(x0+t,y1-t*.8,a)]
                fs+=[(b+4,b+5,b+6,b+7)]+[(b+i,b+(i+1)%4,b+4+(i+1)%4,b+4+i) for i in range(4)]
            o=uvs(malha("teclas",vs,fs,arte(art,.48,poeira=.18)),lambda c:(c.x/L+.5,c.y/P+.5)); b=o.modifiers.new("b","BEVEL"); b.width,b.segments=.0006,2
        e=grupo(corpo_); e.location=(0,0,.016+ang*P/2); e.rotation_euler=(ang,0,0)
    return monta
def bobina_curva(L,C_,mat,y0,z0,sobe=.05,cai=.06):
    """Cupom que sai da impressora, sobe e tomba para a frente."""
    m=26; vs=[]
    for k in range(m+1):
        q=k/m; vs+=[(-L/2,y0-cai*q**2.1,z0+sobe*math.sin(q*2.0)),(L/2,y0-cai*q**2.1+.001*math.sin(q*7),z0+sobe*math.sin(q*2.0)+.0008*math.sin(q*9))]
    o=malha("cupom",vs,[(2*k,2*k+1,2*k+3,2*k+2) for k in range(m)],mat); uv=o.data.uv_layers.new()
    for l in o.data.loops: uv.data[l.index].uv=(l.vertex_index%2,1-(l.vertex_index//2)/m*.45)
def impressora(aberta=0.,cupom="cx_cupom"):
    """Impressora térmica de cupom de 80 mm, 145 x 197 x 146 mm: frente baixa, topo inclinado e tampa redonda atrás."""
    def monta():
        extrusao([(-.098,0),(.099,0),(.099,.062),(-.040,.062),(-.044,.100),(-.098,.092)],.145,PRETO,.004)
        def tampa():
            arco=[(.099-.046+.046*math.cos(a),.098+.046*math.sin(a)) for a in [i/10*math.pi/2 for i in range(11)]]
            extrusao([(.099,.0635)]+arco+[(-.034,.1165),(-.041,.1015),(-.0375,.0635)],.145,PRETO,.0025)
            if aberta:  # avesso da tampa: moldura, nervuras, rolete de borracha com engrenagem e o adesivo de aviso
                for x in (-.067,.067): caixa((x,.030,.0610),(.004,.128,.006),PRETO,.0008)
                caixa((0,.092,.0610),(.136,.004,.006),PRETO,.0008)
                for x in (-.036,0,.036): caixa((x,.040,.0620),(.0022,.098,.0034),PRETO,.0005)
                cil((0,-.0300,.0600),.0058,.108,liso("rolete",(.10,.10,.105),.7),(1,0,0),48); cil((0,-.0300,.0600),.0022,.134,INX,(1,0,0),24); cil((.0600,-.0300,.0600),.0085,.006,plastico("engrenagem",(.55,.54,.50),.5,.1),(1,0,0),18,.0003)
                girado(placa(.040,.026,arte("su_aviso",.5)),(.017,.058,.0601),(math.pi,0,0))
        if not aberta: tampa()
        else:
            e=grupo(tampa,(0,.099,.064)); e.rotation_euler=(-aberta,0,0); torno([(.0062,0),(.036,0),(.036,.079),(.0062,.079)],liso("bobina",(.80,.79,.75),.7),(-.0395,.030,.074),(1,0,0)); caixa((0,.030,.0605),(.120,.110,.004),GRAFITE,.001)
        caixa((0,-.0415,.1045),(.092,.006,.010),liso("fenda",(.004,.004,.004),.6),.001)
        for i in range(3): caixa((.055,-.066-.012*i,.0985+.0016*(-i)),(.006,.0035,.0016),luz_led("ledv",(.15,.9,.25),2.5) if i==0 else GRAFITE,.0005)
        if cupom: bobina_curva(.079,.15,arte(cupom,.55),-.040,.106)
    return monta
def cabo(pts,cor=(.02,.10,.42),r=.0028,nome="cabo"): return tubo(pts,r,liso(nome+str(cor),cor,.48),lados=16)

# --- luz e câmera de foto ---
def mundo(hdr="interior",forca=.5,sat=.4):
    for o in list(eixo.children):
        if o.type=="LIGHT": bpy.data.objects.remove(o)
    env.image=bpy.data.images.load(os.path.join(bpy.utils.resource_path("LOCAL"),"datafiles","studiolights","world",hdr+".exr")); hs.inputs["Saturation"].default_value=sat; n["Background"].inputs[1].default_value=forca
def foto(pos,alvo,lente,foco,abertura=4.,exposicao=-.3,contraste="AgX - Medium High Contrast",rola=0.):
    pos,alvo=Vector(pos),Vector(alvo); cam.location=pos; cam.rotation_euler=((alvo-pos).to_track_quat("-Z","Y")@__import__("mathutils").Quaternion((0,0,1),rola)).to_euler(); cam.data.lens=lente; cam.data.clip_start=.01
    cam.data.dof.use_dof=True; cam.data.dof.focus_distance=(Vector(foco)-pos).length; cam.data.dof.aperture_fstop=abertura; cam.data.dof.aperture_blades=7
    R=C.render; R.engine="CYCLES"; C.cycles.samples,C.cycles.use_denoising,C.cycles.max_bounces=AM,True,10; C.cycles.sample_clamp_indirect=4
    P=bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type="OPTIX"; P.get_devices()
    for d in P.devices: d.use=d.type=="OPTIX"
    C.cycles.device="GPU"; C.cycles.denoiser="OPTIX"; R.resolution_x,R.resolution_y=TAM,TAM*10//16; R.film_transparent=False
    C.view_settings.view_transform="AgX"; C.view_settings.look=contraste; C.view_settings.exposure=exposicao
    R.image_settings.file_format="PNG"; R.filepath=A[2]; bpy.ops.render.render(write_still=True)

# --- mercado ao fundo ---
def piso(z,esc=.60,cor=(.50,.485,.45)):
    """Porcelanato com rejunte e pano úmido."""
    s=No("piso"); b=s.n.new("ShaderNodeTexBrick"); b.offset=0; b.inputs["Scale"].default_value=1; b.inputs["Mortar Size"].default_value=.0022; b.inputs["Brick Width"].default_value=b.inputs["Row Height"].default_value=esc; b.inputs["Mortar Smooth"].default_value=.2; s.l.new(s.local,b.inputs["Vector"])
    g=s.ruido(1.4,8,.6,.8); c=s.mix(g,tuple(x*.82 for x in cor),cor); c=s.mix(b.outputs["Fac"],c,(.20,.19,.17)); caixa((0,3,z-.01),(16,16,.02),s.liga(cor=c,aspero=s.conta("ADD",s.conta("MULTIPLY",g,.30),.10),metal=0.),0)
def pacotes():
    d={k:tijolo(k) for k in ("alta_trad","alta_forte","mir_trad","mir_extra")}; d.update({k:almofada(k) for k in ("zefa_trad","zefa_forte")})
    d.update(cap_a=cartucho("cap_a",.128,.046,.099),sache=cartucho("sache",.104,.062,.128),filtro_a=cartucho("filtro_a",.132,.034,.151),filtro_b=cartucho("filtro_b",.132,.034,.151),leite=cartucho("cx_leite",.072,.072,.200),sabao=cartucho("cx_sabao",.150,.052,.195),biscoito=cartucho("cx_biscoito",.190,.062,.080)); return d
LARG=dict(leite=.076,sabao=.156,biscoito=.196,cap_a=.133,sache=.110,filtro_a=.137,filtro_b=.137,zefa_trad=.122,zefa_forte=.122); ALTP=dict(leite=.200,sabao=.196,biscoito=.081,cap_a=.100,sache=.129,filtro_a=.152,filtro_b=.152,zefa_trad=9,zefa_forte=9)
def gondola(PK,x0,x1,y,z0,niveis=5,passo=.36,sem=()):
    """Gôndola abastecida, frente para -y."""
    caixa(((x0+x1)/2,y+.44,z0+niveis*passo/2),(x1-x0,.02,niveis*passo+.1),BR,.002); nomes=[k for k in PK if k not in sem]
    for k in range(niveis):
        z=z0+.12+k*passo; caixa(((x0+x1)/2,y+.22,z-.012),(x1-x0,.44,.024),BR,.003); caixa(((x0+x1)/2,y-.002,z-.018),(x1-x0,.004,.042),BR,.001); x=x0+.02
        for q in range(int((x1-x0)/.095)): caixa((x0+.05+q*.12+random.uniform(-.02,.02),y-.0045,z-.018),(.07,.001,.032),liso("etq",(.62,.42,.05),.5),0) if q*.12<x1-x0-.1 and q%2 else None
        while x<x1-.2:
            p=random.choice(nomes); L_=LARG.get(p,.0985); A_=ALTP.get(p,.156)
            for _ in range(random.choice((3,4,5))):
                if x+L_>x1-.02: break
                for a in range(1 if A_>1 else max(1,int((passo-.06)/A_))):
                    for j in range(2): c,dx,dy=random.choice(PK[p]); por(c,x+L_/2-dx,y+.045+j*.08-dy+random.uniform(-.006,.006),z+a*A_,random.uniform(-.04,.04))
                x+=L_

def balcao(z,L=3.0,visor="cx_tela"):
    """Caixa completo: operador do lado -y, tampo no zero e chão em z."""
    LAM=liso("laminado",(.33,.335,.34),.5,0,.3)
    # balcão: moldura de inox, esteira, chapa do leitor e tampo
    caixa((-.10,.33,-.45),(L,.60,.80),LAM,.004)
    s=No("esteira"); g=s.ruido(3,8,.6,.5); s.relevo(s.ruido(420,2,.5),.5,.0005); p_=s.rampa(s.ruido(150,6,.7),(.60,0.),(.72,.35))
    EST=s.liga(cor=s.mix(p_,s.mix(g,(.016,.016,.017),(.032,.031,.030)),(.13,.12,.11)),aspero=s.conta("ADD",s.conta("MULTIPLY",g,.25),.42),metal=0.)
    caixa((-1.02,.33,-.006),(1.33,.455,.012),EST,.005)
    for y in (.082,.578): caixa((-1.02,y,-.004),(1.36,.036,.026),INX,.004)
    caixa((-.330,.33,-.0035),(.032,.49,.012),INX,.002)
    caixa((-.150,.33,-.004),(.318,.532,.012),INX,.0025)              # chapa em volta do leitor
    caixa((-.150,.300,.0030),(.275,.340,.006),inox("prato",.42),.003)  # prato da balança
    caixa((-.150,.290,.0063),(.128,.170,.0022),PRETO,.004); caixa((-.150,.290,.0070),(.110,.152,.0018),liso("vidro leitor",(.030,.004,.005),.09),.002)
    caixa((.76,.33,-.004),(1.48,.532,.012),INX,.003); caixa((-.10,.050,-.012),(3.0,.024,.032),INX,.005)
    # gaveta de dinheiro embaixo do tampo, com a fresta e o segredo
    caixa((.30,.022,-.092),(.42,.030,.105),GRAFITE,.003); caixa((.30,.0145,-.088),(.395,.022,.085),PRETO,.003); cil((.30,.003,-.088),.0095,.006,INX,(0,-1,0),32); caixa((.30,-.0005,-.088),(.0016,.002,.008),PRETO,0)
    for x in (-.52,.62): caixa((x,.0292,-.45),(.004,.002,.80),PRETO,0)
    # equipamento do caixa
    junto(tela(visor,.344,.194,1.25,altura=.135,incl=.16),(.235,.395,.002),.10)
    TK=[(x/11,y/6,1/11,1/6) for y in range(6) for x in range(11) if not (x==10 and y==5)]
    junto(teclado("cx_teclado",.205,.112,TK,GRAFITE),(.205,.175,.0),.05)
    junto(impressora(),(.545,.330,.002),-.22)
    # pin pad no pedestal
    def pin():
        extrusao([(-.080,0),(.080,0),(.080,.020),(-.080,.012)],.078,PRETO,.006); girado(placa(.052,.034,arte("cx_pin",.3,1.1,.3)),(0,.048,.0192),(.05,0,0))
        for i in range(12): caixa(((i%3-1)*.019,.008-(i//3)*.018,.0150),(.015,.012,.005),GRAFITE if i<9 else liso("t"+str(i),((.45,.02,.02),(.5,.36,.02),(.02,.30,.06))[i-9],.45),.0015)
    junto(pin,(.02,.500,.075),-.5,.45); cil((.02,.515,.035),.010,.085,PRETO); cil((.02,.515,.004),.040,.006,PRETO)

def cadeira(cor=(.030,.032,.036)):
    """Cadeira de escritório giratória, encosto virado para +y, chão no zero."""
    T=No("tecido"+str(cor)); w_=T.n.new("ShaderNodeTexWave"); w_.inputs["Scale"].default_value=220; T.l.new(T.local,w_.inputs["Vector"]); T.relevo(T.ruido(700,3),.5,.0006); T=T.liga(cor=T.mix(T.ruido(900,2),tuple(c*.7 for c in cor),tuple(c*1.6 for c in cor)),aspero=.88,metal=0.)
    def almof(t,pos,rot):
        o=caixa((0,0,0),t,T,.02); o.modifiers["b"].width=min(t)*.42; o.modifiers["b"].segments=6; girado(o,pos,rot)
    def monta():
        almof((.46,.44,.075),(0,0,.475),(.03,0,0)); almof((.42,.065,.40),(0,.235,.80),(-.14,0,0)); caixa((0,0,.43),(.20,.24,.025),PRETO,.004); tubo([(0,.10,.425),(0,.27,.44),(0,.285,.62),(0,.262,.76)],.016,PRETO); cil((0,0,.28),.025,.30,PRETO); cil((0,0,.35),.015,.2,INX)
        for i in range(5):
            a=i/5*6.283+.3; tubo([(0,0,.115),(.15*math.cos(a),.15*math.sin(a),.105),(.30*math.cos(a),.30*math.sin(a),.075)],.019,PRETO); cil((.30*math.cos(a),.30*math.sin(a),.028),.027,.045,PRETO,(-math.sin(a+.6),math.cos(a+.6),0),32,.004)
    return monta
if __name__=="__main__":
    mundo("interior",.35,.3); PK=pacotes()
    balcao(-.86); Z=-.86
    # cabos: a rede azul dá a volta na impressora e desce pelo furo do tampo
    cabo([(.27,.47,.17),(.29,.53,.10),(.36,.52,.008),(.41,.44,.004),(.425,.36,.004),(.445,.245,.004),(.56,.190,.004),(.68,.215,.004),(.72,.33,.004),(.70,.45,.004),(.735,.505,.002),(.74,.52,-.03)]); torno([(.017,.0),(.030,.0),(.029,.004),(.018,.005),(.017,-.01)],PRETO,(.74,.52,.002))
    cabo([(.21,.47,.16),(.20,.55,.09),(.27,.57,.006),(.45,.56,.005),(.66,.55,.005),(.745,.525,.004),(.745,.52,-.03)],(.012,.012,.013),.0032)
    cabo([(.33,.20,.008),(.375,.24,.004),(.385,.36,.004),(.36,.48,.004),(.44,.545,.004)],(.012,.012,.013),.0022)
    # o que a mão deixa em cima: recado colado, caderno das vendas, caneta e bobina de reserva
    girado(papel(.052,.052,arte("cx_postit",.7),-.004,12,.0006),(.372,.392,.172),(math.pi/2-.16,.05,.10))
    girado(papel(.115,.165,arte("cx_nota",.65),.006,20,.0012),(.445,.118,.0068),(0,0,-.16)); girado(caixa((0,0,0),(.117,.167,.004),liso("miolo",(.62,.60,.54),.8),.0008),(.445,.118,.0042),(0,0,-.16))
    def caneta(): cil((0,0,.0042),.0040,.118,plastico("cristal",(.55,.60,.66),.18,.05),(1,0,0),6,.0006); torno([(.0008,0),(.0040,.012),(.0042,.016)],liso("ponta",(.02,.05,.30),.4),(-.075,0,.0042),(1,0,0),32); cil((.050,0,.0042),.0050,.045,liso("tampa",(.012,.04,.28),.35),(1,0,0),32)
    junto(caneta,(.482,.110,.0100),1.1); torno([(.0062,0),(.038,0),(.038,.079),(.0062,.079)],liso("bobina",(.74,.73,.69),.75),(.66,.455,.002))
    # compra na esteira e no leitor
    def poe(k,x,y,z=0,g=0,t=0): c,dx,dy=random.choice(PK[k]); por(c,x-dx*math.cos(g)+dy*math.sin(g),y-dx*math.sin(g)-dy*math.cos(g),z,g,t)
    poe("leite",-.475,.42,0,.25); poe("leite",-.565,.455,0,-.12); poe("leite",-.50,.515,0,.05); poe("sabao",-.690,.33,0,.32); poe("alta_trad",-.455,.225,0,-.35); poe("mir_trad",-.02,.235,.006,.4); poe("filtro_b",-.83,.49,0,-.2); poe("mir_extra",-.79,.20,0,.5); poe("sache",-1.0,.40,0,.2); poe("zefa_forte",-1.05,.22,0,-.3)
    girado(caixote((.190,.062,.080),{"frente":arte("cx_biscoito",.3,coat=.3),"topo":arte("cx_biscoito",.3,coat=.3)},liso("roxo",(.05,.02,.25),.4)),(-.60,.16,0),(0,0,-.18))
    # loja atrás
    piso(Z); gondola(PK,-2.6,-.15,2.3,Z); gondola(PK,.75,3.4,2.5,Z); gondola(PK,-3.4,3.9,4.6,Z,6)
    caixa((0,6.2,.6),(16,.05,4),liso("parede",(.62,.60,.55),.7),0)
    for y,W in ((-.5,34),(1.4,46),(3.2,60)):
        for x in (-1.5,1.3): softbox((x+.2*y,y,1.95),1.25,.16,W,(1,.965,.90),(x*.9+.2*y,y+.1,0))
    eixo.rotation_euler=(0,0,0)
    foto((-.20,-.68,.60),(.035,.30,.128),30,(.20,.36,.2),2.6,-.15,"AgX - High Contrast",rola=.008)
