# Cena do cartão de vendas: a prateleira do café com tudo o que combina junto (garrafas, cápsula, sachê e filtros).
# Uso: blender -b --factory-startup -P tools/cena_cafe.py -- <largura> <amostras> <arquivo.png>
import sys, os; sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from oficina import *
A=sys.argv[sys.argv.index("--")+1:]; TAM,AM=int(A[0]),int(A[1]); random.seed(9)
def pacote(nome,cor,faixa,letra,metal=.12,asp=.24):
    """Plástico a vácuo com a estampa impressa: ela acompanha os vincos."""
    s=No(nome); q=s.n.new("ShaderNodeSeparateXYZ"); s.l.new(s.local,q.inputs[0]); x,z=q.outputs[0],q.outputs[2]
    dentro=lambda v,a,b: s.conta("MULTIPLY",s.conta("GREATER_THAN",v,a),s.conta("LESS_THAN",v,b))
    fx=dentro(z,-.034,.026); fio=s.conta("ADD",dentro(z,-.0385,-.0370),dentro(z,.029,.0305))
    c=s.mix(s.conta("MINIMUM",s.conta("ADD",fx,fio),1),cor,faixa); c=s.mix(s.rampa(s.ruido(9,4),(.4,0.),(.75,.25)),c,tuple(k*.6 for k in cor))
    a,b=s.ruido(26,3,.5,1.1),s.ruido(58,3,.5,.8); dobra=lambda n,l: s.rampa(s.conta("ABSOLUTE",s.conta("SUBTRACT",n,.5),0),(0.,1.),(l,0.))
    v1,v2=dobra(a,.045),dobra(b,.035)
    s.relevo(v1,.40,.0014); s.relevo(v2,.22,.0008); s.relevo(s.ruido(14,4,.55),.45,.004); s.relevo(s.ruido(420,3),.05,.0003)
    s.p.inputs["Coat Weight"].default_value=.35; s.p.inputs["Coat Roughness"].default_value=.12
    return s.liga(cor=c,aspero=s.conta("ADD",s.conta("MULTIPLY",a,.16),asp-.06),metal=metal),liso(nome+"t",letra,.35)
TRAD=pacote("trad",(.270,.012,.008),(.66,.56,.36),(.22,.010,.007)); FORTE=pacote("forte",(.070,.022,.009),(.50,.33,.14),(.055,.017,.007)); EXTRA=pacote("extra",(.010,.0095,.009),(.42,.25,.075),(.010,.0095,.009),.3)
FONTE=bpy.data.fonts.load("C:/Windows/Fonts/arialbd.ttf")
PAPEL=liso("papel",(.74,.70,.60),.62,0,.5); PR=liso("plastico preto",(.012,.0125,.013),.26,0,.25); BR=liso("aco pintado",(.50,.49,.46),.45,0,.35); TINTA=liso("tinta",(.02,.02,.02),.5)
def escrever(txt,tam,x,y,z,mat):
    cu=bpy.data.curves.new("e","FONT"); cu.body,cu.size,cu.align_x,cu.font=txt,tam,"CENTER",FONTE; l=bpy.data.objects.new("e",cu); C.collection.objects.link(l); cu.materials.append(mat); l.location=(x,y,z); l.rotation_euler=(math.pi/2,0,0); return l
def molde(monta):
    """Monta uma vez, guarda escondido e repete sem gastar memória."""
    antes=set(C.collection.objects); monta(); col=bpy.data.collections.new("m")
    for o in set(C.collection.objects)-antes: C.collection.objects.unlink(o); col.objects.link(o)
    return col
def por(col,x,y,z,g=0):
    e=bpy.data.objects.new("i",None); e.instance_type,e.instance_collection="COLLECTION",col; e.location,e.rotation_euler=(x,y,z),(0,0,g); C.collection.objects.link(e)
