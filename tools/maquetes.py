# Maquetes da vitrine (/sites/): cinco ramos no mesmo prato, com a mesma luz e o mesmo ângulo.
# Uso: blender -b --factory-startup -P tools/maquetes.py -- <pasta de saída> <tamanho> <amostras> [nomes...]
import bpy, math, random, sys, os
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
SAIDA, TAM, AMOSTRAS, SO = args[0], int(args[1]), int(args[2]), args[3:]


# ---------- materiais ----------
def material(nome, cor, metal=0.0, aspero=0.5, vidro=0.0, brilho=0.0):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*cor, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = aspero
    p.inputs["Transmission Weight"].default_value = vidro
    if brilho:
        p.inputs["Emission Color"].default_value = (*cor, 1)
        p.inputs["Emission Strength"].default_value = brilho
    return m


def madeira(nome, clara, escura, eixo="X", escala=5.0):
    """Veio de madeira: ondas distorcidas ao longo da peça."""
    m = material(nome, clara, aspero=0.45)
    n, l = m.node_tree.nodes, m.node_tree.links
    coord, mapa = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeMapping")
    mapa.inputs["Scale"].default_value = {"X": (0.12, 1, 1), "Y": (1, 0.12, 1), "Z": (1, 1, 0.12)}[eixo]
    ruido, rampa = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeValToRGB")
    ruido.inputs["Scale"].default_value = escala * 2.4
    ruido.inputs["Detail"].default_value = 8
    ruido.inputs["Distortion"].default_value = 1.2
    rampa.color_ramp.elements[0].position, rampa.color_ramp.elements[1].position = 0.36, 0.64
    rampa.color_ramp.elements[0].color, rampa.color_ramp.elements[1].color = (*escura, 1), (*clara, 1)
    l.new(coord.outputs["Object"], mapa.inputs["Vector"])
    l.new(mapa.outputs["Vector"], ruido.inputs["Vector"])
    l.new(ruido.outputs["Fac"], rampa.inputs["Fac"])
    l.new(rampa.outputs["Color"], n["Principled BSDF"].inputs["Base Color"])
    return m


# ---------- peças ----------
def pronto(o, mat, chanfro=0.0):
    o.data.materials.append(mat)
    if chanfro:
        b = o.modifiers.new("chanfro", "BEVEL")
        b.width, b.segments = chanfro, 3
        b.limit_method = "ANGLE"
    return o


def caixa(centro, tam, mat, chanfro=0.008, giro=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=centro, rotation=giro)
    o = bpy.context.object
    o.scale = tam
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return pronto(o, mat, chanfro)


def cilindro(centro, raio, alt, mat, giro=(0, 0, 0), lados=64, chanfro=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=raio, depth=alt, location=centro, rotation=giro, vertices=lados)
    o = bpy.context.object
    if lados > 12:
        bpy.ops.object.shade_smooth_by_angle(angle=0.6)
    return pronto(o, mat, chanfro)


def barra(a, b, esp, mat):
    """Barra de seção quadrada entre dois pontos."""
    a, b = Vector(a), Vector(b)
    d = b - a
    o = caixa((a + b) / 2, (esp, esp, d.length), mat, 0.004)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return o


def malha(nome, verts, faces, mat):
    me = bpy.data.meshes.new(nome)
    me.from_pydata(verts, [], faces)
    o = bpy.data.objects.new(nome, me)
    bpy.context.collection.objects.link(o)
    return pronto(o, mat)


def telha(p0, u, v, mat, ondas=14, alt=0.03):
    """Telha trapezoidal: p0 é o canto, u a largura (onde ondula), v o comprimento."""
    p0, u, v = Vector(p0), Vector(u), Vector(v)
    n = u.cross(v).normalized() * alt
    pts = []
    for i in range(ondas):
        for t, h in ((0, 0), (0.3, 0), (0.45, 1), (0.85, 1)):
            pts.append(((i + t) / ondas, h))
    pts.append((1, 0))
    verts = [tuple(p0 + u * t + n * h + v * k) for t, h in pts for k in (0, 1)]
    faces = [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(pts) - 1)]
    o = malha("telha", verts, faces, mat)
    s = o.modifiers.new("esp", "SOLIDIFY")
    s.thickness = 0.012
    return o


