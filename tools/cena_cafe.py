# Cena do cartão de vendas: gôndola de mercado com o café e tudo o que combina com ele. Marcas inventadas.
# Uso: blender -b --factory-startup -P tools/cena_cafe.py -- <largura> <amostras> <arquivo.png> <pasta das embalagens>
import sys, os; sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from oficina import *
A=sys.argv[sys.argv.index("--")+1:]; TAM,AM,EMB=int(A[0]),int(A[1]),A[3]; random.seed(11)
def molde(monta):
    """Monta uma vez, guarda escondido e repete sem gastar memória."""
    antes=set(C.collection.objects); monta(); col=bpy.data.collections.new("m")
    for o in set(C.collection.objects)-antes: C.collection.objects.unlink(o); col.objects.link(o)
    return col
def por(col,x,y,z,g=0,tomba=0):
    e=bpy.data.objects.new("i",None); e.instance_type,e.instance_collection="COLLECTION",col; e.location,e.rotation_euler=(x,y,z),(tomba,0,g); C.collection.objects.link(e)
def impresso(nome,asp,L=None,H=None,P=None,vinco=0.,coat=.15):
    """Arte impressa. Com L e H, a frente recebe a arte e as laterais continuam as faixas; sem eles, usa o UV da malha."""
    s=No(nome+str(asp)+str(L)); im=s.n.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(os.path.join(EMB,nome+".jpg"),check_existing=True); im.extension="EXTEND"
    if L:
        q=s.n.new("ShaderNodeSeparateXYZ"); s.l.new(s.local,q.inputs[0]); g=s.n.new("ShaderNodeTexCoord"); m=s.n.new("ShaderNodeSeparateXYZ"); s.l.new(g.outputs["Normal"],m.inputs[0])
        lado=s.conta("GREATER_THAN",s.conta("ABSOLUTE",m.outputs[0],0),.7); u=s.conta("ADD",s.conta("DIVIDE",q.outputs[0],L*1.01),.5); u2=s.conta("ADD",s.conta("MULTIPLY",q.outputs[1],.25),.028)
        w=s.conta("ADD",s.conta("MULTIPLY",u,s.conta("SUBTRACT",1,lado)),s.conta("MULTIPLY",u2,lado)); k=s.n.new("ShaderNodeCombineXYZ"); s.l.new(w,k.inputs[0]); s.l.new(s.conta("ADD",s.conta("DIVIDE",q.outputs[2],H*1.01),.5),k.inputs[1]); s.l.new(k.outputs[0],im.inputs["Vector"])
    a=s.ruido(20,3,.5,.9)
    if vinco:
        dobra=lambda n_,l_: s.rampa(s.conta("ABSOLUTE",s.conta("SUBTRACT",n_,.5),0),(0.,1.),(l_,0.))
        s.relevo(dobra(a,.05),.30*vinco,.0012); s.relevo(dobra(s.ruido(46,3,.5,.8),.04),.16*vinco,.0007); s.relevo(s.ruido(13,3,.5),.40*vinco,.0035)
    s.p.inputs["Coat Weight"].default_value=coat; s.p.inputs["Coat Roughness"].default_value=.22; s.p.inputs["Specular IOR Level"].default_value=.4
    return s.liga(cor=im.outputs["Color"],aspero=s.conta("ADD",s.conta("MULTIPLY",a,.14),asp-.07),metal=0.)
PR=liso("plastico preto",(.020,.020,.021),.42,0,.5); BR=liso("aco pintado",(.58,.57,.54),.5,0,.4); ROT=impresso("rotulo",.45,coat=.05)
def tijolo(arte):
    """Pacote a vácuo de 500 g."""
    m=impresso(arte,.33,.094,.150,vinco=1.,coat=.22)
    def monta(v):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(v*.31,v*.17,.076)); o=bpy.context.object; o.scale=(.094,.060,.150); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        b=o.modifiers.new("b","BEVEL"); b.width,b.segments=.0065,3; s=o.modifiers.new("s","SUBSURF"); s.subdivision_type="SIMPLE"; s.levels=s.render_levels=5
        for esc,f in ((.050,.0052),(.016,.0011)):
            tx=bpy.data.textures.new("t","CLOUDS"); tx.noise_scale,tx.noise_depth=esc,1; dp=o.modifiers.new("d","DISPLACE"); dp.texture,dp.strength,dp.mid_level,dp.texture_coords=tx,f,.5,"GLOBAL"
        fim(o,m); q=caixa((v*.31,v*.17-.003,.1530),(.085,.026,.0042),m,.0016); q.rotation_euler.x=.14
    return [(molde(lambda: monta(v)),v*.31,v*.17) for v in range(3)]
