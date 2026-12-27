# Oficina: materiais, formas, luz e câmera das peças do cartão de demonstrações. Tudo em metros, no tamanho real.
# Quem usa é tools/pecas.py.
import bpy, math, random, os
from mathutils import Vector, Matrix, noise
bpy.ops.wm.read_factory_settings(use_empty=True)
C = bpy.context.scene
random.seed(7)

class No:
    """Atalho para montar nós de material."""
    def __init__(s, nome):
        s.m = bpy.data.materials.new(nome); s.m.use_nodes = True
        s.n, s.l = s.m.node_tree.nodes, s.m.node_tree.links
        s.p = s.n["Principled BSDF"]
        s.local = s.n.new("ShaderNodeTexCoord").outputs["Object"]
        # cada peça tira a textura de um lugar diferente, e a textura anda junto com ela
        o, k = s.n.new("ShaderNodeObjectInfo"), s.n.new("ShaderNodeVectorMath"); k.operation = "ADD"
        s.l.new(s.local, k.inputs[0]); s.l.new(s.conta("MULTIPLY", o.outputs["Random"], 7), k.inputs[1]); s.pos = k.outputs[0]
    def ruido(s, esc, det=8, rug=.6, dist=0, estica=None):
        r = s.n.new("ShaderNodeTexNoise")
        r.inputs["Scale"].default_value, r.inputs["Detail"].default_value = esc, det
        r.inputs["Roughness"].default_value, r.inputs["Distortion"].default_value = rug, dist
        v = s.pos
        if estica:
            m = s.n.new("ShaderNodeMapping"); m.inputs["Scale"].default_value = estica
            s.l.new(s.pos, m.inputs["Vector"]); v = m.outputs["Vector"]
        s.l.new(v, r.inputs["Vector"]); return r.outputs["Fac"]
    def rampa(s, fac, *pts):
        r = s.n.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
        while len(e) < len(pts): e.new(.5)
        for x, (p, c) in zip(e, pts):
            x.position = p; x.color = (*c, 1) if isinstance(c, tuple) else (c, c, c, 1)
        s.l.new(fac, r.inputs["Fac"]); return r.outputs["Color"]
    def mix(s, fac, a, b, modo="MIX"):
        x = s.n.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = modo
        for k, v in (("Factor", fac), ("A", a), ("B", b)):
            i = [q for q in x.inputs if q.name == k and (q.type == "RGBA" or k == "Factor" and q.type == "VALUE")][0]
            if hasattr(v, "links") or hasattr(v, "is_linked"): s.l.new(v, i)
            else: i.default_value = v if k == "Factor" else (*v, 1)
        return [o for o in x.outputs if o.type == "RGBA"][0]
    def conta(s, op, a, b):
        x = s.n.new("ShaderNodeMath"); x.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: s.l.new(v, x.inputs[i])
        return x.outputs[0]
    def quina(s, raio=.0022):
        """Máscara das quinas: compara a normal com a normal arredondada."""
        b = s.n.new("ShaderNodeBevel"); b.samples = 6; b.inputs["Radius"].default_value = raio
        g = s.n.new("ShaderNodeNewGeometry"); d = s.n.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"
        s.l.new(b.outputs[0], d.inputs[0]); s.l.new(g.outputs["Normal"], d.inputs[1])
        return s.conta("SUBTRACT", 1, d.outputs["Value"])
    def relevo(s, alt, forca, dist):
        b = s.n.new("ShaderNodeBump"); b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = forca, dist
        s.l.new(alt, b.inputs["Height"])
        ult = getattr(s, "ultimo", None)
        if ult: s.l.new(ult, b.inputs["Normal"])
        s.ultimo = b.outputs["Normal"]; s.l.new(s.ultimo, s.p.inputs["Normal"])
    def liga(s, **k):
        for a, v in k.items():
            i = s.p.inputs[{"cor": "Base Color", "aspero": "Roughness", "metal": "Metallic"}[a]]
            if isinstance(v, (int, float)): i.default_value = v
            elif isinstance(v, tuple): i.default_value = (*v, 1)
            else: s.l.new(v, i)
        return s.m