def tijolo(x,y,z,mats,g=0,frente=True,nome='',tam_nome=.0098):
    mat,tinta=mats
    def m():
        bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,.076)); o=bpy.context.object; o.scale=(.094,.060,.150); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        b=o.modifiers.new("b","BEVEL"); b.width,b.segments=.0065,3; s=o.modifiers.new("s","SUBSURF"); s.subdivision_type="SIMPLE"; s.levels=s.render_levels=6 if frente else 3
        for esc,f in ((.045,.0050),(.014,.0011)):
            tx=bpy.data.textures.new("t","CLOUDS"); tx.noise_scale,tx.noise_depth=esc,1; dp=o.modifiers.new("d","DISPLACE"); dp.texture,dp.strength,dp.mid_level,dp.texture_coords=tx,f,.5,"GLOBAL"
        fim(o,mat); a=caixa((0,-.003,.1525),(.086,.030,.0040),mat,.0016); a.rotation_euler.x=.12
        if frente:
            for txt,tam,h in (("CAFÉ",.0260,.0745),(nome,tam_nome,.0610),("TORRADO E MOÍDO",.0052,.0525),("500 g",.0085,.0335)):
                cu=bpy.data.curves.new("txt","FONT"); cu.body,cu.size,cu.align_x,cu.font=txt,tam,"CENTER",FONTE; cu.resolution_u=4; l=bpy.data.objects.new("txt",cu); C.collection.objects.link(l)
                bpy.context.view_layer.objects.active=l; bpy.ops.object.select_all(action="DESELECT"); l.select_set(True); bpy.ops.object.convert(target="MESH"); l=bpy.context.object
                l.data.materials.clear(); l.data.materials.append(tinta if h>.045 else PAPEL); l.location=(0,-.050,h); l.rotation_euler=(1.5708,0,0)
                rm=l.modifiers.new("sub","SUBSURF"); rm.subdivision_type="SIMPLE"; rm.levels=rm.render_levels=2
                w_=l.modifiers.new("w","SHRINKWRAP"); w_.target,w_.wrap_method,w_.offset=o,"PROJECT",.00035; w_.use_project_z=True; w_.use_negative_direction=True; w_.use_positive_direction=False
    e=grupo(m); e.location=(x,y,z); e.rotation_euler.z=g

# --- garrafa de pressão, o modelo de mesa mais comum: corpo que afina, bico na frente, botão e alça em arco ---
def corpo(nome,cor,metal,asp):
    s=No(nome); f=s.ruido(700,3,.6,0,(1,1,.02)); s.relevo(f,.07,.0002)
    s.p.inputs["Coat Weight"].default_value=.0 if metal>.9 else .7; s.p.inputs["Coat Roughness"].default_value=.06
    return s.liga(cor=s.mix(f,tuple(c*.88 for c in cor),cor),aspero=s.conta("ADD",s.conta("MULTIPLY",f,.12),asp-.06),metal=metal)