def almofada(arte):
    """Pacote de almofada: estufado no meio, com solda dentada em cima e embaixo."""
    m=impresso(arte,.30,vinco=.8,coat=.28); W,H,T=.118,.190,.031
    def monta(v):
        rnd=random.Random(v+40); fa=[rnd.uniform(0,6.28) for _ in range(6)]; nx,nz=44,64
        for lado in (-1,1):
            vs,fs=[],[]
            for k in range(nz+1):
                for i in range(nx+1):
                    a,b=i/nx*2-1,k/nz*2-1; e=max(0,1-abs(a)**3.2)**.62*max(0,1-abs(b)**5)**.8; ap=1-.055*e*(1-abs(a)*.3)
                    ruga=.0016*math.sin(a*19+fa[0])*max(0,abs(b)-.55)*2.2+.0012*math.sin(b*9+a*5+fa[1])*e+.0010*math.sin(a*11-b*7+fa[2])*e
                    dente=.0010*math.sin(k*3.14)*(abs(b)>.94); vs.append((a*W/2*ap,lado*(T*e+.0004+ruga)+.0030*math.sin(b*1.4+fa[3]),H/2+b*H/2*(1-.012*e)+dente))
            for k in range(nz):
                for i in range(nx): q=k*(nx+1)+i; f_=(q,q+1,q+nx+2,q+nx+1); fs.append(f_ if lado<0 else f_[::-1])
            o=malha("almofada",vs,fs,m); uv=o.data.uv_layers.new()
            for l in o.data.loops: i_,k_=l.vertex_index%(nx+1),l.vertex_index//(nx+1); uv.data[l.index].uv=(i_/nx,k_/nz)
    return [(molde(lambda: monta(v)),0,0) for v in range(3)]
