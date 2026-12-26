# Galpão metálico da vitrine, em tamanho real (metros): meia volta em vídeo e fotos de zoom até a solda, em 10 ângulos.
# Uso: blender -b --factory-startup -P tools/galpao.py -- <pasta> <largura> <amostras> giro <quadro> [<quadro>...] | giro de <início> <fim>
#      blender -b --factory-startup -P tools/galpao.py -- <pasta> <largura> <amostras> zoom <ângulo 0-9 ou todos> <nível> [<nível>...]
# O galpão é igual depois de meia volta, então 180 graus bastam para um giro sem emenda.
import bpy, math, random, sys, os
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:]
SAIDA, TAM, AM, MODO, RESTO = A[0], int(A[1]), int(A[2]), A[3], A[4:]
bpy.ops.wm.read_factory_settings(use_empty=True)
C = bpy.context.scene
random.seed(7)

class No:
    """Atalho para montar nós de material."""
    def __init__(s, nome):
        s.m = bpy.data.materials.new(nome); s.m.use_nodes = True
        s.n, s.l = s.m.node_tree.nodes, s.m.node_tree.links
        s.p = s.n["Principled BSDF"]
        g, e = s.n.new("ShaderNodeNewGeometry"), s.n.new("ShaderNodeSeparateXYZ"); s.l.new(g.outputs["Position"], e.inputs[0])
        sg = s.conta("SIGN", e.outputs[0], 0); j = s.n.new("ShaderNodeCombineXYZ")
        s.l.new(s.conta("MULTIPLY", e.outputs[0], sg), j.inputs[0]); s.l.new(s.conta("MULTIPLY", e.outputs[1], sg), j.inputs[1]); s.l.new(e.outputs[2], j.inputs[2])
        s.pos = j.outputs[0]
        s.local = s.n.new("ShaderNodeTexCoord").outputs["Object"]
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
    escorre = s.rampa(s.ruido(34, 9, .7, .3, (1, 1, .07)), (.54, 0.), (.72, .5))
    cor = s.mix(escorre, cor, (.235, .215, .195))
    poeira = s.rampa(s.ruido(900, 3, .7), (.60, 0.), (.72, .35)); cor = s.mix(poeira, cor, (.33, .33, .325))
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
        tinta = s.rampa(t, (.10, (.20, .20, .21)), (.24, (.10, .125, .19)), (.36, (.17, .11, .17)), (.50, (.32, .215, .12)), (.66, (.41, .38, .33)), (.9, (.42, .41, .40)))
        zona = s.rampa(t, (.78, 1.), (1., 0.))
        lixa = s.ruido(500, 2, .5, 0, (1, .05, .05))
        cor = s.mix(zona, cor, s.mix(s.rampa(lixa, (.4, 0.), (.62, .35)), tinta, (.55, .54, .52)))
        asp = s.conta("ADD", s.conta("MULTIPLY", asp, s.conta("SUBTRACT", 1, zona)), s.conta("MULTIPLY", zona, .3))
    s.relevo(medio, .3, .0007); s.relevo(fino, .4, .0004); s.relevo(s.ruido(1500, 2), .25, .0002)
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

def concreto():
    s = No("concreto"); g, m, f = s.ruido(5, 10, .62), s.ruido(45, 10, .72), s.ruido(500, 4, .7)
    v = s.n.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 52; v.inputs["Randomness"].default_value = 1
    s.l.new(s.pos, v.inputs["Vector"])
    furo = s.conta("MULTIPLY", s.rampa(v.outputs["Distance"], (.10, 1.), (.19, 0.)), s.rampa(s.ruido(14), (.52, 0.), (.60, 1.)))
    cor = s.mix(s.rampa(m, (.36, 0.), (.66, 1.)), s.rampa(g, (.34, (.10, .098, .094)), (.62, (.235, .23, .22))), (.155, .152, .146))
    cor = s.mix(s.conta("MULTIPLY", s.rampa(s.ruido(320, 5, .8), (.52, 0.), (.64, 1.)), .6), cor, (.075, .073, .07))
    cor = s.mix(furo, cor, (.05, .048, .045))
    cor = s.mix(s.conta("MULTIPLY", s.rampa(s.ruido(20, 10, .7, .5), (.56, 0.), (.72, 1.)), .5), cor, (.17, .085, .04))
    s.relevo(m, .2, .0008); s.relevo(f, .8, .0008); s.relevo(s.conta("SUBTRACT", 1, furo), .9, .004)
    return s.liga(cor=cor, aspero=.86, metal=0.)

ACO, QUENTE, ZN, SOLDA, CONC = aco("aco"), aco("quente", True), zinco(), solda(), concreto()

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