def aco(nome, calor=False):
    s = No(nome)
    grande, medio, fino = s.ruido(6, 12, .55, 0, (1, 1, .35)), s.ruido(75, 10, .72, .2), s.ruido(420, 4, .6)
    risco = s.ruido(150, 3, .5, 0, (1, 1, .03)); risco2 = s.ruido(170, 3, .5, 0, (.04, 1, 1))
    carepa = s.rampa(grande, (.3, (.135, .146, .163)), (.5, (.172, .182, .197)), (.72, (.215, .22, .226)))
    cor = s.mix(s.rampa(s.ruido(230, 8, .75, .3), (.50, 0.), (.66, .55)), carepa, (.30, .30, .295))
    ferr = s.conta("MULTIPLY", s.rampa(s.ruido(38, 14, .8, .3), (.60, 0.), (.70, .9)), s.rampa(medio, (.4, 0.), (.6, 1.)))
    cor = s.mix(ferr, cor, (.20, .085, .035))
    marcas = s.conta("ADD", s.rampa(risco, (.70, 0.), (.74, .8)), s.rampa(risco2, (.71, 0.), (.75, .7)))
    borda = s.rampa(s.conta("ADD", s.quina(), s.conta("MULTIPLY", s.conta("SUBTRACT", medio, .5), .22)), (.12, 0.), (.42, .75))
    clara = s.conta("MAXIMUM", s.conta("MULTIPLY", marcas, .4), borda)
    cor = s.mix(clara, cor, (.62, .61, .59))
    asp = s.conta("ADD", s.conta("MULTIPLY", medio, .5), s.conta("MULTIPLY", grande, .24))
    asp = s.conta("SUBTRACT", s.conta("ADD", asp, s.conta("MULTIPLY", ferr, .4)), s.conta("MULTIPLY", clara, .1))
    if calor:  # aço lixado e queimado pela solda, em faixas de cor
        sep = s.n.new("ShaderNodeSeparateXYZ"); s.l.new(s.local, sep.inputs[0])
        d = s.conta("ADD", s.conta("SUBTRACT", sep.outputs[0], .0015), s.conta("MULTIPLY", s.conta("SUBTRACT", s.ruido(28, 4), .5), .018))
        t = s.conta("DIVIDE", d, .06)
        tinta = s.rampa(t, (.10, (.20, .20, .21)), (.24, (.075, .11, .20)), (.36, (.16, .085, .17)), (.50, (.34, .20, .085)), (.66, (.42, .38, .31)), (.9, (.42, .41, .40)))
        zona = s.rampa(t, (.78, 1.), (1., 0.))
        lixa = s.ruido(500, 2, .5, 0, (1, .05, .05))
        cor = s.mix(zona, cor, s.mix(s.rampa(lixa, (.4, 0.), (.62, .35)), tinta, (.55, .54, .52)))
        asp = s.conta("ADD", s.conta("MULTIPLY", asp, s.conta("SUBTRACT", 1, zona)), s.conta("MULTIPLY", zona, .3))
    s.relevo(medio, .3, .0008); s.relevo(fino, .35, .0004)
    return s.liga(cor=cor, aspero=asp, metal=s.conta("SUBTRACT", .92, s.conta("MULTIPLY", ferr, .85)))

def zinco():
    s = No("zinco"); m, f = s.ruido(130, 6, .65), s.ruido(900, 3)
    cor = s.mix(s.rampa(m, (.4, 0.), (.66, 1.)), (.56, .55, .50), (.40, .40, .39))
    cor = s.mix(s.rampa(s.quina(.0012), (.05, 0.), (.22, .6)), cor, (.74, .73, .70))
    s.relevo(m, .25, .0004); s.relevo(f, .15, .0002)
    return s.liga(cor=cor, aspero=s.conta("ADD", s.conta("MULTIPLY", m, .35), .2), metal=1.)

def solda():
    s = No("solda"); m = s.ruido(260, 6, .65)
    cor = s.rampa(m, (.32, (.13, .12, .12)), (.55, (.34, .32, .30)), (.75, (.50, .47, .42)))
    s.relevo(m, .35, .0006)
    return s.liga(cor=cor, aspero=s.conta("ADD", s.conta("MULTIPLY", m, .3), .16), metal=1.)