def cartucho(arte,L,P,H): m=impresso(arte,.36,L,H,coat=.12); return [(molde(lambda: caixa((0,0,H/2),(L,P,H),m,.0009)),0,0)]
# --- garrafa de pressão, o modelo de mesa mais comum: corpo que afina, bico na frente, botão e alça em arco ---
def corpo(nome,cor,metal,asp):
    s=No(nome); f=s.ruido(700,3,.6,0,(1,1,.02)); s.relevo(f,.07,.0002)
    s.p.inputs["Coat Weight"].default_value=.0 if metal>.9 else .18; s.p.inputs["Coat Roughness"].default_value=.28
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
        vs,fs=[],[]
        for k in range(25):
            a=-math.pi/2+(k/24-.5)*1.15
            for z in (.072,.132): r=.0560-(.0560-.0482)*(z-.0225)/.1815+.0004; vs.append((r*math.cos(a),r*math.sin(a),z))
            if k: fs.append((2*k-2,2*k,2*k+1,2*k-1))
        o=malha('rotulo',vs,fs,ROT); uv=o.data.uv_layers.new()
        for l in o.data.loops: uv.data[l.index].uv=((l.vertex_index//2)/24,l.vertex_index%2)
    return molde(monta)
INOX_=corpo("inox",(.55,.55,.54),1.,.40)
CORES=[garrafa(INOX_),garrafa(corpo("vermelha",(.33,.016,.016),0.,.42)),garrafa(corpo("azul",(.018,.055,.150),0.,.42)),garrafa(corpo("preta",(.022,.022,.023),0.,.42)),garrafa(corpo("cobre",(.50,.255,.170),1.,.42))]
PK={k:tijolo(k) for k in ("alta_trad","alta_forte","mir_trad","mir_extra")}; PK.update({k:almofada(k) for k in ("zefa_trad","zefa_forte")})
PK.update(cap_a=cartucho("cap_a",.128,.046,.099),cap_b=cartucho("cap_b",.128,.046,.099),sache=cartucho("sache",.104,.062,.128),filtro_a=cartucho("filtro_a",.132,.034,.151),filtro_b=cartucho("filtro_b",.132,.034,.151),pano=cartucho("pano",.108,.050,.151))
Y=-.150
def fila(k,x,z,passo,fundo,alt=0,n_=1,falta=0,y0=.034):
    """Uma frente do produto: fila para o fundo, empilhada n_ vezes, com a folga de quem repõe na mão."""
    for a in range(n_):
        rec=falta if a==n_-1 else 0
        for j in range(rec,fundo): c,dx,dy=random.choice(PK[k]); g=random.uniform(-.045,.045); por(c,x-dx*math.cos(g)+dy*math.sin(g)+random.uniform(-.003,.003),Y+y0+j*passo-dy*math.cos(g)-dx*math.sin(g)+random.uniform(-.004,.005),z+a*alt,g)
TAG=[impresso(f"tag{i}",.35,coat=.4) for i in range(8)]; TRI=liso("trilho",(.70,.69,.66),.35)
def etiqueta(i,x,z):
    o=malha("tag",[(x-.047,Y-.0205,z-.036),(x+.047,Y-.0205,z-.036),(x+.047,Y-.0190,z+.0019),(x-.047,Y-.0190,z+.0019)],[(0,1,2,3)],TAG[i]); uv=o.data.uv_layers.new()
    for l,q in zip(o.data.loops,((0,0),(1,0),(1,1),(0,1))): uv.data[l.index].uv=q
def nivel(z,tags=()):
    caixa((0,.07,z-.012),(3.4,.46,.024),BR,.003); caixa((0,Y-.0165,z-.017),(3.4,.003,.044),TRI,.001); caixa((0,Y-.0195,z+.0035),(3.4,.007,.0025),TRI,.0008); caixa((0,Y-.0195,z-.0375),(3.4,.007,.0025),TRI,.0008)
    for i,x in tags: etiqueta(i,x,z)
T_="alta_trad","alta_forte","zefa_trad","zefa_forte","mir_trad","mir_extra"
nivel(0,((0,-.600),(0,-.400),(3,-.110),(3,.095),(4,.300),(5,.440),(6,.590),(7,.735))); nivel(.405,((1,-.62),(1,-.24),(2,.17),(2,.52))); nivel(-.395,((2,-.55),(2,-.12),(6,.40)))
for z in (-.8,): nivel(z)
# painel do fundo, com furos
caixa((0,.300,0),(3.4,.01,2.6),BR,.001)
# altura dos olhos: café, garrafa ao lado, cápsula, sachê, filtro e coador
for k,x in (("alta_trad",-.700),("alta_trad",-.602),("alta_trad",-.504),("alta_forte",-.405),("alta_forte",-.307)): fila(k,x,0,.068,5,.156,2,falta=1 if x in (-.504,) else 0)
for k,x in enumerate((-.200,-.082,.036,.154)):
    por(CORES[(1,0,2,3)[k]],x,Y+.092+random.uniform(-.006,.006),0,-.50+random.uniform(-.16,.12)); por(CORES[(1,0,2,3)[k]],x+.004,Y+.222,0,-.5+random.uniform(-.2,.2))
fila("cap_a",.300,0,.049,6,.0995,2,y0=.028); fila("cap_b",.300,.199,.049,6,y0=.030)
fila("sache",.428,0,.066,5,.1285,2,falta=0,y0=.036)
fila("filtro_a",.560,0,.037,9,.1515,1,y0=.022); fila("filtro_b",.560,.1515,.037,8,.1515,1,falta=1,y0=.024)
fila("pano",.692,0,.054,5,.1515,2,falta=0,y0=.030); fila("pano",.806,0,.054,5,.1515,2,y0=.030)
# prateleira de cima e de baixo
for i in range(7): fila("zefa_trad" if i<4 else "zefa_forte",-.780+i*.122,.405,.064,4,y0=.040)
for i in range(8): fila("mir_trad" if i<4 else "mir_extra",.100+i*.0985,.405,.068,4,.156,1)
for i in range(6): fila("mir_extra" if i<3 else "mir_trad",-.76+i*.0985,-.395,.068,5,.156,2)
for i in range(4): fila("zefa_forte",-.130+i*.122,-.395,.064,5,y0=.040)
for i in range(4): fila("filtro_a" if i%2 else "filtro_b",.370+i*.135,-.395,.037,9,.1515,2,y0=.022)
# --- luz de mercado: lâmpadas compridas no teto, muito rebatimento e pouca sombra dura ---
for o in list(eixo.children):
    if o.type=="LIGHT": bpy.data.objects.remove(o)
for y,W in ((-.9,46),(-2.1,64)):
    for x in (-1.5,1.2): softbox((x,y,1.75),1.25,.14,W,(1,.965,.90),(x*.4,.1,-.3))
softbox((0,-2.6,.1),3.2,1.6,20,(.93,.96,1),(0,0,0)); n["Background"].inputs[1].default_value=.30; hs.inputs["Saturation"].default_value=0
camera(1.46,(.022,Y,.152),7,1.75); cam.data.dof.focus_distance=1.73; cam.data.dof.aperture_fstop=9; eixo.rotation_euler=(0,0,.10)
R=C.render; R.engine="CYCLES"; C.cycles.samples,C.cycles.use_denoising,C.cycles.max_bounces=AM,True,10; C.cycles.sample_clamp_indirect=4
P=bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type="OPTIX"; P.get_devices()
for d in P.devices: d.use=d.type=="OPTIX"
C.cycles.device="GPU"; C.cycles.denoiser="OPTIX"; R.resolution_x,R.resolution_y=TAM,TAM*10//16
C.view_settings.view_transform="AgX"; C.view_settings.look="AgX - High Contrast"; C.view_settings.exposure=-.55
R.image_settings.file_format="PNG"; R.filepath=A[2]; bpy.ops.render.render(write_still=True)