def respingos(centro, n, raio, plano):
    """Respingos de solda: bolinhas de metal grudadas perto do cordão."""
    for _ in range(n):
        a, d, t = random.uniform(0, 2*math.pi), raio*random.random()**1.7, random.uniform(.0004, .0013)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=t, segments=12, ring_count=8, location=(centro[0] + (d*math.cos(a) if "x" in plano else 0), centro[1], centro[2] + d*math.sin(a)*2.2))
        o = bpy.context.object; o.scale[1] = .6; fim(o, SOLDA)

def galvanizado():
    s = No("galv"); v = s.n.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 95; s.l.new(s.pos, v.inputs["Vector"])
    f = s.rampa(v.outputs["Color"], (.2, 0.), (.8, 1.)); m = s.ruido(9, 8, .6)
    cor = s.mix(f, (.40, .412, .42), (.465, .475, .48)); cor = s.mix(s.rampa(m, (.45, 0.), (.7, .5)), cor, (.30, .305, .31))
    return s.liga(cor=cor, aspero=s.conta("ADD", s.conta("MULTIPLY", f, .14), .3), metal=1.)
GALV = galvanizado()

def grupo(nome, montar):
    """Monta as peças numa coleção escondida, para repetir sem gastar memória."""
    antes = set(C.collection.objects); montar(); col = bpy.data.collections.new(nome)
    for o in set(C.collection.objects) - antes: C.collection.objects.unlink(o); col.objects.link(o)
    return col
def repetir(col, pos, giro):
    e = bpy.data.objects.new(col.name, None); e.instance_type, e.instance_collection = "COLLECTION", col
    e.location, e.rotation_euler = pos, (0, 0, giro); C.collection.objects.link(e)

VAO, PASSO, ZV, INC = 4.5, 4.5, 3.30, .12  # meio vão, distância entre pórticos, altura do nó, inclinação
HV, BV, BASE = .25, .125, .25
def inclinar(o):
    for v in o.data.vertices: v.co.z += v.co.x*INC