ACO, QUENTE, ZN, SOLDA = aco("aco"), aco("quente", True), zinco(), solda()

def fim(o, mat, ch=0., seg=3):
    o.data.materials.append(mat)
    if ch:
        b = o.modifiers.new("b", "BEVEL"); b.width, b.segments, b.limit_method = ch, seg, "ANGLE"
        o.modifiers.new("n", "WEIGHTED_NORMAL").keep_sharp = True
    for p in o.data.polygons: p.use_smooth = True
    return o
def caixa(c, t, mat, ch=.0009):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = t
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return fim(o, mat, ch)
def perfil(h, b, tw, tf, r, comp, mat, eixo, centro):
    """Perfil I laminado, com o raio interno entre alma e mesa."""
    q = [(b/2, h/2), (b/2, h/2 - tf)]
    q += [(tw/2 + r - r*math.sin(a), h/2 - tf - r + r*math.cos(a)) for a in [i/8*math.pi/2 for i in range(9)]]
    dir_ = q + [(x, -y) for x, y in reversed(q)]
    pts = dir_ + [(-x, -y) for x, y in dir_]
    n = len(pts); f = {"z": lambda x, y, k: (x, y, k), "x": lambda x, y, k: (k, x, y)}[eixo]
    me = bpy.data.meshes.new("i"); me.from_pydata([f(x, y, k) for k in (0, comp) for x, y in pts], [], [tuple(range(n))[::-1], tuple(range(n, 2*n))] + [(i, (i+1) % n, n + (i+1) % n, n + i) for i in range(n)])
    me.validate(); o = bpy.data.objects.new("i", me); o.location = centro; C.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); o.select_set(False)
    return fim(o, mat, .0011)
def cil(c, r, h, mat, d=(0, 0, 1), lados=64, ch=.0008):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=lados, location=c); o = bpy.context.object
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(d).to_track_quat("Z", "Y"); return fim(o, mat, ch)
def porca(c, d, D=.020, sobra=.012):
    """Arruela, porca sextavada e ponta do parafuso com rosca."""
    c, d = Vector(c), Vector(d).normalized()
    cil(c + d*.0017, D*.95, .0034, ZN, d)
    h = D*.8
    o = cil(c + d*(.0034 + h/2), D*.866, h, ZN, d, 6, .0014)
    o.rotation_quaternion = o.rotation_quaternion @ __import__("mathutils").Quaternion((0, 0, 1), random.uniform(0, 1))
    # rosca: hélice em V
    vs, fs, n, voltas, passo = [], [], 40, int(sobra/.0022) + 3, .0022
    base = -.004
    for i in range(n*voltas + 1):
        a, z = i/n*2*math.pi, base + i/n*passo
        for rr, dz in ((D/2*.86, 0), (D/2, passo/2), (D/2*.86, passo)): vs.append((rr*math.cos(a), rr*math.sin(a), z + dz))
        if i: k = 3*i; fs += [(k-3, k, k+1, k-2), (k-2, k+1, k+2, k-1)]
    me = bpy.data.meshes.new("rosca"); me.from_pydata(vs, [], fs); t = bpy.data.objects.new("rosca", me); C.collection.objects.link(t)
    t.location = c + d*(.0034 + h); t.rotation_mode = "QUATERNION"; t.rotation_quaternion = d.to_track_quat("Z", "Y"); fim(t, ZN)
    cil(c + d*(.0034 + h + base + (voltas+1)*passo/2), D/2*.87, (voltas+1)*passo, ZN, d, 48, .001)