# ---------- cenas ----------
def aco():
    tinta = material("tinta", (0.035, 0.05, 0.085), 0.55, 0.38)
    zinco = material("zinco", (0.72, 0.75, 0.78), 0.9, 0.32)
    solda = material("solda", (1, 0.55, 0.15), brilho=60)
    piso = material("piso", (0.42, 0.41, 0.39), 0, 0.85)
    caixa((0, 0, 0.03), (3.1, 2.3, 0.06), piso, 0.02)
    vao, h, sobe, ys = 1.35, 1.25, 0.5, (-0.95, -0.32, 0.32, 0.95)
    topo = lambda x: h + 0.24 + sobe * (1 - abs(x) / vao)
    for y in ys:
        for x in (-vao, vao):
            caixa((x, y, 0.08), (0.24, 0.24, 0.03), tinta, 0.004)
            caixa((x, y, h / 2 + 0.1), (0.1, 0.1, h), tinta, 0.006)
            barra((x, y, h), (x, y, topo(x)), 0.06, tinta)
        n = 10
        xs = [-vao + 2 * vao * i / n for i in range(n + 1)]
        base = lambda x: h + sobe * 0.55 * (1 - abs(x) / vao)
        for i in range(n):
            a, b = xs[i], xs[i + 1]
            barra((a, y, topo(a)), (b, y, topo(b)), 0.055, tinta)
            barra((a, y, base(a)), (b, y, base(b)), 0.055, tinta)
            if i % 2:
                barra((a, y, base(a)), (b, y, topo(b)), 0.03, tinta)
            else:
                barra((a, y, topo(a)), (b, y, base(b)), 0.03, tinta)
            barra((b, y, base(b)), (b, y, topo(b)), 0.03, tinta)
    for x in (-1.35, -1.0, -0.65, -0.3, 0.3, 0.65, 1.0, 1.35):
        barra((x, ys[0] - 0.1, topo(x) + 0.045), (x, ys[-1] + 0.1, topo(x) + 0.045), 0.04, tinta)
    # cobertura pela metade: a obra ainda está subindo
    z = 0.08
    telha((0.02, 1.1, topo(0) + z), (0, -1.45, 0), (vao + 0.12, 0, -sobe - 0.045), zinco, 11)
    telha((-0.02, -0.1, topo(0) + z), (0, 1.2, 0), (-vao - 0.12, 0, -sobe - 0.045), zinco, 9)
    # contraventamento e ponto de solda aceso
    for x in (-vao, vao):
        barra((x, ys[2], 0.15), (x, ys[3], h), 0.022, tinta)
        barra((x, ys[3], 0.15), (x, ys[2], h), 0.022, tinta)
    ponto = (0.54, ys[0] - 0.05, topo(0.54))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, location=ponto)
    pronto(bpy.context.object, solda)
    bpy.ops.object.light_add(type="POINT", location=(ponto[0], ponto[1] - 0.12, ponto[2]))
    bpy.context.object.data.energy, bpy.context.object.data.color = 9, (1, 0.6, 0.25)
    # vigas esperando no chão
    for i in range(3):
        caixa((-0.35 + i * 0.13, -0.35, 0.11), (0.09, 1.2, 0.09), tinta, 0.004, (0, 0, 0.12))