def meio_portico():
    x0 = -VAO
    b = caixa((x0, 0, BASE/2), (.52, .50, BASE), CONC, .004); b.modifiers.remove(b.modifiers["n"])
    rm = b.modifiers.new("sub", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = .0030; rm.use_smooth_shade = True
    for esc, forca in ((.03, .0008), (.007, .0014)):  # concreto moldado: quina e face levemente irregulares
        tx = bpy.data.textures.new("t", "CLOUDS"); tx.noise_scale, tx.noise_depth = esc, 4
        dp = b.modifiers.new("d", "DISPLACE"); dp.texture, dp.strength, dp.mid_level = tx, forca, .5
    caixa((x0, 0, BASE + .010), (.30, .27, .020), CONC, .003)
    caixa((x0, 0, BASE + .0305), (.28, .25, .021), ACO, .0014); zb = BASE + .041
    topo = ZV + HV/2 + .115
    perfil(.20, .20, .009, .014, .016, topo - zb, ACO, "z", (x0, 0, zb)); p = C.collection.objects[-1]; p.rotation_euler = (0, 0, math.pi/2)
    caixa((x0, 0, topo + .005), (.22, .22, .010), ACO, .0010)
    for x in (-.115, .115):
        for y in (-.095, .095): porca((x0 + x, y, zb), (0, 0, 1), .022, .026)
    for sx in (-1, 1): cordao((x0 + sx*.10, -.098, zb), (x0 + sx*.10, .098, zb), (sx, 0, 0), (0, 0, 1), .009)
    # nó: chapa de topo, viga, parafusos e solda
    caixa((x0 + .1105, 0, ZV), (.020, .17, .43), ACO, .0012)
    perfil(HV, BV, .007, .011, .012, VAO - .1205 - .0125, QUENTE, "x", (x0 + .119, 0, ZV)); inclinar(C.collection.objects[-1])
    X = x0 + .1205
    for z in (-.172, -.068, .068, .172):
        for y in (-.052, .052):
            porca((X, y, ZV + z), (1, 0, 0), .020, .012)
            cil((x0 + .086 - .0065, y, ZV + z), .0173, .013, ZN, (-1, 0, 0), 6, .0012)  # cabeça, dentro do pilar
    for sz in (-1, 1): cordao((X, -BV/2, ZV + sz*HV/2), (X, BV/2, ZV + sz*HV/2), (1, 0, 0), (0, 0, sz), .008)
    for sy in (-1, 1): cordao((X, sy*.0035, ZV - HV/2 + .025), (X, sy*.0035, ZV + HV/2 - .025), (1, 0, 0), (0, sy, 0), .0065)
    for sz in (-1, 1):
        ze = ZV + sz*(HV/2 - .006)
        for sy in (-1, 1): caixa((x0, sy*.052, ze), (.170, .092, .010), ACO, .0009)
        for sy in (-1, 1): cordao((x0 - .08, sy*.0045, ze + .005), (x0 + .08, sy*.0045, ze + .005), (0, sy, 0), (0, 0, 1), .006)
        cordao((x0 + .0855, -.095, ze + .005), (x0 + .0855, -.008, ze + .005), (-1, 0, 0), (0, 0, 1), .006)
    for sy in (-1, 1): respingos((X + .022, sy*.0040, ZV), 40, .05, "x")
    # cumeeira
    zc = ZV + (VAO - .119)*INC
    caixa((-.0065, 0, zc), (.012, .15, .36), ACO, .0010)
    for z in (-.15, -.06, .06, .15):
        for y in (-.045, .045): porca((-.0125, y, zc + z), (-1, 0, 0), .016, .010)
def meia_cobertura():
    """Terças, travessas da parede e contraventamento de um lado."""
    def terca(x, z, deitada=False):
        h, b, t = .127, .05, .003; comp = 2*PASSO + .20; y0 = -comp/2
        for c, d in (((0, 0), (t, h)), ((b/2, h/2 - t/2), (b, t)), ((b/2, -h/2 + t/2), (b, t)), ((b - t/2, h/2 - .0085), (t, .017)), ((b - t/2, -h/2 + .0085), (t, .017))):
            if deitada: caixa((x - c[1]*0 - c[0], 0, z + c[1]), (d[0], comp, d[1]), GALV, .0006)
            else: caixa((x + c[0], 0, z + c[1]), (d[0], comp, d[1]), GALV, .0006)
    for d in (1.08, 2.14, 3.20, 4.26):
        z = ZV + HV/2 + (d - .119)*INC + .0655; terca(-VAO + d, z)
        for y in (-PASSO, 0, PASSO):
            caixa((-VAO + d - .0055, y, z - .004), (.006, .075, .115), ACO, .0008)
            for k in (-.028, .028): porca((-VAO + d - .0085, y + .02, z + k), (-1, 0, 0), .012, .008)
    for z in (1.20, 2.32, 3.44):  # a de cima é a terça de beiral, no plano do telhado
        terca(-VAO - .1035, z, True)
    for y0, y1 in ((-PASSO, 0), (0, PASSO)):
        xis(lambda y, alto: Vector((-VAO, y, 3.00 if alto else .62)), y0, y1, Vector((1, 0, 0)))
        xis(lambda y, alto: Vector((-VAO + (4.08 if alto else .62), y, ZV + ((4.08 if alto else .62) - .119)*INC)), y0, y1, Vector((-INC, 0, 1)).normalized())
def xis(no, y0, y1, n):
    """Dois tirantes cruzados num vão. Cada ponta é soldada numa chapa presa na alma do perfil."""
    for lado, (a, b) in ((1, (False, True)), (-1, (True, False))):
        pa, pb = no(y0, a), no(y1, b); pa.y += .075; pb.y -= .075
        for q, sy in ((pa, 1), (pb, -1)):
            o = caixa(q - Vector((0, sy*.015, 0)), (.008, .112, .11), ACO, .0008); o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = Vector((1, 0, 0)).rotation_difference(n)
        d = (pb - pa).normalized(); f = n*lado*.0125; cil((pa + pb)/2 + f, .0085, (pb - pa).length + .05, ACO, d, 24, 0)
        t = n.cross(d).normalized()
        for q, s1 in ((pa, 1), (pb, -1)):
            for k in (-1, 1): cordao(q + n*lado*.004 + t*k*.0075 - d*s1*.022, q + n*lado*.004 + t*k*.0075 + d*s1*.030, n*lado, t*k, .0045)
P1, P2 = grupo("portico", meio_portico), grupo("cobertura", meia_cobertura)
for g in (0, math.pi):
    for y in (-PASSO, 0, PASSO): repetir(P1, (0, y, 0), g)
    repetir(P2, (0, 0, 0), g)
bpy.ops.mesh.primitive_plane_add(size=160, location=(0, 0, 0)); bpy.context.object.is_shadow_catcher = True

# --- câmera e luz giram juntas em volta do galpão, que fica parado ---
eixo = bpy.data.objects.new("eixo", None); C.collection.objects.link(eixo)
w = bpy.data.worlds.new("w"); C.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links
pasta = os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "studiolights", "world")
AMB = float(os.environ.get("AMB", ".55"))
env = n.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(pasta, "studio.exr"))
mp, tc = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexCoord")
l.new(tc.outputs["Generated"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], env.inputs["Vector"]); hs = n.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = .25; l.new(env.outputs[0], hs.inputs["Color"]); l.new(hs.outputs[0], n["Background"].inputs[0]); n["Background"].inputs[1].default_value = AMB
def softbox(pos, tx, ty, W, cor, alvo=(0, 0, 2)):
    bpy.ops.object.light_add(type="AREA", location=pos); o = bpy.context.object
    o.data.shape, o.data.size, o.data.size_y, o.data.energy, o.data.color = "RECTANGLE", tx, ty, W, cor
    o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); o.parent = eixo