def cordao(a, b, n1, n2, larg=.0075):
    """Cordão de solda: escamas sobrepostas no encontro de duas chapas."""
    a, b = Vector(a), Vector(b); d = (b - a); L = d.length; d.normalize(); fora = (Vector(n1) + Vector(n2)).normalized()
    vs, fs, sec = [], [], 12; n = int(L/.0005)
    fase = random.uniform(0, 1)
    for i in range(n + 1):
        s = i/n*L; esc = ((s/.0036 + fase) % 1); alt = larg*(.80 + .13*math.sqrt(max(0, 1 - esc**2)) + random.uniform(-.008, .008)); des = .0005*math.sin(s*210 + fase*9)
        ponta = min(1, (min(s, L - s) + .0012)/.006)**.5
        for j in range(sec + 1):
            t = j/sec; u = Vector(n1)*math.cos(t*math.pi/2) + Vector(n2)*math.sin(t*math.pi/2)
            arco = d*(-.0022*math.sin(t*math.pi))
            vs.append(tuple(a + d*s + arco + (u*alt*(1 - .13*math.sin(t*math.pi)) + fora*des)*ponta))
        if i: k = i*(sec+1); fs += [(k+j, k+j+1, k-sec+j, k-sec-1+j) for j in range(sec)]
    me = bpy.data.meshes.new("solda"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("solda", me); C.collection.objects.link(o); fim(o, SOLDA)

# --- madeira, vidro e acabamentos ---
def madeira(nome, claro, escuro, anel=.0050, meio=(.03, -.09), alburno=None, solto=True, aspero=.46, onda_=.022):
    """Madeira maciça: os anéis existem no volume, então o topo e a face combinam. O veio corre no X da peça."""
    s = No(nome); base = s.pos if solto else s.local
    sep = s.n.new("ShaderNodeSeparateXYZ"); s.l.new(s.local, sep.inputs[0]); s.pos = base
    onda, onda2 = s.ruido(5, 3, .5, 0, (.35, 1, 1)), s.ruido(6, 3, .5, 0, (.35, 1, 1.7))
    y = s.conta("ADD", s.conta("SUBTRACT", sep.outputs[1], meio[0]), s.conta("MULTIPLY", s.conta("SUBTRACT", onda, .5), onda_))
    z = s.conta("ADD", s.conta("SUBTRACT", sep.outputs[2], meio[1]), s.conta("MULTIPLY", s.conta("SUBTRACT", onda2, .5), onda_))
    raio = s.conta("SQRT", s.conta("ADD", s.conta("MULTIPLY", y, y), s.conta("MULTIPLY", z, z)), 0)
    raio = s.conta("ADD", raio, s.conta("MULTIPLY", s.conta("SUBTRACT", s.ruido(60, 4, .6, 0, (.12, 1, 1)), .5), .0022))
    # anéis de largura irregular, como anos secos e chuvosos
    u = s.n.new("ShaderNodeCombineXYZ"); s.l.new(raio, u.inputs[0]); q = s.n.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = 70; s.l.new(u.outputs[0], q.inputs["Vector"])
    passo = s.conta("FRACT", s.conta("DIVIDE", s.conta("ADD", raio, s.conta("MULTIPLY", q.outputs["Fac"], .016)), anel), 0)
    tarde = s.rampa(passo, (.0, .10), (.45, .20), (.84, .72), (1., .10))
    cor = s.mix(tarde, claro, escuro)
    if alburno: cor = s.mix(s.rampa(raio, (alburno[0], 0.), (alburno[0] + .012, 1.)), cor, s.mix(tarde, alburno[1], alburno[2]))
    tom = s.ruido(7, 4, .55, 0, (.25, 1, 1)); cor = s.mix(s.rampa(tom, (.35, 0.), (.75, .38)), cor, tuple(c*.62 for c in escuro))
    fibra = s.ruido(260, 5, .7, 0, (.018, 1, 1)); cor = s.mix(s.rampa(fibra, (.42, 0.), (.70, .45)), cor, tuple(c*.55 for c in escuro))
    poro = s.rampa(s.ruido(900, 2, .5, 0, (.022, 1, 1)), (.60, 0.), (.68, 1.)); cor = s.mix(s.conta("MULTIPLY", poro, .6), cor, tuple(c*.25 for c in escuro))
    s.relevo(s.conta("SUBTRACT", 1, poro), .35, .0005); s.relevo(fibra, .16, .0004)
    s.p.inputs["Specular IOR Level"].default_value = .20
    return s.liga(cor=cor, aspero=s.conta("ADD", s.conta("MULTIPLY", fibra, .2), aspero - .1), metal=0.)
def liso(nome, cor, aspero, metal=0., grao=0.):
    s = No(nome)
    if grao: s.relevo(s.ruido(1400, 2), grao, .0002)
    a = s.conta("ADD", s.conta("MULTIPLY", s.ruido(30, 6), .14), aspero - .07)
    return s.liga(cor=cor, aspero=a, metal=metal)
def escovado(nome, cor, aspero=.27):
    s = No(nome); f = s.ruido(700, 3, .6, 0, (.03, 1, 1)); s.relevo(f, .12, .0002)
    return s.liga(cor=s.mix(f, tuple(c*.86 for c in cor), cor), aspero=s.conta("ADD", s.conta("MULTIPLY", f, .16), aspero - .08), metal=1.)
def vidro(nome, cor=(.60, .90, .80), dens=9., aspero=0., ior=1.5):
    m = bpy.data.materials.new(nome); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = n["Principled BSDF"]
    p.inputs["Transmission Weight"].default_value, p.inputs["Roughness"].default_value, p.inputs["IOR"].default_value = 1, aspero, ior
    if dens:
        a = n.new("ShaderNodeVolumeAbsorption"); a.inputs["Color"].default_value, a.inputs["Density"].default_value = (*cor, 1), dens
        l.new(a.outputs[0], n["Material Output"].inputs["Volume"])
    return m
def luz_led(nome, cor, forca):
    m = bpy.data.materials.new(nome); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (*cor, 1), forca; return m

NOGUEIRA = lambda: madeira("nogueira", (.200, .088, .038), (.082, .033, .014), .0034, (.07, -.13))
CARVALHO = lambda: madeira("carvalho", (.56, .37, .20), (.40, .240, .115), .0030, (.06, -.15))
CUMARU = lambda: madeira("cumaru", (.33, .140, .055), (.180, .066, .024), .0030, (.05, -.12))
INOX = lambda: escovado("inox", (.66, .67, .68)); LATAO = lambda: escovado("latao", (.78, .53, .24), .24)

# --- formas ---
def malha(nome, vs, fs, mat, ch=0.):
    me = bpy.data.meshes.new(nome); me.from_pydata(vs, [], fs); me.validate(); o = bpy.data.objects.new(nome, me); C.collection.objects.link(o)
    return fim(o, mat, ch)
def tabua(c, x, y, medidas, mat, ch=.0012):
    """Tábua com o veio no sentido x. medidas = comprimento, largura e espessura."""
    x, y = Vector(x).normalized(), Vector(y).normalized(); z = x.cross(y)
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = medidas
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.matrix_world = Matrix.Translation(c) @ Matrix((x, y, z)).transposed().to_4x4(); return fim(o, mat, ch)
def torno(pts, mat, c=(0, 0, 0), d=(0, 0, 1), lados=160):
    """Gira um perfil (raio, altura) em volta do eixo d."""
    n = len(pts); vs = [(r*math.cos(a), r*math.sin(a), z) for a in [i/lados*2*math.pi for i in range(lados)] for r, z in pts]
    fs = [(i*n + j, ((i+1) % lados)*n + j, ((i+1) % lados)*n + j + 1, i*n + j + 1) for i in range(lados) for j in range(n - 1)]
    o = malha("torno", vs, fs, mat); o.location = c; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(d).to_track_quat("Z", "Y")
    w = o.modifiers.new("w", "WELD"); w.merge_threshold = 1e-6; e = o.modifiers.new("e", "EDGE_SPLIT"); e.split_angle = .7; return o
def tubo(pts, r, mat, fecha=False, lados=24):
    """Barra redonda que passa pelos pontos, com curva suave."""
    cu = bpy.data.curves.new("tubo", "CURVE"); cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, lados//4, True
    sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1); sp.order_u, sp.use_endpoint_u, sp.use_cyclic_u, sp.resolution_u = 3, True, fecha, 16
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new("tubo", cu); C.collection.objects.link(o); cu.materials.append(mat); return o
def grupo(montar, pivo=(0, 0, 0)):
    """Junta o que a função monta e devolve um eixo que move tudo de uma vez."""
    antes = set(C.collection.objects); montar(); e = bpy.data.objects.new("eixo", None); novos = set(C.collection.objects) - antes
    C.collection.objects.link(e); e.location = pivo; bpy.context.view_layer.update()
    for o in novos:
        if o.parent is None: o.parent = e; o.matrix_parent_inverse = Matrix.Translation(-Vector(pivo))
    return e