def portao():
    parede = material("parede", (0.86, 0.84, 0.8), 0, 0.8)
    preto = material("preto", (0.018, 0.018, 0.02), 0.4, 0.42)
    pedra = material("pedra", (0.3, 0.29, 0.28), 0, 0.8)
    folha = material("folha", (0.05, 0.16, 0.04), 0, 0.7)
    luz = material("luz", (1, 0.72, 0.38), brilho=14)
    caixa((0, 0, 0.03), (3.3, 2.0, 0.06), pedra, 0.02)
    for i in range(5):  # calçada
        caixa((-1.28 + i * 0.64, -0.62, 0.075), (0.6, 0.62, 0.05), parede, 0.012)
    alt = 1.62
    for x, l in ((-1.3, 0.62), (1.42, 0.38)):
        caixa((x, 0.15, alt / 2 + 0.05), (l, 0.26, alt), parede, 0.015)
        caixa((x, 0.15, alt + 0.08), (l + 0.08, 0.36, 0.07), pedra, 0.01)
        caixa((x, 0.0, 1.2), (0.09, 0.07, 0.24), preto, 0.01)
        caixa((x, -0.005, 1.06), (0.07, 0.05, 0.02), luz, 0)
    caixa((0.12, 0.2, alt + 0.02), (2.3, 0.12, 0.1), preto, 0.008)  # viga
    caixa((0.1, 0.02, 0.075), (2.9, 0.06, 0.03), preto, 0.004)  # trilho
    # folha do portão, 40% aberta para a esquerda
    x0, larg, y = -1.18, 1.75, -0.04
    caixa((x0 + larg / 2, y, 0.16), (larg, 0.06, 0.08), preto, 0.006)
    caixa((x0 + larg / 2, y, 1.52), (larg, 0.06, 0.08), preto, 0.006)
    n = 19
    for i in range(n):
        caixa((x0 + 0.03 + (larg - 0.06) * i / (n - 1), y, 0.84), (0.055, 0.05, 1.3), preto, 0.005)
    caixa((x0 + larg - 0.08, y - 0.06, 0.85), (0.03, 0.04, 0.5), material("inox", (0.8, 0.8, 0.82), 1, 0.2), 0.012)
    # casa ao fundo e jardim
    caixa((0.55, 0.86, 0.85), (1.9, 0.16, 1.6), parede, 0.01)
    porta = madeira("porta", (0.42, 0.2, 0.08), (0.22, 0.09, 0.03), "Z")
    caixa((0.62, 0.76, 0.72), (0.52, 0.06, 1.3), porta, 0.01)
    caixa((0.62, 0.72, 1.5), (0.5, 0.05, 0.03), luz, 0)
    random.seed(4)
    for x, y in ((1.32, 0.5), (-1.42, -0.12), (1.45, -0.12)):
        for _ in range(16):
            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=2, radius=random.uniform(0.06, 0.12),
                location=(x + random.uniform(-0.13, 0.13), y - 0.12 + random.uniform(-0.08, 0.08), random.uniform(0.12, 0.42)))
            pronto(bpy.context.object, folha)


