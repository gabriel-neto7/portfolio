# Peça de metal em tamanho real (medidas em metros). Uso: blender -b --factory-startup -P tools/peca_metal.py -- <arquivo.png> <tamanho> <amostras>
import bpy, math, random, sys, os
from mathutils import Vector
SAIDA, TAM, AM = sys.argv[-3], int(sys.argv[-2]), int(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
C = bpy.context.scene
random.seed(7)

class No:
    """Atalho para montar nós de material."""
    def __init__(s, nome):
        s.m = bpy.data.materials.new(nome); s.m.use_nodes = True
        s.n, s.l = s.m.node_tree.nodes, s.m.node_tree.links
        s.p = s.n["Principled BSDF"]
        s.pos = s.n.new("ShaderNodeNewGeometry").outputs["Position"]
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

XPLACA = .122  # onde a viga encontra a chapa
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
        sep = s.n.new("ShaderNodeSeparateXYZ"); s.l.new(s.pos, sep.inputs[0])
        d = s.conta("ADD", s.conta("SUBTRACT", sep.outputs[0], XPLACA), s.conta("MULTIPLY", s.conta("SUBTRACT", s.ruido(28, 4), .5), .018))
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

# --- peça ---
zc = .0
b = caixa((.02, 0, zc - .055), (.46, .34, .11), CONC, .004)
b.modifiers.remove(b.modifiers["n"])
for esc, forca, niv in ((.03, .0006, 0), (.006, .0011, 0)):
    if "sub" not in b.modifiers:
        rm = b.modifiers.new("sub", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = .0016; rm.use_smooth_shade = True
    tx = bpy.data.textures.new("t", "CLOUDS"); tx.noise_scale, tx.noise_depth = esc, 4
    dp = b.modifiers.new("d", "DISPLACE"); dp.texture, dp.strength, dp.mid_level = tx, forca, .5
caixa((0, 0, .004), (.30, .27, .010), CONC, .003)  # graute
caixa((0, 0, .0195), (.28, .25, .021), ACO, .0014)  # chapa de base
Z0 = .030
perfil(.20, .20, .009, .014, .016, .56, ACO, "x" if False else "z", (0, 0, Z0))
bpy.context.view_layer.update()
pil = C.collection.objects[-1]
pil.rotation_euler = (0, 0, math.pi/2)  # mesas viradas para +x e -x
for x in (-.115, .115):
    for y in (-.095, .095): porca((x, y, Z0), (0, 0, 1), .022, .026)
# solda pilar x base
for sx in (-1, 1):
    cordao((sx*.10, -.098, Z0), (sx*.10, .098, Z0), (sx, 0, 0), (0, 0, 1), .009)
cordao((-.082, -.0045, Z0), (.082, -.0045, Z0), (0, -1, 0), (0, 0, 1), .008)
# viga com chapa de topo
zv = .36; hv, bv = .25, .125
caixa((.1105, 0, zv), (.020, .17, .33), ACO, .0012)
perfil(hv, bv, .007, .011, .012, .30, QUENTE, "x", (XPLACA - .0015, 0, zv))
X = .1205
for z in (zv - .137, zv - .072, zv + .072, zv + .137):
    for y in (-.058, .058): porca((X, y*(1.1 if abs(z - zv) > .1 else .86), z), (1, 0, 0), .020, .012)
for sz in (-1, 1):
    cordao((X, -bv/2, zv + sz*hv/2), (X, bv/2, zv + sz*hv/2), (1, 0, 0), (0, 0, sz), .008)
for sy in (-1, 1): cordao((X, sy*.0035, zv - hv/2 + .025), (X, sy*.0035, zv + hv/2 - .025), (1, 0, 0), (0, sy, 0), .0065)
# enrijecedores no pilar, na altura das mesas da viga
for sz in (-1, 1):
    for sy in (-1, 1):
        caixa((0, sy*.052, zv + sz*(hv/2 - .006)), (.170, .092, .010), ACO, .0009)
    cordao((-.08, -.0045, zv + sz*(hv/2 - .006) + .005), (.08, -.0045, zv + sz*(hv/2 - .006) + .005), (0, -1, 0), (0, 0, 1), .006)
    cordao((.0855, -.095, zv + sz*(hv/2 - .006) + .005), (.0855, -.008, zv + sz*(hv/2 - .006) + .005), (-1, 0, 0), (0, 0, 1), .006)

bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, zc - .1095)); bpy.context.object.is_shadow_catcher = True
# --- luz de estúdio ---
w = bpy.data.worlds.new("w"); C.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links
pasta = os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "studiolights", "world")
env = n.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(pasta, "studio.exr"))
mp, tc = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexCoord"); mp.inputs["Rotation"].default_value = (0, 0, 2.2)
l.new(tc.outputs["Generated"], mp.inputs["Vector"]); l.new(mp.outputs["Vector"], env.inputs["Vector"]); l.new(env.outputs[0], n["Background"].inputs[0]); n["Background"].inputs[1].default_value = 1.0
def softbox(pos, tx, ty, W, cor=(1, 1, 1), alvo=(.06, 0, .28)):
    bpy.ops.object.light_add(type="AREA", location=pos); o = bpy.context.object
    o.data.shape, o.data.size, o.data.size_y, o.data.energy, o.data.color = "RECTANGLE", tx, ty, W, cor
    o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
softbox((-1.2, -1.5, 1.0), .9, 1.5, 48, (1, .955, .90))
softbox((1.5, -.9, .55), .5, 1.4, 26, (.90, .95, 1))
softbox((.4, 1.3, 1.2), 1.1, .3, 26, (.92, .96, 1))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); C.collection.objects.link(cam); C.camera = cam
alvo, pos = Vector((.075, 0, .215)), Vector((1.12, -2.1, .80)); cam.location = pos; cam.data.lens = 97
cam.rotation_euler = (alvo - pos).to_track_quat("-Z", "Y").to_euler()
cam.data.dof.use_dof, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = True, (Vector((.13, -.07, .36)) - pos).length, 7.1
C.render.engine = "CYCLES"; C.cycles.samples, C.cycles.use_denoising, C.cycles.max_bounces = AM, True, 8
C.render.film_transparent = True
P = bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type = "OPTIX"; P.get_devices()
for d in P.devices: d.use = d.type == "OPTIX"
C.cycles.device = "GPU"
C.render.resolution_x = C.render.resolution_y = TAM
C.view_settings.view_transform = "AgX"; C.view_settings.look = "AgX - Medium High Contrast"; C.view_settings.exposure = .1
C.render.image_settings.file_format = "PNG"; C.render.image_settings.color_mode = "RGBA"; C.render.filepath = SAIDA
bpy.ops.render.render(write_still=True)