def base():
    """A mesma base redonda e escura para todas: é ela que faz as cinco parecerem um conjunto."""
    m = liso("base", (.016, .017, .019), .36, 0., .25)
    torno([(0, 0), (.318, 0), (.326, .0012), (.334, .0060), (.340, .0100), (.346, .0112), (.351, .0100), (.353, .0060), (.350, -.004), (.335, -.018), (.300, -.026), (0, -.026)], m, lados=256).scale = (.83, .83, .83)

# --- estúdio: câmera e luz giram juntas em volta da peça ---
eixo = bpy.data.objects.new("estudio", None); C.collection.objects.link(eixo)
w = bpy.data.worlds.new("w"); C.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links
env = n.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "studiolights", "world", "studio.exr"))
mp, tc, hs = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexCoord"), n.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = .3
l.new(tc.outputs["Generated"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], env.inputs["Vector"]); l.new(env.outputs[0], hs.inputs["Color"]); l.new(hs.outputs[0], n["Background"].inputs[0]); n["Background"].inputs[1].default_value = .62
def softbox(pos, tx, ty, W, cor=(1, 1, 1), alvo=(0, 0, .16)):
    bpy.ops.object.light_add(type="AREA", location=pos); o = bpy.context.object
    o.data.shape, o.data.size, o.data.size_y, o.data.energy, o.data.color = "RECTANGLE", tx, ty, W, cor
    o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); o.parent = eixo; return o