def moveis():
    carvalho = madeira("carvalho", (0.5, 0.25, 0.1), (0.29, 0.125, 0.045), "Z")
    dentro = material("dentro", (0.82, 0.78, 0.72), 0, 0.6)
    pedra = material("pedra", (0.9, 0.89, 0.86), 0, 0.22)
    parede = material("parede", (0.8, 0.76, 0.7), 0, 0.85)
    latao = material("latao", (0.78, 0.5, 0.18), 1, 0.25)
    piso = madeira("piso", (0.34, 0.2, 0.11), (0.2, 0.1, 0.05), "X", 3)
    preto = material("preto", (0.02, 0.02, 0.022), 0.2, 0.3)
    fita = material("fita", (1, 0.8, 0.5), brilho=9)
    caixa((0, 0, 0.03), (3.1, 1.9, 0.06), piso, 0.02)
    caixa((0, 0.9, 1.25), (3.1, 0.1, 2.4), parede, 0.012)
    y, prof = 0.52, 0.66
    # torre com forno, à esquerda
    caixa((-1.2, y, 1.22), (0.62, prof, 2.2), carvalho, 0.01)
    caixa((-1.2, y - prof / 2 - 0.012, 1.18), (0.54, 0.02, 0.5), preto, 0.01)
    caixa((-1.2, y - prof / 2 - 0.05, 1.36), (0.42, 0.025, 0.025), latao, 0.01)
    for z, a in ((0.5, 0.74), (1.88, 0.78)):
        caixa((-1.2, y - prof / 2 - 0.014, z), (0.57, 0.025, a), carvalho, 0.008)
    # gabinetes de baixo: um com a porta aberta, um com gaveta puxada
    caixa((0.32, y + 0.02, 0.1), (2.3, prof - 0.12, 0.1), preto, 0)
    for i, x in enumerate((-0.52, 0.04, 0.6, 1.16)):
        f = y - prof / 2 - 0.014
        if i == 2:  # aberto: caixa oca
            for c, t in (((x - 0.26, y, 0.52), (0.025, prof, 0.74)), ((x + 0.26, y, 0.52), (0.025, prof, 0.74)),
                         ((x, y + 0.3, 0.52), (0.52, 0.02, 0.74)), ((x, y, 0.17), (0.52, prof, 0.025)), ((x, y + 0.04, 0.52), (0.5, 0.5, 0.02))):
                caixa(c, t, dentro, 0.003)
            for k, cor in enumerate((parede, latao, pedra)):
                cilindro((x - 0.13 + k * 0.13, y - 0.08, 0.6), 0.05, 0.14, cor, chanfro=0.01)
            ang = math.radians(-112)
            caixa((x - 0.27 + math.cos(ang) * 0.27, f + math.sin(ang) * 0.27, 0.52), (0.54, 0.025, 0.72), carvalho, 0.008, (0, 0, ang))
            continue
        caixa((x, y, 0.52), (0.55, prof, 0.74), dentro, 0.004)
        if i == 1:
            for z, sai in ((0.76, 0.0), (0.52, 0.3), (0.28, 0.0)):
                caixa((x, f - sai, z), (0.53, 0.025, 0.225), carvalho, 0.008)
                caixa((x, f - sai - 0.03, z + 0.06), (0.2, 0.022, 0.018), latao, 0.006)
                if sai:
                    caixa((x, f - sai / 2, z - 0.03), (0.48, sai, 0.13), dentro, 0.004)
        else:
            caixa((x, f, 0.52), (0.53, 0.025, 0.72), carvalho, 0.008)
            caixa((x + (0.19 if i == 0 else -0.19), f - 0.03, 0.72), (0.018, 0.022, 0.2), latao, 0.006)
    caixa((0.32, y - 0.02, 0.92), (2.34, prof + 0.06, 0.05), pedra, 0.012)
    # aéreos com fita de luz
    for x in (-0.52, 0.04, 0.6, 1.16):
        caixa((x, 0.68, 1.95), (0.55, 0.36, 0.66), carvalho, 0.004)
        caixa((x, 0.488, 1.95), (0.53, 0.025, 0.64), carvalho, 0.008)
    caixa((0.32, 0.62, 1.612), (2.2, 0.03, 0.012), fita, 0)
    # torneira, cuba e uma tábua
    cilindro((0.04, 0.72, 1.12), 0.018, 0.36, latao)
    barra((0.04, 0.72, 1.3), (0.04, 0.5, 1.3), 0.03, latao)
    barra((0.04, 0.5, 1.31), (0.04, 0.5, 1.22), 0.03, latao)
    caixa((0.04, 0.48, 0.944), (0.42, 0.3, 0.006), preto, 0.002)
    caixa((0.95, 0.76, 1.12), (0.26, 0.03, 0.36), carvalho, 0.02, (-0.16, 0, 0))