softbox((-15, -19, 13), 11, 19, 3600, (1, .955, .90))
softbox((19, -11, 7), 6, 17, 1500, (.90, .95, 1))
softbox((5, 16, 15), 14, 4, 3600, (.92, .96, 1))
R, NIVEIS, LARG0, DIST, TOTAL = 1.6, 7, 14.6, 45., 600
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); C.collection.objects.link(cam); C.camera = cam; cam.parent = eixo
alvo = Vector((0, 0, 1.75)); pos = alvo + Vector((1.045, -2.10, .585)).normalized()*DIST
cam.location = pos; cam.rotation_euler = (alvo - pos).to_track_quat("-Z", "Y").to_euler(); cam.data.clip_end = 400
L0 = cam.data.sensor_width*DIST/LARG0; cam.data.lens = L0
C.render.resolution_x, C.render.resolution_y = TAM, TAM*9//16
C.render.engine = "CYCLES"; C.cycles.samples, C.cycles.use_denoising, C.cycles.max_bounces = AM, True, 6
C.render.film_transparent = True; C.render.use_persistent_data = True
P = bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type = "OPTIX"; P.get_devices()
for d in P.devices: d.use = d.type == "OPTIX"
C.cycles.device = "GPU"; C.cycles.denoiser = "OPTIX"
C.view_settings.view_transform = "AgX"; C.view_settings.look = "AgX - Medium High Contrast"; C.view_settings.exposure = .1
C.render.image_settings.file_format = "PNG"; C.render.image_settings.color_mode = "RGBA"
from bpy_extras.object_utils import world_to_camera_view
bpy.context.view_layer.update()
# quadros do giro em que existe zoom: ângulos em que o nó da viga fica de frente para a câmera
ANGULOS = (0, 55, 122, 177, 232, 287, 342, 435, 488, 545)
ZF = R**(NIVEIS - 1)
def girar(i):
    a = -math.pi*i/TOTAL; eixo.rotation_euler = (0, 0, a); mp.inputs["Rotation"].default_value = (0, 0, 2.2 - a); bpy.context.view_layer.update()
def foto(nome): C.render.filepath = os.path.join(SAIDA, nome + ".png"); bpy.ops.render.render(write_still=True)
if MODO == "zoom":
    for g in (range(len(ANGULOS)) if RESTO[0] == "todos" else [int(RESTO[0])]):
        girar(ANGULOS[g]); cam.data.lens = L0; cam.data.shift_x = cam.data.shift_y = 0
        pos, frente = cam.matrix_world.translation.copy(), -(cam.matrix_world.to_3x3().col[2])
        sx, sy = (1 if pos.x > 0 else -1), (1 if pos.y > 0 else -1)  # o nó de frente para esta câmera
        foco = Vector((sx*(-VAO + .20), sy*(PASSO + .06), ZV + .01))
        if g in (6, 7): foco = Vector((sx*(-VAO + .08), sy*(PASSO + .02), BASE + .13))  # de lado, a terça tampa o nó: vai para a base
        j = world_to_camera_view(C, cam, foco)
        # ponto fixo do zoom: escalar em volta dele leva o centro da imagem até o nó
        c = Vector(((j.x*ZF - .5)/(ZF - 1), (j.y*ZF - .5)/(ZF - 1)))
        print("PONTO", g, ANGULOS[g], round(c.x*100, 4), round((1 - c.y)*100, 4))
        for k in map(int, RESTO[1:]):
            z = R**k; cam.data.lens = L0*z; cam.data.shift_x, cam.data.shift_y = (c.x - .5)*(z - 1), (c.y - .5)*(z - 1)*9/16
            cam.data.dof.use_dof = k > 0
            if k: cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = (foco - pos).dot(frente), L0*z/1000/(.55*(k/(NIVEIS - 1))**1.6)
            foto(f"zoom{g}-{k}")
else:
    for i in (range(int(RESTO[1]), int(RESTO[2]) + 1) if RESTO[0] == "de" else map(int, RESTO)): girar(i); foto(f"giro{i:03}")