softbox((-1.3, -1.3, 1.2), .8, 1.5, 58, (1, .95, .89))
softbox((1.6, -.7, .6), .4, 1.5, 34, (.90, .95, 1))
softbox((-1.0, 1.5, .8), .3, 1.3, 40, (.94, .97, 1)); softbox((1.1, 1.4, .8), .3, 1.3, 40, (.94, .97, 1)); softbox((0, .2, 2.4), 1., .6, 9)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); C.collection.objects.link(cam); C.camera = cam; cam.parent = eixo
def camera(largura=.74, alvo=(0, 0, .175), altura=27, dist=2.7):
    a = math.radians(altura); alvo = Vector(alvo); pos = alvo + Vector((0, -math.cos(a), math.sin(a)))*dist
    cam.location = pos; cam.rotation_euler = (alvo - pos).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = cam.data.sensor_width*dist/largura
    cam.data.dof.use_dof, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = True, dist - .12, 7.
def girar(graus):
    a = -math.radians(graus); eixo.rotation_euler = (0, 0, a); mp.inputs["Rotation"].default_value = (0, 0, 2.2 - a); bpy.context.view_layer.update()
def renderizar(arquivo, tam, amostras, luz=.22):
    R = C.render; R.engine = "CYCLES"; C.cycles.samples, C.cycles.use_denoising, C.cycles.max_bounces, C.cycles.transmission_bounces, C.cycles.transparent_max_bounces = amostras, True, 14, 14, 16
    R.film_transparent = True; C.cycles.film_transparent_glass = True; R.use_persistent_data = True; C.cycles.sample_clamp_indirect = 6
    P = bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type = "OPTIX"; P.get_devices()
    for d in P.devices: d.use = d.type == "OPTIX"
    C.cycles.device = "GPU"; C.cycles.denoiser = "OPTIX"; R.resolution_x = R.resolution_y = tam
    C.view_settings.view_transform = "AgX"; C.view_settings.look = "AgX - Medium High Contrast"; C.view_settings.exposure = luz
    R.image_settings.file_format = "PNG"; R.image_settings.color_mode = "RGBA"; R.filepath = arquivo; bpy.ops.render.render(write_still=True)