def vidro():
    azul = material("azulejo", (0.88, 0.9, 0.9), 0, 0.18)
    rejunte = material("rejunte", (0.55, 0.58, 0.58), 0, 0.9)
    vid = material("vidro", (0.93, 1, 0.98), 0, 0.02, 1)
    borda = material("borda", (0.12, 0.5, 0.42), 0, 0.1)
    preto = material("preto", (0.02, 0.02, 0.022), 0.5, 0.35)
    cromo = material("cromo", (0.85, 0.86, 0.88), 1, 0.08)
    planta = material("planta", (0.06, 0.24, 0.07), 0, 0.5)
    piso = material("piso", (0.28, 0.32, 0.34), 0, 0.5)
    caixa((0, 0, 0.04), (2.6, 2.3, 0.08), piso, 0.02)
    # duas paredes de azulejo em L
    caixa((-0.05, 1.08, 1.28), (2.5, 0.08, 2.4), rejunte, 0)
    caixa((-1.26, 0.05, 1.28), (0.08, 2.14, 2.4), rejunte, 0)
    for k in range(12):
        z = 0.18 + k * 0.2
        desl = 0.2 if k % 2 else 0
        for i in range(7):
            a, b = max(-1.2, -1.2 + i * 0.4 - desl), min(1.2, -0.8 + i * 0.4 - desl)
            if b - a > 0.05:
                caixa(((a + b) / 2, 1.035, z), (b - a - 0.012, 0.02, 0.188), azul, 0.004)
            a, b = max(-0.98, -0.98 + i * 0.4 - desl), min(1.02, -0.58 + i * 0.4 - desl)
            if b - a > 0.05:
                caixa((-1.215, (a + b) / 2, z), (0.02, b - a - 0.012, 0.188), azul, 0.004)
    # box: vidro fixo, porta de correr um pouco aberta e lateral
    y = -0.45
    for x, w, dy in ((-0.72, 0.98, 0), (0.42, 0.98, -0.07)):
        caixa((x, y + dy, 1.12), (w, 0.022, 1.96), vid, 0.002)
        for s in (-1, 1):
            caixa((x + s * w / 2, y + dy, 1.12), (0.008, 0.026, 1.96), borda, 0)
        caixa((x, y + dy, 2.1), (w, 0.026, 0.008), borda, 0)
    caixa((1.0, 0.3, 1.12), (0.022, 1.42, 1.96), vid, 0.002)
    caixa((1.0, y - 0.03, 1.12), (0.05, 0.05, 2.0), preto, 0.004)
    caixa((-0.12, y - 0.035, 2.12), (2.26, 0.05, 0.05), preto, 0.006)
    caixa((-0.12, y - 0.035, 0.11), (2.26, 0.12, 0.04), preto, 0.006)
    for x in (0.12, 0.72):
        cilindro((x, y - 0.1, 2.12), 0.055, 0.03, cromo, (math.pi / 2, 0, 0), chanfro=0.006)
    cilindro((0.02, y - 0.12, 1.12), 0.018, 0.5, cromo, chanfro=0.006)
    # chuveiro, nicho e planta
    barra((-0.35, 1.0, 2.2), (-0.35, 0.5, 2.2), 0.03, cromo)
    cilindro((-0.35, 0.5, 2.16), 0.19, 0.025, cromo, chanfro=0.006)
    cilindro((-0.35, 0.99, 1.15), 0.06, 0.05, cromo, (math.pi / 2, 0, 0), chanfro=0.01)
    caixa((0.45, 1.0, 1.28), (0.62, 0.04, 0.3), preto, 0.006)
    for i, c in enumerate((azul, borda, cromo)):
        cilindro((0.28 + i * 0.16, 0.95, 1.25), 0.045, 0.19, c, chanfro=0.012)
    cilindro((1.12, -0.88, 0.2), 0.12, 0.24, azul, chanfro=0.02)
    random.seed(9)
    for i in range(15):
        a, inc = i * 2.4, random.uniform(0.25, 0.75)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(1.12 + math.cos(a) * inc * 0.2, -0.88 + math.sin(a) * inc * 0.2, 0.55 + (0.8 - inc) * 0.26))
        o = bpy.context.object
        o.scale, o.rotation_euler = (0.05, 0.012, 0.25), (0, inc, a)
        bpy.ops.object.shade_smooth()
        pronto(o, planta)