def garrafa(m):
    def monta():
        torno([(0,0),(.0545,0),(.0570,.0025),(.0575,.0080),(.0570,.0200),(.0562,.0215)],PR,lados=200)
        torno([(.0558,.0212),(.0560,.0225),(.0482,.2040),(.0480,.2060)],m,lados=240)
        torno([(.0484,.2050),(.0502,.2062),(.0506,.2100),(.0506,.2190),(.0496,.2205)],PR,lados=200)
        # cabeça: anéis que viram bico na frente (-y) e cúpula atrás
        vs,fs,na,nz=[],[],120,46; H=.0640
        for k in range(nz+1):
            q=k/nz; z=.2200+H*q; r=.0494*(1-.52*q**3.4); bico=.052*min(1,q/.09)**.7*max(0,1-(q/.80)**1.5) if q>0 else 0
            for i in range(na):
                a=i/na*2*math.pi; c=max(0,-math.sin(a)); vs.append((r*math.cos(a)*(1-.10*q*c),r*math.sin(a)-bico*c**3.2,z-(.010*c**3*(1-q)*(bico>0))))
            if k: fs+=[((k-1)*na+i,(k-1)*na+(i+1)%na,k*na+(i+1)%na,k*na+i) for i in range(na)]
        fs+=[tuple(range(nz*na,(nz+1)*na))]; malha("cabeca",vs,fs,PR)
        torno([(0,.0075),(.0150,.0072),(.0178,.0050),(.0182,0)],PR,(0,.004,.2838),lados=120); torno([(.0190,0),(.0200,.0010),(.0212,0)],PR,(0,.004,.2838),lados=120)
        tubo([(0,-.0880,.2300),(0,-.0885,.2250),(0,-.0885,.2190)],.0052,PR)
        for s in (-1,1): cil((s*.0510,.006,.2150),.0088,.0070,PR,(1,0,0),64,.0014)
        o=tubo([(-.0550,.006,.2120),(-.0565,.006,.2500),(-.0560,.006,.2900),(-.0420,.006,.3230),(0,.006,.3330),(.0420,.006,.3230),(.0560,.006,.2900),(.0565,.006,.2500),(.0550,.006,.2120)],.0036,PR,lados=32); o.scale.y=2.4; o.location.y=-.0084
    return molde(monta)
CORES=[garrafa(corpo("inox",(.60,.60,.59),1.,.27)),garrafa(corpo("vermelha",(.38,.012,.012),.35,.26)),garrafa(corpo("cobre",(.62,.300,.200),1.,.28)),garrafa(corpo("preta",(.012,.012,.013),.2,.22)),garrafa(corpo("azul",(.012,.060,.165),.45,.26))]
# --- caixas de papelão: cápsula, sachê e filtro de papel ---
def cartao(nome,c): m=liso(nome,c,.34,0,.15); m.node_tree.nodes["Principled BSDF"].inputs["Coat Weight"].default_value=.25; return m
CREME,CAFE=cartao("creme",(.78,.72,.60)),cartao("cafe",(.075,.028,.013))
def caixinha(L,P,H,base_,faixa,linhas,desenho=None):
    def monta():
        caixa((0,0,H/2),(L,P,H),base_,.0011); fx=[caixa((0,-P/2-.0002,H*.30),(L*.998,.0005,H*.34),faixa,0)]
        fx+=[caixa((s*(L/2+.0001),0,H*.30),(.0005,P*.99,H*.34),faixa,0) for s in (-1,1)]
        for o in fx:
            for q in o.data.polygons: q.use_smooth=False
        caixa((0,0,H+.0001),(L*.96,.0006,.0004),TINTA,0)
        for txt,tam,z,mt in linhas: escrever(txt,tam,0,-P/2-.0009,H*z,mt)
        if desenho: desenho(-P/2-.0007,H)
    return molde(monta)
def capsulas(y,H):
    for k,c in enumerate(((.46,.27,.09),(.30,.012,.010),(.02,.02,.02))): torno([(0,0),(.0062,0),(.0095,.0150),(.0112,.0152),(.0112,.0164),(0,.0164)],escovado(f"cap{k}{H}",c,.3),((k-1)*.030,y-.004,H*.555),lados=64)
def envelopes(y,H):
    for k in range(3): o=caixa(((k-1)*.017,y-.0004-k*.0004,H*.665),(.020,.0006,.030),PAPEL if k%2 else CREME,.0002); o.rotation_euler.y=(k-1)*.22