def tora():
    pinus = madeira("pinus", (0.66, 0.36, 0.14), (0.46, 0.21, 0.07), "Y")
    ipe = madeira("ipe", (0.27, 0.105, 0.04), (0.14, 0.05, 0.02), "Y")
    claro = madeira("claro", (0.76, 0.48, 0.23), (0.58, 0.32, 0.13), "Y")
    casca = material("casca", (0.12, 0.065, 0.035), 0, 0.95)
    n, l = casca.node_tree.nodes, casca.node_tree.links
    ruido, relevo, mapa, coord = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump"), n.new("ShaderNodeMapping"), n.new("ShaderNodeTexCoord")
    mapa.inputs["Scale"].default_value = (9, 9, 1.6)
    ruido.inputs["Detail"].default_value = 9
    relevo.inputs["Strength"].default_value = 1
    relevo.inputs["Distance"].default_value = 0.09
    l.new(coord.outputs["Object"], mapa.inputs["Vector"])
    l.new(mapa.outputs["Vector"], ruido.inputs["Vector"])
    l.new(ruido.outputs["Fac"], relevo.inputs["Height"])
    l.new(relevo.outputs["Normal"], n["Principled BSDF"].inputs["Normal"])
    # topo da tora com anéis
    aneis = material("aneis", (0.8, 0.55, 0.3), 0, 0.7)
    n, l = aneis.node_tree.nodes, aneis.node_tree.links
    onda, rampa, coord = n.new("ShaderNodeTexWave"), n.new("ShaderNodeValToRGB"), n.new("ShaderNodeTexCoord")
    onda.wave_type, onda.rings_direction = "RINGS", "Z"
    onda.inputs["Scale"].default_value, onda.inputs["Distortion"].default_value = 7, 1.6
    rampa.color_ramp.elements[0].color, rampa.color_ramp.elements[1].color = (0.5, 0.27, 0.11, 1), (0.84, 0.6, 0.35, 1)
    l.new(coord.outputs["Object"], onda.inputs["Vector"])
    l.new(onda.outputs["Color"], rampa.inputs["Fac"])
    l.new(rampa.outputs["Color"], n["Principled BSDF"].inputs["Base Color"])
    terra = material("terra", (0.2, 0.17, 0.12), 0, 0.95)
    caixa((0, 0, 0.03), (3.2, 2.2, 0.06), terra, 0.02)

    def tronco(x, z, r, comp, y=0.0):
        cilindro((x, y, z), r, comp, casca, (math.pi / 2, 0, 0))
        for s in (-1, 1):
            cilindro((x, y + s * comp / 2, z), r * 0.93, 0.012, aneis, (math.pi / 2, 0, 0))

    tronco(-1.0, 0.45, 0.38, 1.9)
    tronco(-0.3, 0.38, 0.31, 1.75, 0.06)
    tronco(-0.66, 0.96, 0.33, 1.8, 0.03)
    # pilha de tábuas com separadores
    random.seed(2)
    z = 0.12
    for k in range(8):
        for y in (-0.72, 0, 0.72):
            if k:
                caixa((0.78, y, z), (1.02, 0.05, 0.035), ipe, 0.003)
        z += 0.055
        for i in range(4):
            mat = (pinus, claro, pinus, ipe)[(k * 3 + i) % 4] if k < 7 else claro
            caixa((0.41 + i * 0.247, random.uniform(-0.04, 0.04), z), (0.235, random.uniform(1.8, 1.95), 0.062), mat, 0.006)
        z += 0.05
    # caibros em pé, encostados na pilha
    for i, m in enumerate((ipe, pinus, claro)):
        barra((1.52, 0.62 - i * 0.2, 0.08), (1.26, 0.62 - i * 0.2, 2.0 - i * 0.16), 0.1, m)


# ---------- peças soltas que flutuam em volta ----------
def solta_aco():
    aco = material("aco", (0.62, 0.65, 0.7), 1, 0.28)
    cilindro((0, 0, 0.75), 0.62, 0.42, aco, lados=6, chanfro=0.05)
    cilindro((0, 0, -0.25), 0.3, 1.7, aco)
    for i in range(13):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.035, location=(0, 0, -1.02 + i * 0.095), rotation=(0.05, 0, 0))
        pronto(bpy.context.object, aco)


def solta_portao():
    ferro = material("ferro", (0.05, 0.05, 0.055), 0.6, 0.35)
    latao = material("latao", (0.8, 0.55, 0.2), 1, 0.25)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.11, location=(0, 0, 0.75), rotation=(math.pi / 2, 0, 0))
    pronto(bpy.context.object, latao)
    bpy.ops.object.shade_smooth()
    cilindro((0, 0, -0.32), 0.1, 1.25, latao, chanfro=0.02)
    for z, w in ((-0.62, 0.4), (-0.84, 0.3)):
        caixa((w / 2, 0, z), (w, 0.12, 0.14), latao, 0.015)
    cilindro((0, 0, 0.22), 0.16, 0.12, ferro, chanfro=0.02)


def solta_moveis():
    m = madeira("carv", (0.5, 0.25, 0.1), (0.29, 0.125, 0.045), "X")
    latao = material("latao", (0.78, 0.5, 0.18), 1, 0.25)
    caixa((0, 0, 0), (1.9, 0.18, 1.1), m, 0.04)
    caixa((0, -0.24, 0.18), (0.8, 0.07, 0.07), latao, 0.03)
    for x in (-0.32, 0.32):
        caixa((x, -0.15, 0.18), (0.06, 0.16, 0.06), latao, 0.01)


def solta_vidro():
    v = material("vid", (0.45, 0.85, 0.75), 0, 0.02, 1)
    b = material("bor", (0.1, 0.5, 0.42), 0, 0.1)
    caixa((0, 0, 0), (1.5, 0.12, 1.5), v, 0.02)
    for c, t in (((0, 0, 0.75), (1.5, 0.125, 0.03)), ((0, 0, -0.75), (1.5, 0.125, 0.03)), ((0.75, 0, 0), (0.03, 0.125, 1.5)), ((-0.75, 0, 0), (0.03, 0.125, 1.5))):
        caixa(c, t, b, 0)