def cone(y,H): malha("cone",[(-.036,y-.0004,H*.80),(.036,y-.0004,H*.80),(.013,y-.0004,H*.50),(-.013,y-.0004,H*.50)],[(0,1,2,3)],PAPEL); malha("cafe",[(-.028,y-.0008,H*.72),(.028,y-.0008,H*.72),(.013,y-.0008,H*.52),(-.013,y-.0008,H*.52)],[(0,1,2,3)],CAFE)
CAPS=[caixinha(.128,.045,.098,b,f,((n,.0125,.355,CREME),("10 CÁPSULAS",.0068,.225,CREME)),capsulas) for b,f,n in ((CREME,cartao("roxo",(.115,.018,.090)),"CÁPSULA"),(CREME,cartao("verde",(.012,.105,.060)),"CÁPSULA"))]
SACHE=caixinha(.104,.060,.128,cartao("laranja",(.62,.200,.030)),CAFE,(("SACHÊ",.0190,.335,CREME),("CAFÉ SOLÚVEL",.0072,.215,CREME)),envelopes)
FILTRO=[caixinha(.132,.034,.150,cartao("branco",(.80,.79,.75)),f,(("FILTRO DE PAPEL",.0112,.345,CREME),(n,.0150,.180,CREME)),cone) for f,n in ((cartao("marinho",(.012,.040,.130)),"103"),(cartao("vinho",(.200,.012,.018)),"102"))]
# coador de pano: aro de arame, cabo de madeira e cone de flanela
def coador():
    s=No("flanela"); g=s.ruido(1600,3,.7); s.relevo(g,.5,.0004); s.relevo(s.ruido(24,4),.5,.004); FL=s.liga(cor=s.mix(g,(.70,.64,.52),(.82,.77,.66)),aspero=.95,metal=0.)
    pts=[(.0480*(1-q)**.72+.0015,-.150*q) for q in [k/40 for k in range(41)]]; n=len(pts); vs,fs,la=[],[],160
    for i in range(la):
        a=i/la*2*math.pi
        for k,(r,z) in enumerate(pts): q=k/40; rr=r*(1+.10*math.sin(5*a+1)*q*(1-q)*3+.05*math.sin(11*a)*q*(1-q)*3); vs.append((rr*math.cos(a),rr*math.sin(a)*.62,z))
        fs+=[(i*n+k,((i+1)%la)*n+k,((i+1)%la)*n+k+1,i*n+k+1) for k in range(n-1)]
    o=malha("cone",vs,fs,FL); o.modifiers.new("s","SOLIDIFY").thickness=.0014
    tubo([(.0485*math.cos(q/24*2*math.pi),.0485*.62*math.sin(q/24*2*math.pi),.001) for q in range(24)],.0016,INOX(),True)
    tabua((0,.080,.002),(0,1,0),(1,0,0),(.100,.012,.012),madeira("cabo",(.50,.30,.14),(.36,.20,.085),.003,(.02,-.05),onda_=.01),.004)
    for s in (0,): caixa((0,-.0335,-.040),(.040,.0006,.050),cartao("etq",(.012,.105,.060)),.0002); escrever("COADOR",.0082,0,-.0345,-.034,CREME); escrever("DE PANO",.0066,0,-.0345,-.045,CREME)
COADOR=molde(coador)
# --- gôndola ---
Y=-.150
def nivel(z,nomes=()):
    caixa((0,.07,z-.011),(3.2,.46,.022),BR,.003); caixa((0,Y-.012,z-.014),(3.2,.006,.044),liso(f"trilho{z}",(.52,.51,.48),.3),.0015)
    for x,a,b in nomes:
        caixa((x,Y-.0160,z-.014),(.088,.0016,.036),PAPEL,.0004); escrever(a,.0080,x,Y-.0172,z-.0085,TINTA); escrever(b,.0062,x,Y-.0172,z-.0160,TINTA)
        for i in range(24): caixa((x-.028+i*.0024,Y-.0172,z-.0240),(random.choice((.0006,.0011,.0016)),.0004,.0075),TINTA,0)