def solta_tora():
    m = madeira("lasca", (0.78, 0.48, 0.22), (0.56, 0.3, 0.12), "X")
    verts, faces, n = [], [], 90
    for i in range(n + 1):  # cavaco de plaina, em espiral
        a, r = i / n * math.pi * 4.2, 0.28 + 0.62 * i / n
        for y in (-0.42, 0.42):
            verts.append((math.cos(a) * r, y + 0.1 * math.sin(a * 0.5), math.sin(a) * r))
        if i < n:
            faces.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    o = malha("cavaco", verts, faces, m)
    s = o.modifiers.new("esp", "SOLIDIFY")
    s.thickness = 0.03
    for p in o.data.polygons:
        p.use_smooth = True


# ---------- prato, luz, câmera ----------
def prato():
    ardosia = material("ardosia", (0.012, 0.012, 0.016), 0.1, 0.32)
    latao = material("aro", (0.72, 0.46, 0.17), 1, 0.25)
    cilindro((0, 0, -0.07), 2.12, 0.14, ardosia, lados=256, chanfro=0.05)
    bpy.ops.mesh.primitive_torus_add(major_radius=2.02, minor_radius=0.012, major_segments=256, location=(0, 0, 0.002))
    pronto(bpy.context.object, latao)


def luz_area(pos, alvo, tam, forca, cor):
    bpy.ops.object.light_add(type="AREA", location=pos)
    o = bpy.context.object
    o.data.size, o.data.energy, o.data.color = tam, forca, cor
    o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()


def render(nome, montar, solta):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = bpy.context.scene
    mundo = bpy.data.worlds.new("mundo")
    c.world = mundo
    mundo.use_nodes = True
    mundo.node_tree.nodes["Background"].inputs[0].default_value = (0.8, 0.87, 1, 1)
    mundo.node_tree.nodes["Background"].inputs[1].default_value = 0.45
    montar()
    if solta:
        vazio = bpy.data.objects.new("giro", None)
        c.collection.objects.link(vazio)
        for o in list(c.objects):
            if o is not vazio and o.type == "MESH":
                o.parent = vazio
        vazio.rotation_euler = (0.35, 0.55, 0.5)
        alvo, pos, lente = (0, 0, 0), (0, -9, 2.6), 85
    else:
        prato()
        alvo, pos, lente = (0, 0, 0.86), (3.4, -10.4, 5.0), 82
    luz_area((-5, -5, 7), (0, 0, 0.8), 3, 900, (1, 0.94, 0.86))
    luz_area((6, 3, 5), (0, 0, 0.8), 2.5, 650, (0.86, 0.92, 1))
    luz_area((1, -8, 2.5), (0, 0, 0.8), 5, 170, (1, 1, 1))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    c.collection.objects.link(cam)
    cam.location, cam.data.lens = pos, lente
    cam.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    c.camera = cam
    c.render.engine = "CYCLES"
    c.cycles.samples, c.cycles.use_denoising = AMOSTRAS, True
    c.cycles.film_transparent_glass = True
    c.render.film_transparent = True
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for tipo in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
        try:
            prefs.compute_device_type = tipo
            prefs.get_devices()
            if any(d.type == tipo for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == tipo
                c.cycles.device = "GPU"
                print("PLACA", tipo, [d.name for d in prefs.devices if d.use])
                break
        except Exception:
            continue
    c.render.resolution_x = c.render.resolution_y = TAM if not solta else TAM // 3
    c.view_settings.view_transform = "AgX"
    c.view_settings.look = "AgX - Medium High Contrast"
    c.view_settings.exposure = 0.35
    c.render.image_settings.file_format, c.render.image_settings.color_mode = "PNG", "RGBA"
    c.render.filepath = os.path.join(SAIDA, nome + ".png")
    bpy.ops.render.render(write_still=True)


CENAS = {"aco": aco, "portao": portao, "moveis": moveis, "vidro": vidro, "madeira": tora,
         "solta-aco": solta_aco, "solta-portao": solta_portao, "solta-moveis": solta_moveis,
         "solta-vidro": solta_vidro, "solta-madeira": solta_tora}
for nome, f in CENAS.items():
    if not SO or nome in SO:
        render(nome, f, nome.startswith("solta"))