nivel(0,((-.555,"CAFÉ TRADICIONAL","500 G"),(-.330,"CAFÉ EXTRAFORTE","500 G"),(-.040,"GARRAFA TÉRMICA","PRESSÃO 1 L"),(.285,"CAFÉ EM CÁPSULA","10 UN"),(.480,"CAFÉ EM SACHÊ","50 UN"),(.640,"FILTRO DE PAPEL","30 UN")))
nivel(.455,((-.42,"CAFÉ FORTE","500 G"),(.05,"CAFÉ TRADICIONAL","500 G"),(.50,"CAFÉ EXTRAFORTE","500 G"))); nivel(-.330)
caixa((0,.305,.15),(3.2,.01,2.2),BR,.001)
TIPOS=dict(T=("TRADICIONAL",TRAD,.0098),F=("FORTE",FORTE,.0125),E=("EXTRAFORTE",EXTRA,.0104))
MOL={k:[molde(lambda: tijolo(random.uniform(-.0,.0)+v*.37,0,0,m,0,True,n,tn)) for v in range(2)] for k,(n,m,tn) in TIPOS.items()}
def fila(tipo,x,z,fundo=4):
    for j in range(fundo): v=random.randint(0,1); por(MOL[tipo][v],x-v*.37+random.uniform(-.002,.002),Y+.048+j*.070+random.uniform(-.005,.003),z,random.uniform(-.0,.0))
for x,tp in zip((-.690,-.592,-.494,-.392,-.294),"TTTEE"): fila(tp,x,0); fila("TTTEE"["TTTEE".index(tp)] if x<-.45 else "F",x,.1545)
for k,x in enumerate((-.205,-.090,.025,.140)):
    por(CORES[(1,0,2,4)[k]],x,Y+.112,0,-.62+random.uniform(-.05,.05)); por(CORES[(3,2,0,1)[k]],x+.004,Y+.255,0,-.62)
for a in range(3):
    for j in range(4): por(CAPS[a%2],.285,Y+.032+j*.048,a*.0985,random.uniform(-.02,.02))
for a in range(2):
    for j in range(3): por(SACHE,.425,Y+.040+j*.064,a*.1285,random.uniform(-.02,.02)); por(SACHE,.533,Y+.040+j*.064,a*.1285,random.uniform(-.02,.02))
for a in range(1):
    for j in range(5): por(FILTRO[0],.660,Y+.026+j*.037,0,random.uniform(-.015,.015)); por(FILTRO[1],.660,Y+.026+j*.037,.1505,random.uniform(-.015,.015))
for x in (.300,.415): por(COADOR,x,Y+.034,.4180,random.uniform(-.10,.10))
for i in range(-8,9):
    tp="F" if i<-1 else "T" if i<3 else "E"; fila(tp,i*.0985,.455,3); fila("TFE"[(i+8)//6 if i<9 else 2],i*.0985,-.330,3)
# --- luz de mercado e lente de foto ---
for o in list(eixo.children):
    if o.type=="LIGHT": bpy.data.objects.remove(o)
softbox((-.7,-1.9,2.1),3.0,.18,150,(1,.92,.82),(0,0,.12)); softbox((1.0,-2.3,1.9),3.0,.18,95,(1,.95,.88),(0,0,.12)); softbox((-2.0,-1.1,.5),.6,1.4,24,(.86,.92,1),(0,0,.15))
n["Background"].inputs[1].default_value=.30
camera(1.40,(.030,Y,.178),4,2.2); cam.data.dof.focus_distance=2.2-.02; cam.data.dof.aperture_fstop=3.2; eixo.rotation_euler=(0,0,.16)
R=C.render; R.engine="CYCLES"; C.cycles.samples,C.cycles.use_denoising,C.cycles.max_bounces=AM,True,10; C.cycles.sample_clamp_indirect=4
P=bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type="OPTIX"; P.get_devices()
for d in P.devices: d.use=d.type=="OPTIX"
C.cycles.device="GPU"; C.cycles.denoiser="OPTIX"; R.resolution_x,R.resolution_y=TAM,TAM*10//16
C.view_settings.view_transform="AgX"; C.view_settings.look="AgX - Medium High Contrast"; C.view_settings.exposure=-.62
R.image_settings.file_format="PNG"; R.filepath=A[2]; bpy.ops.render.render(write_still=True)
