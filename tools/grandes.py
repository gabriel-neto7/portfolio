# Projeto grande das páginas de ofício: cozinha, fachada de vidro, entrada com portão e varanda. Tudo em metros, no tamanho real.
# Uso: blender -b --factory-startup -P tools/grandes.py -- <pasta> <largura> <amostras> <oficio> <quadro> [<quadro>...]
#      no lugar dos quadros, perto = a foto de detalhe.
#      quadro vai de 0 (fechado, de lado, de dia) a 47 (aberto, de frente, com a luz acesa).   Ofícios: moveis vidro portao madeira
# Quadros do site: 1200 de largura, 128 amostras. Foto de perto: 1280 e 160. Depois, para WebP:
#      ffmpeg -i moveis-%02d.png -c:v libwebp -pix_fmt yuva420p -quality 72 -map_metadata -1 -start_number 0 -f image2 site/img/grande-moveis-%02d.webp
#      (vidro: 64. portao: scale=1100:825 e 52. madeira: scale=1040:780 e 48. A foto de perto vai sobre a cor clara do ofício, em 82.)
import sys, os; sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from pecas import *
from pecas import SAIDA, TAM, AM, PECA, TS
QUADROS = 48
fase = lambda t, a, b: suave(min(1, max(0, (t - a)/(b - a))))  # 0 antes de a, 1 depois de b

# --- atalhos de montagem ---
# caixa, cilindro e tábua sem os operadores do Blender: com milhares de peças na cena, cada operador custa caro
CUBO = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
def cubo(t, mat, ch): return malha("caixa", [(x*t[0]/2, y*t[1]/2, z*t[2]/2) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)], CUBO, mat, ch)
def caixa(c, t, mat, ch=.0009): o = cubo(t, mat, ch); o.location = c; return o
def tabua(c, x, y, medidas, mat, ch=.0012): x, y = Vector(x).normalized(), Vector(y).normalized(); o = cubo(medidas, mat, ch); o.matrix_world = Matrix.Translation(c) @ Matrix((x, y, x.cross(y))).transposed().to_4x4(); return o
def cil(c, r, h, mat, d=(0, 0, 1), lados=64, ch=.0008):
    pts = [(r*math.cos(i/lados*2*math.pi), r*math.sin(i/lados*2*math.pi)) for i in range(lados)]; o = malha("cil", [(x, y, z) for z in (-h/2, h/2) for x, y in pts], [tuple(range(lados))[::-1], tuple(range(lados, 2*lados))] + [(i, (i + 1) % lados, lados + (i + 1) % lados, lados + i) for i in range(lados)], mat, ch)
    for k in (0, 1): o.data.polygons[k].use_smooth = False
    o.location = c; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(d).to_track_quat("Z", "Y"); return o
def bl(x0, x1, y0, y1, z0, z1, mat, ch=.0015):
    o = caixa(((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2), (x1 - x0, y1 - y0, z1 - z0), mat, ch)
    if not ch: o.data.polygons.foreach_set("use_smooth", [False]*6)  # sem quina arredondada, a face tem de ser plana: senão o vidro reflete torto
    return o
def pn(x0, x1, y0, y1, z0, z1, mat, veio="z", ch=.0015):
    """Painel de madeira com o veio no eixo pedido."""
    d = (x1 - x0, y1 - y0, z1 - z0); v = "xyz".index(veio); a, b = sorted((i for i in range(3) if i != v), key=lambda i: -d[i])
    e = lambda i: tuple(float(j == i) for j in range(3)); return tabua(((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2), e(v), e(a), (d[v], d[a], d[b]), mat, ch)
def area(pos, alvo, tx, ty, W, cor=(1, .66, .36)):
    bpy.ops.object.light_add(type="AREA", location=pos); o = bpy.context.object; o.data.shape, o.data.size, o.data.size_y, o.data.energy, o.data.color = "RECTANGLE", tx, ty, W, cor
    o.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); return o
def acende(luzes, k):
    """Luzes (objeto, potência) e fitas (material, brilho) sobem juntas."""
    for o, W in luzes:
        if isinstance(o, bpy.types.Material): o.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = W*k
        else: o.data.energy = W*k
def ambiente(exr, forca, giro=0., sat=.5):
    for o in list(eixo.children):
        if o.type == "LIGHT": bpy.data.objects.remove(o)
    env.image = bpy.data.images.load(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "studiolights", "world", exr)); hs.inputs["Saturation"].default_value = sat
    mp.inputs["Rotation"].default_value = (0, 0, giro); ceu(forca)
def ceu(forca): n["Background"].inputs[1].default_value = forca
def parede(nome, cor, grao=.35):
    s = No(nome); m = s.ruido(3, 5, .6); s.relevo(s.ruido(55, 6, .6), grao, .0015); s.p.inputs["Specular IOR Level"].default_value = .25
    return s.liga(cor=s.mix(m, tuple(c*.90 for c in cor), cor), aspero=.85, metal=0.)
def vidraca(nome, cor=(.93, .97, .95), forca=1.):
    """Vidro de obra: deixa ver e deixa a luz passar, com reflexo que cresce de lado. Bem mais limpo de calcular que o vidro com refração. Só a face de fora reflete."""
    m = bpy.data.materials.new(nome); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.remove(n["Principled BSDF"])
    f, t, g, x, k, lp, c = (n.new("ShaderNode" + q) for q in ("Fresnel", "BsdfTransparent", "BsdfGlossy", "MixShader", "Math", "LightPath", "Math"))
    f.inputs["IOR"].default_value = 1.5; t.inputs["Color"].default_value = (*cor, 1); g.inputs["Roughness"].default_value = 0; k.operation = c.operation = "MULTIPLY"; k.inputs[1].default_value = forca
    l.new(f.outputs[0], k.inputs[0]); l.new(k.outputs[0], c.inputs[0]); l.new(lp.outputs["Is Camera Ray"], c.inputs[1]); g_, v = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeMath"); v.operation = "SUBTRACT"; v.use_clamp = True; l.new(c.outputs[0], v.inputs[0]); l.new(g_.outputs["Backfacing"], v.inputs[1]); l.new(v.outputs[0], x.inputs["Fac"]); l.new(t.outputs[0], x.inputs[1]); l.new(g.outputs[0], x.inputs[2]); l.new(x.outputs[0], n["Material Output"].inputs["Surface"]); return m
def pedra(nome, base, veia, esc=2.2, asp=.22):
    s = No(nome); a = s.ruido(esc, 10, .62, 1.6); v = s.rampa(s.conta("ABSOLUTE", s.conta("SUBTRACT", a, .5), 0), (0., 1.), (.035, 0.))
    cor = s.mix(s.conta("MULTIPLY", v, .55), s.mix(s.ruido(260, 3), tuple(c*.93 for c in base), base), veia); return s.liga(cor=cor, aspero=asp, metal=0.)
def azulejos(x0, x1, z0, z1, y, tw, th, tons, fura=lambda x, z: False):
    """Revestimento esmaltado: cada peça com um tom e uma leve inclinação."""
    s = No("azulejo"); ob = s.n.new("ShaderNodeObjectInfo"); cor = s.rampa(ob.outputs["Random"], *zip((0., .5, 1.), tons)); s.relevo(s.ruido(16, 3), .25, .003)
    s.p.inputs["Coat Weight"].default_value = .45; s.p.inputs["Coat Roughness"].default_value = .08; m = s.liga(cor=cor, aspero=.20, metal=0.)
    nx, nz = round((x1 - x0)/tw), round((z1 - z0)/th); tw, th = (x1 - x0)/nx, (z1 - z0)/nz; mod = bl(-tw/2 + .0012, tw/2 - .0012, -.004, .004, -th/2 + .0012, th/2 - .0012, m, .0016)
    for i in range(nx):
        for k in range(nz):
            x, z = x0 + (i + .5)*tw, z0 + (k + .5)*th
            if not fura(x, z): o = mod.copy(); C.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (random.uniform(-.006, .006), 0, random.uniform(-.006, .006))
    mod.location = (0, 0, -50)
def taco(x0, x1, y0, y1, z, larg, comp, mat, veio="x"):
    """Piso de réguas com juntas desencontradas."""
    a0, a1, b0, b1 = (x0, x1, y0, y1) if veio == "x" else (y0, y1, x0, x1); nb = round((b1 - b0)/larg); larg = (b1 - b0)/nb
    for i in range(nb):
        a = a0 - comp*((i*.37) % 1)
        while a < a1:
            p, q = max(a, a0), min(a + comp, a1)
            if q - p > .02:
                bb = (b0 + i*larg + .0008, b0 + (i + 1)*larg - .0008); r = (p + .0008, q - .0008, *bb) if veio == "x" else (*bb, p + .0008, q - .0008); pn(*r, z - .014, z, mat, veio, .0012)
            a += comp
def foto(arquivo, larg, alt, amostras, exp=0.):
    R, Y = C.render, C.cycles; R.engine = "CYCLES"; Y.samples, Y.use_denoising, Y.max_bounces, Y.transmission_bounces, Y.transparent_max_bounces = amostras, True, 10, 10, 16
    R.film_transparent = True; Y.film_transparent_glass = False; Y.sample_clamp_indirect = 4; Y.caustics_reflective = Y.caustics_refractive = False; R.use_persistent_data = True
    P = bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type = "OPTIX"; P.get_devices()
    for d in P.devices: d.use = d.type == "OPTIX"
    Y.device, Y.denoiser = "GPU", "OPTIX"; R.resolution_x, R.resolution_y = larg, alt; V = C.view_settings; V.view_transform, V.look, V.exposure = "AgX", "AgX - Medium High Contrast", exp
    R.image_settings.file_format, R.image_settings.color_mode, R.filepath = "PNG", "RGBA", arquivo; bpy.ops.render.render(write_still=True)

# --- louça e objetos de casa ---
def pratos(c, r, k, mat): [torno([(0, .002), (r*.55, .002), (r*.62, .004), (r*.95, .016), (r, .019), (r*.985, .021), (r*.60, .009), (0, .007)], mat, (c[0] + random.uniform(-.002, .002), c[1], c[2] + i*.0085)) for i in range(k)]
def tigela(c, r, h, mat): torno([(0, 0), (r*.48, 0), (r*.52, h*.06), (r*.86, h*.5), (r, h), (r*.96, h), (r*.80, h*.5), (r*.40, h*.12), (0, h*.09)], mat, c)
def copo(c, r, h, mat): torno([(0, 0), (r*.82, 0), (r*.86, .003), (r, h), (r*.94, h), (r*.80, .008), (0, .008)], mat, c, lados=96)
def pote(c, r, h, vid, cheio, tampa):
    torno([(0, 0), (r, 0), (r, h*.88), (r*.93, h*.95), (r*.90, h*.95), (r*.90, h*.86), (r*.95, h*.86), (r*.95, .005), (0, .005)], vid, c, lados=96); cil((c[0], c[1], c[2] + .006 + h*.32), r*.94, h*.62, cheio, lados=96, ch=.003); cil((c[0], c[1], c[2] + h*.97 + .008), r*.95, .022, tampa, lados=96, ch=.003)
def garrafinha(c, r, h, mat, tampa): torno([(0, 0), (r*.94, 0), (r, .004), (r, h*.58), (r*.86, h*.68), (r*.36, h*.80), (r*.34, h*.95), (r*.42, h*.955), (r*.42, h*.97), (0, h*.97)], mat, c, lados=96); cil((c[0], c[1], c[2] + h*.985), r*.36, h*.05, tampa, lados=48, ch=.001)
def panela(c, r, h, mat, cabo, tampa=True):
    torno([(0, 0), (r*.95, 0), (r, .008), (r, h), (r*1.03, h + .002), (r*.97, h + .002), (r*.97, .010), (0, .010)], mat, c)
    if tampa: torno([(r*1.01, 0), (r*1.01, .004), (r*.7, .018), (r*.2, .027), (0, .028)], mat, (c[0], c[1], c[2] + h + .002)); torno([(.006, 0), (.006, .012), (.017, .020), (.017, .026), (0, .029)], cabo, (c[0], c[1], c[2] + h + .029), lados=64)
    for s in (-1, 1): tubo([(c[0] + s*r, c[1] - .035, c[2] + h*.8), (c[0] + s*(r + .035), c[1] - .032, c[2] + h*.82), (c[0] + s*(r + .035), c[1] + .032, c[2] + h*.82), (c[0] + s*r, c[1] + .035, c[2] + h*.8)], .006, cabo)
def vaso(c, r, h, mat, alt, k, sem=3):
    torno([(0, 0), (r*.72, 0), (r*.78, .004), (r, h), (r*.93, h), (r*.86, h*.88), (0, h*.88)], mat, c); folhagem((c[0], c[1], c[2] + h*.88), alt, k, sem)

def moveis():
    """Cozinha planejada de 3,3 m: torre com forno, gavetões, pia, armário aéreo e nicho."""
    NO = madeira("nogueira", (.215, .100, .045), (.110, .047, .020), .0060, (.10, -.34), aspero=.50); CA = madeira("carvalho", (.50, .335, .185), (.37, .225, .110), .0050, (.06, -.30), aspero=.5)
    PI = madeira("piso", (.56, .45, .325), (.44, .335, .225), .0050, (.03, -.12), aspero=.42); LAC = liso("laca", (.62, .575, .50), .42, 0., .12); PAR = parede("parede", (.68, .61, .52)); QZ = pedra("quartzo", (.74, .71, .66), (.40, .35, .30))
    PR = liso("preto", (.018, .018, .019), .40, .4, .3); IN = INOX(); LA = escovado("latao", (.70, .47, .22), .30); VP = liso("vidro preto", (.008, .008, .009), .06); BR = liso("louca", (.72, .69, .63), .30, 0., .15); TE = liso("barro", (.40, .165, .085), .62, 0., .6)
    AZL = liso("azul", (.045, .085, .115), .30); FER = liso("ferro", (.022, .022, .022), .62, .2, .6); VI = vidraca("vidro"); ESC = liso("rodape", (.030, .026, .024), .5); VAO = .0035
    LED = luz_led("led", (1, .70, .42), 0); TELA = luz_led("tela", (.95, .55, .25), 0); luzes = [(LED, 7.), (TELA, 2.)]; mov = []
    # casca: piso, parede e base
    bl(-1.80, 1.80, -1.27, .14, -.09, -.014, liso("contrapiso", (.10, .095, .09), .8), .006); taco(-1.79, 1.79, -1.26, .02, 0, .16, 1.25, PI); bl(-1.80, 1.80, .02, .14, -.014, 2.62, PAR, .004)
    # torre: laterais de nogueira, forno, micro-ondas, gavetão e porta de cima
    F = -.60  # frente dos módulos de baixo
    def cx(x0, x1, y0, z0, z1, m=CA, tampo=True):  # corpo do módulo, aberto na frente
        for a, b in ((x0, x0 + .018), (x1 - .018, x1)): pn(a, b, y0, 0, z0, z1, m)
        pn(x0 + .018, x1 - .018, y0, 0, z0, z0 + .018, m, "x"); tampo and pn(x0 + .018, x1 - .018, y0, 0, z1 - .018, z1, m, "x"); pn(x0 + .018, x1 - .018, -.010, 0, z0, z1, m)
    def puxa(x0, x1, y, z, mat=LA):  # puxador de barra, em pé ou deitado
        if x0 == x1: a, b, d = (x0, y - .030, z[0]), (x0, y - .030, z[1]), (0, 0, 1)
        else: a, b, d = (x0, y - .030, z), (x1, y - .030, z), (1, 0, 0)
        L = (Vector(b) - Vector(a)).length; cil((Vector(a) + Vector(b))/2, .0052, L, mat, d, 48, .001)
        for q in (.10, .90): p = Vector(a).lerp(Vector(b), q); cil(p + Vector((0, .015, 0)), .0042, .030, mat, (0, 1, 0), 32, .0005)
    def gaveta(x0, x1, z0, z1, curso, ini, mat=NO, dentro=None, y0=F):
        def m():
            pn(x0 + VAO/2, x1 - VAO/2, y0 - .020, y0 - .001, z0 + VAO/2, z1 - VAO/2, mat, "x", .0018); puxa((x0 + x1)/2 - (x1 - x0)*.30, (x0 + x1)/2 + (x1 - x0)*.30, y0 - .020, z1 - .055)
            h = .10; a, b, zb = x0 + .032, x1 - .032, z0 + .022
            for q in (a, b - .013): pn(q, q + .013, y0, -.07, zb, zb + h, CA, "y")
            pn(a, b, -.083, -.07, zb, zb + h, CA, "x"); pn(a, b, y0, -.07, zb, zb + .010, CA, "x")
            if dentro: dentro(a + .013, b - .013, zb + .010)
        g = grupo(m); mov.append((g, "y", -curso, *ini))
    def porta(x0, x1, y0, z0, z1, lado, ang, ini, mat, cabo, veio="z"):  # lado -1: dobradiça na esquerda
        def m():
            pn(x0 + VAO/2, x1 - VAO/2, y0 - .020, y0 - .001, z0 + VAO/2, z1 - VAO/2, mat, veio, .0018); xp = x1 - .035 if lado < 0 else x0 + .035; puxa(xp, xp, y0 - .020, cabo)
        g = grupo(m, (x0 if lado < 0 else x1, y0 - .001, 0)); mov.append((g, "r", math.radians(ang)*(-1 if lado < 0 else 1), *ini))
    X = -1.65; cx(X, X + .60, F, .10, .74, NO); cx(X, X + .60, F, .74, 1.36, NO); cx(X, X + .60, F, 1.36, 1.76, NO); cx(X, X + .60, F, 1.76, 2.30, NO)
    pn(X - .018, X, F - .020, 0, .0, 2.32, NO); pn(X + .60, X + .618, F - .020, 0, .0, 2.32, NO); pn(X, X + .60, F - .020, 0, 2.30, 2.32, NO, "x")
    gaveta(X, X + .60, .10, .42, 0, (.9, 1)); gaveta(X, X + .60, .42, .74, 0, (.9, 1)); porta(X, X + .60, F, 1.76, 2.30, -1, 0, (.9, 1), NO, (1.80, 1.96))
    def aparelho(z0, z1, painel_z):
        bl(X + .004, X + .596, F - .022, F + .02, z0 + .003, z1 - .003, VP, .003); bl(X + .004, X + .596, F - .0245, F - .020, *painel_z, IN, .001)
    aparelho(.74, 1.36, (1.245, 1.352)); bl(X + .05, X + .55, F - .0232, F - .021, .80, 1.15, liso("visor", (.020, .017, .015), .03), .001)
    cil((X + .30, F - .062, 1.205), .0095, .50, IN, (1, 0, 0), 64, .001); [cil((X + .30 + s*.225, F - .042, 1.205), .007, .040, IN, (0, 1, 0), 48, .001) for s in (-1, 1)]
    for s in (-.20, .20): cil((X + .30 + s, F - .034, 1.298), .021, .020, IN, (0, -1, 0), 96, .002); bl(X + .30 + s - .0012, X + .30 + s + .0012, F - .0455, F - .0435, 1.302, 1.316, PR, 0)
    bl(X + .235, X + .365, F - .0252, F - .024, 1.276, 1.320, VP, .0005); [bl(X + .262 + i*.022 + (.008 if i > 1 else 0), X + .274 + i*.022 + (.008 if i > 1 else 0), F - .0256, F - .0250, 1.288, 1.308, TELA, 0) for i in range(4)]
    aparelho(1.36, 1.76, (1.362, 1.385)); bl(X + .45, X + .452, F - .0235, F - .021, 1.40, 1.745, IN, 0); cil((X + .425, F - .055, 1.572), .0080, .28, IN, (0, 0, 1), 64, .001); [cil((X + .425, F - .038, 1.572 + s*.12), .006, .034, IN, (0, 1, 0), 48, .001) for s in (-1, 1)]
    bl(X + .475, X + .570, F - .0236, F - .0215, 1.69, 1.725, liso("vis", (.012, .010, .009), .1), 0)
    for i in range(12): cil((X + .490 + (i % 3)*.032, F - .0225, 1.655 - (i//3)*.030), .0065, .0012, liso("tecla", (.30, .30, .30), .4), (0, 1, 0), 32, 0)
    # pano de prato na barra do forno
    PN = No("pano"); q = PN.n.new("ShaderNodeSeparateXYZ"); PN.l.new(PN.local, q.inputs[0]); fx = PN.conta("GREATER_THAN", PN.conta("FRACT", PN.conta("MULTIPLY", q.outputs[2], 21), 0), .82); PN.relevo(PN.ruido(900, 2), .5, .0006); PN = PN.liga(cor=PN.mix(fx, (.70, .66, .58), (.30, .055, .045)), aspero=.95, metal=0.)
    vs, fs = [], []
    for k in range(41):
        q = k/40; z, y = (1.2155 - .36*(q - .2)/.8, F - .074) if q > .25 else (1.2165 - .22*(.2 - q)/.2 if q < .15 else 1.2165, F - .050 if q < .15 else F - .050 - .024*(q - .15)/.10)
        for i in range(31): u = i/30; vs.append((X + .10 + .19*u + .004*math.sin(k*.2), y - (.006*math.sin(u*17 + 1) + .003*math.sin(u*31))*min(1, abs(q - .2)*4), z))
        if k: j = k*31; fs += [(j - 31 + i, j - 30 + i, j + 1 + i, j + i) for i in range(30)]
    o = malha("pano", vs, fs, PN); o.modifiers.new("s", "SOLIDIFY").thickness = .0022; u = o.modifiers.new("u", "SUBSURF"); u.levels = u.render_levels = 1
    # módulos de baixo
    A, B, D, E = X + .618, -.212, .608, 1.65
    bl(A, E, F + .06, -.02, 0, .10, ESC, .001); [cx(a, b, F, .10, .86, tampo=False) for a, b in ((A, B), (B, D), (D, E - .42), (E - .42, E))]; pn(E, E + .018, F - .020, 0, 0, .86, NO)
    def panelas(a, b, z): panela((a + .18, -.38, z), .115, .155, AZL, LA); panela((a + .50, -.42, z), .135, .125, IN, PR); panela((a + .36, -.18, z), .085, .15, liso("esmalte2", (.55, .50, .42), .22), LA)
    def talheres(a, b, z):
        for i in range(1, 5): pn(a + (b - a)*i/5 - .003, a + (b - a)*i/5 + .003, F + .02, -.12, z, z + .055, CA, "y")
        for i in range(5):
            for k in range(7 if i < 4 else 3):
                x = a + (b - a)*(i + .5)/5 + random.uniform(-.026, .026); y, z_ = F + .20 + random.uniform(-.02, .02), z + .004 + k*.0032
                bl(x - .0035, x + .0035, y - .10, y + .05, z_, z_ + .0022, IN, .0008); o = cil((x, y + .075, z_ + .0015), .0145 if i % 2 else .010, .0024, IN, lados=48, ch=.0008); o.scale = (1, 1.7, 1)
    def tigelas(a, b, z): [tigela((a + .13, -.42, z + i*.022), .095, .065, BR) for i in range(4)]; [tigela((a + .36, -.40, z + i*.026), .115, .075, TE) for i in range(3)]; pratos((a + .24, -.20, z), .10, 7, BR)
    h = (.86 - .10)/3
    gaveta(A, B, .10, .10 + .30, .0, (.9, 1)); gaveta(A, B, .40, .70, .44, (.42, .86), dentro=panelas); gaveta(A, B, .70, .86, .0, (.9, 1))
    porta(B, (B + D)/2, F, .10, .86, -1, 0, (.9, 1), NO, (.62, .80)); porta((B + D)/2, D, F, .10, .86, 1, 0, (.9, 1), NO, (.62, .80))
    G = E - .42; gaveta(D, G, .10, .40, .0, (.9, 1)); gaveta(D, G, .40, .70, .24, (.52, .92), dentro=tigelas); gaveta(D, G, .70, .86, .42, (.46, .88), dentro=talheres)
    porta(G, E, F, .10, .86, 1, 108, (.38, .84), NO, (.62, .80)); pn(G + .02, E - .02, -.56, -.012, .47, .486, CA, "x")
    for i, (x, r, h_) in enumerate(((.07, .044, .19), (.17, .044, .19), (.28, .052, .15))): pote((G + .04 + x, -.46, .486), r, h_, VI, (liso("grao", (.42, .25, .10), .9, 0., 1.), liso("feijao", (.09, .030, .020), .7, 0., 1.), liso("arroz", (.66, .60, .48), .9, 0., 1.))[i], LA)
    for i, x in enumerate((.075, .17, .265)): garrafinha((G + .04 + x, -.45, .118), .037, .29, (liso("azeite", (.055, .060, .012), .08), liso("vinho", (.025, .010, .012), .08), liso("azeite2", (.055, .060, .012), .08))[i], PR)
    # tampo com a cuba embutida e a torneira
    yt, cu = F - .035, (-.02, .43, -.51, -.13); z0, z1 = .86, .90; PE = E + .030
    for r in ((A, cu[0], yt, 0), (cu[1], PE, yt, 0), (cu[0], cu[1], yt, cu[2]), (cu[0], cu[1], cu[3], 0)): bl(*r, z0, z1, QZ, .0)
    bl(A, PE, yt - .0006, yt + .002, z0 - .012, z1, QZ, .002)
    a, b, c, d = cu
    for r in ((a - .004, a, c, d), (b, b + .004, c, d), (a, b, c - .004, c), (a, b, d, d + .004)): bl(*r, .69, .872, IN, 0)
    bl(a, b, c, d, .686, .690, IN, 0); cil(((a + b)/2, (c + d)/2, .691), .045, .003, IN, ch=.001); xt = (a + b)/2 + .06
    cil((xt, -.075, .906), .026, .012, PR, ch=.002); tubo([(xt, -.075, .90), (xt, -.075, 1.10), (xt, -.075, 1.235), (xt, -.14, 1.285), (xt, -.235, 1.285), (xt, -.275, 1.22), (xt, -.275, 1.155)], .0125, PR, lados=40); cil((xt, -.275, 1.150), .0155, .030, PR, ch=.002); cil((xt + .036, -.075, .955), .0065, .060, PR, (1, 0, .35), 48, .002)
    # cooktop a gás com grelhas
    x0 = (A + B)/2; bl(x0 - .29, x0 + .29, -.545, -.085, .900, .906, VP, .0025)
    for sx in (-1, 1):
        for y, r in ((-.43, .036), (-.20, .046)):
            q = x0 + sx*.155; torno([(0, 0), (r*1.35, 0), (r*1.35, .006), (r, .010), (r, .020), (r*1.05, .022), (r*.95, .029), (0, .030)], FER, (q, y, .906), lados=96)
            for g in range(4): a = g*math.pi/2; bl(-.0045, .0045, -.0045, .0045, 0, .032, FER, .002).location = (q + math.cos(a)*.100, y + math.sin(a)*.100, .922); o = bl(-.040, .040, -.0045, .0045, -.0045, .0045, FER, .002); o.location, o.rotation_euler = (q + math.cos(a)*.066, y + math.sin(a)*.066, .940), (0, 0, a)
            for s in (-1, 1): bl(q - .108, q + .108, y + s*.104 - .0045, y + s*.104 + .0045, .933, .943, FER, .002); bl(q + s*.104 - .0045, q + s*.104 + .0045, y - .108, y + .108, .933, .943, FER, .002)
    for i in range(4): cil((x0 - .075 + i*.050, -.515, .918), .015, .022, IN, ch=.0025)
    panela((x0 - .155, -.20, .945), .105, .115, liso("esmalte", (.33, .045, .030), .22), LA)
    # revestimento, aéreos, coifa embutida e nicho
    azulejos(A, PE, .90, 1.50, .012, .075, .15, ((.42, .47, .40), (.50, .54, .46), (.60, .62, .53))); U, Z0, Z1 = -.35, 1.50, 2.30
    cx(A, B, U, Z0 + .10, Z1, NO); cx(B, D, U, Z0, Z1, CA); cx(D, E, U, Z0, Z1, NO); pn(E, E + .018, U - .02, 0, Z0, Z1, NO); pn(A, B, U - .02, 0, Z0 + .082, Z0 + .10, NO, "x")
    bl(A + .012, B - .012, U - .055, -.01, Z0 + .040, Z0 + .082, IN, .003); [bl(x0 + s*.19 - .15, x0 + s*.19 + .15, U + .01, -.06, Z0 + .037, Z0 + .041, liso("filtro", (.32, .32, .33), .4, 1.), .001) for s in (-1, 1)]
    porta(A, x0, U, Z0 + .10, Z1, -1, 0, (.9, 1), LAC, (1.64, 1.80)); porta(x0, B, U, Z0 + .10, Z1, 1, 0, (.9, 1), LAC, (1.64, 1.80))
    m_ = (B + D)/2; porta(B, m_, U, Z0, Z1, -1, 104, (.30, .74), LAC, (1.54, 1.72)); porta(m_, D, U, Z0, Z1, 1, 112, (.36, .80), LAC, (1.54, 1.72))
    for z in (1.765, 2.03): pn(B + .02, D - .02, U + .02, -.012, z, z + .016, CA, "x")
    pratos((B + .17, -.17, 1.519), .125, 9, BR); pratos((B + .42, -.17, 1.519), .095, 7, AZL); [tigela((B + .66, -.17, 1.519 + i*.024), .078, .060, TE) for i in range(4)]
    for i in range(6): copo((B + .10 + i*.082, -.22 + .09*(i % 2), 1.782), .034, .115, VI)
    for i in range(3): copo((B + .60 + i*.075, -.15 - .05*(i % 2), 1.782), .036, .085, BR)
    [tigela((B + .20, -.17, 2.047 + i*.03), .12, .085, BR) for i in range(3)]; garrafinha((B + .47, -.17, 2.047), .05, .21, TE, LA); torno([(0, 0), (.055, 0), (.075, .05), (.060, .13), (.045, .15), (.040, .15), (0, .13)], BR, (B + .66, -.17, 2.047))
    for z in (1.765, 2.03): pn(D + .02, E - .02, U, -.012, z, z + .025, NO, "x")
    # nicho aberto: livros, vasos e planta
    LIV = [liso(f"livro{i}", c, .6, 0., .4) for i, c in enumerate(((.30, .050, .035), (.58, .52, .42), (.050, .095, .11), (.42, .25, .09), (.10, .12, .075)))]; x = D + .07
    for i in range(9): e, a = random.uniform(.018, .034), random.uniform(.19, .235); bl(x, x + e, U + .05 + random.uniform(0, .012), -.10, 1.518, 1.518 + a, LIV[i*2 % 5], .002); bl(x + .002, x + e - .002, U + .055, -.099, 1.5195, 1.5175 + a + .0008, LIV[1], 0); x += e + .0008
    torno([(0, 0), (.050, 0), (.085, .06), (.070, .13), (.030, .17), (.034, .19), (.028, .19), (0, .16)], TE, (E - .36, -.17, 1.518)); vaso((E - .15, -.17, 1.518), .060, .085, BR, .20, 22, 4)
    [tigela((D + .19, -.17, 1.790 + i*.028), .105, .075, (BR, TE, BR)[i]) for i in range(3)]; garrafinha((D + .44, -.18, 1.79), .040, .20, liso("ambar", (.13, .055, .012), .1), LA); garrafinha((D + .55, -.15, 1.79), .036, .165, liso("verde", (.05, .075, .045), .1), LA); torno([(0, 0), (.055, 0), (.060, .10), (.050, .12), (.044, .12), (0, .10)], AZL, (E - .20, -.17, 1.79))
    vaso((D + .22, -.17, 2.055), .070, .085, TE, .17, 24, 8); bl(D + .50, D + .80, -.30, -.08, 2.055, 2.16, madeira("caixa", (.50, .335, .185), (.37, .225, .110), .004, (.02, -.1)), .004)
    # bancada: tábuas, frutas, potes, chaleira
    for i, (w_, h_, x, mt) in enumerate(((.25, .38, 1.02, CA), (.20, .29, 1.15, NO))): o = pn(-w_/2, w_/2, -.010, .010, 0, h_, mt, "z", .006); o.matrix_world = Matrix.Translation((x, -.050 - i*.032, .902)) @ Matrix.Rotation(-.10, 4, "X") @ o.matrix_world
    torno([(0, .012), (.05, .0), (.055, .004), (.13, .055), (.148, .082), (.143, .084), (.12, .060), (0, .018)], TE, (1.36, -.33, .900)); LAR = [liso(f"fruta{i}", c, .42, 0., .8) for i, c in enumerate(((.62, .20, .015), (.38, .40, .030), (.45, .040, .022)))]
    for i, (x, y, z) in enumerate(((-.055, -.02, .058), (.045, -.045, .060), (.02, .055, .058), (-.04, .06, .062), (.0, .0, .115))): bpy.ops.mesh.primitive_uv_sphere_add(radius=.039, segments=48, ring_count=24, location=(1.36 + x, -.33 + y, .905 + z)); o = bpy.context.object; o.scale.z = .92; fim(o, LAR[(0, 1, 2, 0, 0)[i]])
    pote((.66, -.13, .90), .052, .20, VI, liso("macarrao", (.62, .40, .12), .8, 0., 1.), LA); pote((.78, -.12, .90), .052, .15, VI, liso("cafe", (.045, .020, .010), .8, 0., 1.), LA); garrafinha((-.115, -.11, .90), .034, .27, liso("azeite3", (.055, .060, .012), .08), PR)
    vaso((1.53, -.13, .90), .062, .10, BR, .24, 26, 6)
    # luzes: fita embaixo do aéreo, dentro do nicho e do armário, coifa e um spot no teto
    for a, b in ((B + .03, D - .03), (D + .03, E - .03)): bl(a, b, -.060, -.048, Z0 - .008, Z0 - .001, LED, 0); luzes.append((area(((a + b)/2, -.10, Z0 - .012), ((a + b)/2, -.09, 0), b - a, .03, 9), 9))
    luzes += [(area((x0 + s*.2, -.20, Z0 + .034), (x0 + s*.2, -.24, 0), .06, .06, 2.5), 2.5) for s in (-1, 1)]
    for z in (1.762, 2.027, 2.278): bl(D + .05, E - .05, -.040, -.030, z - .005, z, LED, 0); luzes.append((area(((D + E)/2, -.05, z - .008), ((D + E)/2, -.10, 0), E - D - .1, .02, 2.2), 2.2))
    for z in (1.762, 2.027, 2.278): luzes.append((area((m_, U + .035, z - .004), (m_, -.10, z - .3), .74, .015, 1.8), 1.8))
    ambiente("interior.exr", .5, 1.2, .35); janela = area((3.2, -3.4, 2.7), (0, -.2, .9), 2.6, 2.2, 190, (1, .955, .90)); enche = area((-3.5, -3.8, 2.2), (-.2, -.2, 1.), 2.2, 2.4, 60, (.90, .95, 1))
    def anima(t):
        for g, eixo_, v, a, b in mov:
            if eixo_ == "y": g.location.y = v*fase(t, a, b)
            else: g.rotation_euler.z = v*fase(t, a, b)
        acende(luzes, fase(t, .22, .50)); q = 1 - .40*fase(t, .10, .55); janela.data.energy, enche.data.energy = 190*q, 60*q; ceu(.5*q)
    return anima, dict(giro=-52, arco=-34, largura=4.98, alvo=(0, -.45, 1.08), altura=17, dist=9.5, desvio=(-.065, .0)), .15

# --- jardim e móveis de sala ---
def grama(x0, x1, y0, y1, z, n, alt=.055):
    """Gramado de verdade: uma folha por vez, cada uma torta para um lado."""
    G = No("grama"); m = G.ruido(2.2, 4); G = G.liga(cor=G.mix(G.rampa(m, (.35, 0.), (.65, 1.)), (.060, .135, .028), (.125, .190, .045)), aspero=.6, metal=0.); vs, fs = [], []
    for i in range(n):
        x, y, a, h, q = random.uniform(x0, x1), random.uniform(y0, y1), random.uniform(0, 6.283), alt*random.uniform(.5, 1.15), random.uniform(.1, .7)*alt; c, s_ = math.cos(a)*.0022, math.sin(a)*.0022; dx, dy = -math.sin(a)*q, math.cos(a)*q
        k = len(vs); vs += [(x - c, y - s_, z), (x + c, y + s_, z), (x + c*.7 + dx*.4, y + s_*.7 + dy*.4, z + h*.6), (x - c*.7 + dx*.4, y - s_*.7 + dy*.4, z + h*.6), (x + dx, y + dy, z + h)]; fs += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
    malha("grama", vs, fs, G); bl(x0, x1, y0, y1, z - .05, z + .004, liso("terra", (.060, .075, .025), .95, 0., 1.), .002)
def arbusto(c, r, h, n, cor=(.045, .115, .035), sem=5, folha=.055):
    """Moita: folhas pequenas espalhadas numa bola irregular, viradas para fora."""
    rnd = random.Random(sem); V = liso("moita", cor, .45, 0., .3); vs, fs = [], []
    for i in range(n):
        a, b, q = rnd.uniform(0, 6.283), math.acos(rnd.uniform(-.55, 1)), rnd.random()**.35; f = 1 + .16*math.sin(3*a + sem) + .10*math.sin(5*b + a*2); d = Vector((math.sin(b)*math.cos(a), math.sin(b)*math.sin(a), math.cos(b)*h/r)); p = Vector(c) + d*r*q*f
        n_ = (d + Vector((rnd.uniform(-.7, .7), rnd.uniform(-.7, .7), rnd.uniform(-.1, .9)))).normalized(); u = n_.cross(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), .3))).normalized(); w_ = n_.cross(u); L = folha*rnd.uniform(.6, 1.2); k = len(vs)
        vs += [tuple(p), tuple(p + u*L*.45 + w_*L*.24 + n_*L*.05), tuple(p + u*L), tuple(p + u*L*.45 - w_*L*.24 + n_*L*.05)]; fs += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    return malha("moita", vs, fs, V)
def tecido(nome, cor, fio=520):
    s = No(nome); a, b = s.ruido(fio, 2, .5, 0, (1, .12, .12)), s.ruido(fio, 2, .5, 0, (.12, 1, 1)); f = s.conta("ADD", s.conta("MULTIPLY", a, .5), s.conta("MULTIPLY", b, .5)); s.relevo(f, .5, .0015); s.relevo(s.ruido(9, 3), .25, .010)
    s.p.inputs["Sheen Weight"].default_value = .25; return s.liga(cor=s.mix(f, tuple(c*.72 for c in cor), cor), aspero=.92, metal=0.)
def fofo(c, t, mat, e=.30, rot=(0, 0, 0)):
    """Almofada: caixa inchada, de quinas moles."""
    pot = lambda v: math.copysign(abs(v)**e, v); vs, fs, nu, nv = [], [], 64, 32
    for j in range(nv + 1):
        b = -math.pi/2 + j/nv*math.pi
        for i in range(nu): a = i/nu*2*math.pi; vs.append((t[0]/2*pot(math.cos(b))*pot(math.cos(a)), t[1]/2*pot(math.cos(b))*pot(math.sin(a)), t[2]/2*pot(math.sin(b))))
        if j: fs += [((j - 1)*nu + i, (j - 1)*nu + (i + 1) % nu, j*nu + (i + 1) % nu, j*nu + i) for i in range(nu)]
    o = malha("fofo", vs, fs, mat); o.location, o.rotation_euler = c, rot; w_ = o.modifiers.new("w", "WELD"); w_.merge_threshold = 1e-4; return o
def cortina(x0, x1, y, z0, z1, mat, dobras):
    vs, fs, n_ = [], [], dobras*14
    for k in range(13):
        for i in range(n_ + 1): u, q = i/n_, k/12; vs.append((x0 + (x1 - x0)*u, y + .038*math.sin(u*dobras*6.283)*(.55 + .45*q) + .010*math.sin(u*13 + q*3), z1 - (z1 - z0)*q))
        if k: j = k*(n_ + 1); fs += [(j - n_ - 1 + i, j - n_ + i, j + 1 + i, j + i) for i in range(n_)]
    return malha("cortina", vs, fs, mat)
def spot(x, y, z, W, luzes, alvo=None, aro=None, cor=(1, .70, .42)):
    """Embutido de teto: aro, fundo aceso e a luz."""
    F = bpy.data.materials.get("foco") or luz_led("foco", (1, .74, .48), 0); torno([(.030, 0), (.045, 0), (.047, .003), (.045, .006), (.030, .006), (.030, 0)], aro, (x, y, z - .006), lados=64); cil((x, y, z - .002), .030, .002, F, lados=48, ch=0)
    if not any(l[0] == F for l in luzes): luzes.append((F, 14.))
    luzes.append((area((x, y, z - .012), alvo or (x, y, 0), .06, .06, W, cor), W))

def fachada():
    """Sala com fachada de vidro: quatro folhas de correr, canto envidraçado, e a casa acende quando escurece."""
    AL = liso("aluminio", (.022, .023, .025), .38, .3, .25); VD = vidraca("vidro", (.95, .982, .970), .62); BORDA = liso("borda", (.10, .36, .28), .15); CI = parede("cimento", (.42, .41, .39), .5); PAR = parede("parede", (.70, .655, .585)); LAJE = parede("laje", (.66, .64, .60), .3)
    CU = madeira("cumaru", (.33, .150, .062), (.200, .080, .030), .0050, (.03, -.14), aspero=.55); FO = madeira("forro", (.46, .270, .130), (.32, .170, .075), .0050, (.03, -.14), aspero=.5); PI = madeira("piso", (.50, .37, .245), (.38, .265, .160), .0050, (.03, -.12), aspero=.38)
    IN = INOX(); LA = escovado("latao", (.70, .47, .22), .30); PR = liso("preto", (.018, .018, .019), .42, .3, .3); LED = luz_led("led", (1, .70, .42), 0); GL = luz_led("globo", (1, .72, .44), 0); luzes = [(LED, 7.), (GL, 7.)]
    X0, X1, FU, H, ex = -2.30, 2.30, 2.90, 2.55, -.16
    # terreno, passeio de placas, gramado
    bl(-3.42, 2.95, -1.75, FU + .16, -.42, ex - .045, liso("base", (.085, .080, .075), .8, 0., .5), .008); grama(-3.40, 2.93, -1.73, -.62, ex - .04, 34000); grama(X1 + .12, 2.93, -.62, FU + .14, ex - .04, 9000)
    for i in range(4): bl(-.62 + .0, .62, -1.68 + i*.27 - .0, -1.68 + i*.27 + .225, ex - .05, ex + .010, CI, .006)
    # soleira de deck na frente e contrapiso
    bl(-3.38, X1 + .10, -.62, FU + .14, ex - .045, -.055, CI, .006)
    for i in range(4): pn(-3.38, X1 + .10, -.62 + i*.150, -.62 + i*.150 + .143, -.055, -.024, CU, "x", .004)
    taco(X0, X1, .07, FU, 0, .18, 1.45, PI); bl(X0 - .02, X1 + .07, -.03, .07, -.055, .004, AL, .002)
    # paredes: fundo, esquerda e o trecho cego da frente, ripado
    bl(-3.38, X1 + .07, FU, FU + .14, -.05, H, PAR, .004); bl(X0 - .14, X0, .10, FU, -.05, H, PAR, .003); bl(-3.38, X0 - .001, -.02, .10, -.05, H, liso("fundo", (.03, .028, .026), .8), .002); bl(-3.38, -3.24, .10, FU, -.05, H, LAJE, .003)
    x = -3.375
    while x < X0 - .045: pn(x, x + .040, -.062, -.020, -.045, H - .002, CU, "z", .003); x += .0535
    # laje com beiral, forro de madeira e platibanda
    zt = H + .035; bl(-3.54, X1 + .41, -.84, FU + .155, zt, zt + .20, LAJE, .008); bl(-3.55, X1 + .42, -.85, -.80, zt - .035, zt + .235, LAJE, .006); bl(X1 + .37, X1 + .42, -.80, FU + .16, zt - .035, zt + .235, LAJE, .006); bl(-3.55, -3.50, -.80, FU + .16, zt - .035, zt + .235, LAJE, .006); bl(-3.50, X1 + .37, FU + .11, FU + .16, zt + .19, zt + .235, LAJE, .004)
    for i in range(29): y = -.80 + i*.128; pn(-3.50, X1 + .37, y, y + .124, H, zt, FO, "x", .003)
    # esquadria
    def folha(x0, x1, y, puxador=0, eixo_="x", yy=None):
        """Folha de vidro com perfil fino. No eixo y, x0 e x1 viram começo e fim em y."""
        g_ = .034; q = (lambda a, b, z0, z1, m, e=.036, c=.0025: bl(a, b, y - e/2, y + e/2, z0, z1, m, c)) if eixo_ == "x" else (lambda a, b, z0, z1, m, e=.036, c=.0025: bl(y - e/2, y + e/2, a, b, z0, z1, m, c))
        z0, z1 = .012, H - .042; q(x0, x0 + g_, z0, z1, AL); q(x1 - g_, x1, z0, z1, AL); q(x0 + g_, x1 - g_, z0, z0 + .055, AL); q(x0 + g_, x1 - g_, z1 - g_, z1, AL)
        v = q(x0 + g_ - .004, x1 - g_ + .004, z0 + .05, z1 - g_ + .004, VD, .001, 0)
        if puxador:
            xp = x1 - .017 if puxador > 0 else x0 + .017
            cil((xp, y - .052, 1.05), .0095, .62, IN, (0, 0, 1), 48, .001); [cil((xp, y - .034, 1.05 + s*.24), .006, .034, IN, (0, 1, 0), 32, .0005) for s in (-1, 1)]
    lf = (X1 - X0)/4; bl(X0, X1 + .05, -.03, .09, H - .040, H, AL, .002); bl(X0, X0 + .03, -.03, .09, .004, H - .04, AL, .002)
    for y in (0, .048): bl(X0, X1, y - .005, y + .005, .003, .013, IN, .001)  # os dois trilhos onde as folhas correm
    folha(X0 + .03, X0 + lf + .02, 0); folha(X1 - lf - .02, X1, 0)
    fe, fd = grupo(lambda: folha(X0 + lf - .02, -.002, .048, 1)), grupo(lambda: folha(.002, X1 - lf + .02, .048, -1))
    bl(X1, X1 + .05, -.03, .02, .004, H, AL, .003); bl(X1 - .01, X1 + .055, .02, FU, H - .040, H, AL, .002); bl(X1 - .01, X1 + .055, .02, FU, -.05, .010, AL, .002)
    for i in range(3): folha(.02 + i*(FU - .02)/3, .02 + (i + 1)*(FU - .02)/3, X1 + .025, eixo_="y")
    # cortina leve recolhida nos cantos
    CT = bpy.data.materials.new("voal"); CT.use_nodes = True; b = CT.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value, b.inputs["Alpha"].default_value = (.80, .77, .70, 1), .9, .82
    cortina(X0 + .05, X0 + .55, .22, .015, H - .015, CT, 7); cortina(X1 - .50, X1 - .06, .22, .015, H - .015, CT, 6); cil(((X0 + X1)/2, .22, H - .012), .010, X1 - X0 - .1, AL, (1, 0, 0), 32, 0)
    # sala
    SO, AM_, AZ, TP = tecido("sofa", (.50, .455, .385)), tecido("mostarda", (.50, .255, .055)), tecido("verde", (.060, .135, .110)), tecido("tapete", (.52, .475, .40), 160); y = 2.38
    bl(-1.75, 1.35, .72, 2.35, 0, .014, TP, .006)
    for sx in (-1.42, .92):
        for sy in (y - .36, y + .36): cil((sx, sy, .055), .016, .11, PR)
    fofo((-.25, y, .21), (2.42, .92, .22), SO, .16); fofo((-.25, y + .37, .52), (2.42, .20, .64), SO, .2)
    for s in (-1, 1): fofo((-.25 + s*1.13, y - .01, .36), (.20, .92, .50), SO, .2); fofo((-.25 + s*.515, y - .07, .385), (1.02, .78, .17), SO, .22); fofo((-.25 + s*.515, y + .23, .61), (1.00, .20, .44), SO, .3, (-.16, 0, 0))
    fofo((-1.02, y + .06, .62), (.46, .15, .44), AZ, .38, (-.30, .06, .12)); fofo((-.66, y + .02, .59), (.42, .14, .40), AM_, .38, (-.36, -.05, -.10)); fofo((.52, y + .06, .60), (.46, .15, .44), AM_, .38, (-.30, .10, -.16))
    # manta jogada no braço
    MA = tecido("manta", (.40, .110, .060), 300); vs, fs = [], []
    for k in range(37):
        q = k/36; a = (q - .5)*2; xx = -.25 + 1.13 + (.112*max(-1, min(1, a*3.2))); zz = .622 - max(0, abs(a) - .31)*.52
        for i in range(25): u = i/24; vs.append((xx + .006*math.sin(u*14 + k*.3)*(1 if a > 0 else -1)*(abs(a) > .3), y - .34 + .44*u + .012*math.sin(k*.35), zz + .003*math.sin(u*19)))
        if k: j = k*25; fs += [(j - 25 + i, j - 24 + i, j + 1 + i, j + i) for i in range(24)]
    o = malha("manta", vs, fs, MA); o.modifiers.new("s", "SOLIDIFY").thickness = .009; u = o.modifiers.new("u", "SUBSURF"); u.levels = u.render_levels = 1
    # mesa de centro, livros, vaso, bandeja
    cil((-.30, 1.42, .345), .42, .032, FO, ch=.006, lados=128); [cil((-.30 + .27*math.cos(a), 1.42 + .27*math.sin(a), .165), .020, .33, PR, (math.cos(a)*.18, math.sin(a)*.18, -1), 32) for a in (.5, 2.6, 4.7)]
    LV = [liso(f"livro{i}", c, .55, 0., .3) for i, c in enumerate(((.30, .060, .040), (.62, .57, .47), (.045, .10, .12)))]; [tabua((-.44, 1.38, .372 + i*.026), (1, .12*i - .1, 0), (-.12*i + .1, 1, 0), (.27 - i*.02, .20 - i*.015, .025), LV[i], .003) for i in range(3)]
    BR = liso("louca", (.72, .69, .63), .32, 0., .15); TE = liso("barro", (.40, .165, .085), .62, 0., .6); vaso((-.12, 1.48, .361), .060, .12, BR, .26, 20, 6)
    # estante embutida com luz, quadro e luminária de pé
    for z in (1.35, 1.75, 2.12): pn(1.30, 2.18, FU - .24, FU, z, z + .030, CU, "x"); bl(1.33, 2.15, FU - .030, FU - .018, z - .006, z, LED, 0); luzes.append((area((1.74, FU - .04, z - .012), (1.74, FU - .12, 0), .8, .02, 3.5), 3.5))
    xx = 1.36
    for i in range(12): e, a = random.uniform(.020, .038), random.uniform(.19, .27); bl(xx, xx + e, FU - .20 + random.uniform(0, .015), FU - .04, 1.380, 1.380 + a, LV[(i*2 + i//3) % 3], .002); xx += e + .001
    torno([(0, 0), (.050, 0), (.085, .06), (.070, .13), (.030, .17), (.034, .19), (.028, .19), (0, .16)], TE, (2.02, FU - .12, 1.380)); vaso((1.50, FU - .12, 1.780), .065, .09, TE, .22, 22, 4); torno([(0, 0), (.055, 0), (.075, .05), (.060, .13), (.045, .15), (.040, .15), (0, .13)], BR, (1.80, FU - .12, 1.780)); bl(1.94, 2.13, FU - .19, FU - .06, 1.780, 1.86, LV[2], .003)
    pn(1.32, 2.16, FU - .42, FU, .20, .62, CU, "x", .004); [bl(1.33 + i*.415, 1.735 + i*.41, FU - .436, FU - .418, .215, .605, liso("laca", (.62, .575, .50), .42), .002) for i in range(2)]; vaso((1.52, FU - .22, .62), .085, .13, BR, .42, 26, 9); [torno([(0, 0), (.03, 0), (.036, .01), (.036, h), (.032, h), (0, h - .01)], m, (1.86 + i*.10, FU - .20, .62)) for i, (h, m) in enumerate(((.16, LA), (.10, TE)))]
    # quadro abstrato
    q = No("tela"); r_ = q.ruido(2.4, 3, .5, 1.2); TL = q.liga(cor=q.rampa(r_, (.36, (.62, .56, .45)), (.44, (.55, .22, .08)), (.52, (.66, .60, .50)), (.60, (.05, .13, .12))), aspero=.8, metal=0.); bl(-1.02, .42, FU - .035, FU - .002, 1.18, 2.08, FO, .002); bl(-1.00, .40, FU - .038, FU - .033, 1.20, 2.06, TL, .001)
    lx, ly = -1.88, 2.40; cil((lx, ly, .012), .14, .024, PR, ch=.004); cil((lx, ly, .78), .009, 1.54, PR); bpy.ops.mesh.primitive_uv_sphere_add(radius=.13, segments=64, ring_count=32, location=(lx, ly, 1.62)); fim(bpy.context.object, GL)
    p_ = area((lx, ly, 1.62), (lx, ly - 1, 1.3), .2, .2, 7); luzes.append((p_, 7))
    # pendente sobre a mesa
    cil((-.30, 1.42, 2.30), .0025, .50, PR); torno([(.02, .16), (.05, .15), (.17, .03), (.20, 0), (.196, 0), (.165, .032), (.045, .145), (.02, .15)], LA, (-.30, 1.42, 1.90)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.045, segments=32, ring_count=16, location=(-.30, 1.42, 1.955)); fim(bpy.context.object, GL); luzes.append((area((-.30, 1.42, 1.90), (-.30, 1.42, 0), .2, .2, 11), 11))
    for x in (-1.6, .0, 1.6): spot(x, 2.15, H, 13, luzes, (x, 2.75, .8), AL); spot(x, .75, H, 9, luzes, None, AL)
    for x in (-2.85, -1.15, 1.15): spot(x, -.42, H, 8, luzes, (x, -.38, 0), AL)
    # jardim: moitas, vaso grande na porta, pedras
    arbusto((-2.95, -1.05, ex + .08), .30, .34, 2600, sem=3); arbusto((-2.35, -1.22, ex + .04), .22, .24, 1700, (.085, .145, .040), 8, .045); arbusto((2.62, -.95, ex + .06), .24, .30, 1900, sem=12); arbusto((2.64, 1.9, ex + .08), .22, .36, 1900, (.060, .125, .040), 21); arbusto((2.66, 2.50, ex + .06), .19, .30, 1500, sem=17)
    torno([(0, 0), (.13, 0), (.15, .01), (.20, .40), (.185, .40), (.165, .34), (0, .34)], CI, (-2.05, -.34, -.024)); folhagem((-2.05, -.34, .30), .72, 30, 11)
    for i, (x, y, r) in enumerate(((-2.02, -1.35, .10), (-1.86, -1.27, .06), (2.36, -1.28, .09), (2.22, -1.36, .055))): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=r, location=(x, y, ex)); o = bpy.context.object; [setattr(v, "co", v.co*(1 + .25*noise.noise(v.co*9 + Vector((i, 0, 0))))) for v in o.data.vertices]; o.scale.z = .62; fim(o, liso("pedra", (.30, .28, .25), .85, 0., 1.))
    for x, y in ((1.60, -1.10), (-1.55, -1.10)): cil((x, y, ex + .16), .030, .42, AL, ch=.003); cil((x, y, ex + .345), .031, .035, LED, ch=.001); luzes.append((area((x, y, ex + .33), (x, y, -9), .16, .16, 5), 5))
    # arandela no ripado
    for z in (1.62,): bl(-2.87, -2.79, -.115, -.060, z, z + .24, PR, .004); luzes += [(area((-2.83, -.092, z - .004), (-2.83, -.085, 0), .05, .03, 5), 5), (area((-2.83, -.092, z + .244), (-2.83, -.085, 9), .05, .03, 5), 5)]
    ambiente("courtyard.exr", .8, 2.4, .55); bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), 0, math.radians(38))); sol = bpy.context.object; sol.data.angle = .03
    def anima(t):
        k = fase(t, .30, .86); fe.location.x, fd.location.x = -(lf - .06)*k, (lf - .06)*k; dia_e_noite(sol, luzes, t)
    return anima, dict(giro=-50, arco=-32, largura=8.7, alvo=(-.25, .55, .93), altura=14, dist=15, desvio=(.045, .0)), .2

def dia_e_noite(sol, luzes, t, claro=3.4, ceu0=.80, ceu1=.30):
    """O sol baixa e esquenta, o céu escurece e as luzes entram."""
    q = fase(t, .06, .60); sol.data.energy = claro*(1 - q)**1.5 + .02; sol.data.color = (1, .95 - .30*q, .88 - .50*q); ceu(ceu0 + (ceu1 - ceu0)*q); acende(luzes, fase(t, .28, .62))
def poe_sol(alto, lado):
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(alto), 0, math.radians(lado))); o = bpy.context.object; o.data.angle = .03; return o
def tijolinho(x0, x1, y0, y1, z1):
    """Pilar de tijolo à vista, tijolo por tijolo, com junta recuada."""
    s = No("tijolo"); ob = s.n.new("ShaderNodeObjectInfo"); m = s.ruido(40, 8, .7); cor = s.mix(s.rampa(m, (.45, 0.), (.75, .55)), s.rampa(ob.outputs["Random"], (0., (.30, .105, .055)), (.5, (.40, .155, .080)), (1., (.47, .215, .120))), (.20, .085, .050)); s.relevo(m, .7, .003); T = s.liga(cor=cor, aspero=.88, metal=0.)
    bl(x0 + .008, x1 - .008, y0 + .008, y1 - .008, 0, z1, parede("junta", (.46, .43, .38), .6), 0); L, A, e = .20, .055, .010; mod = bl(-L/2, L/2, -.05, .05, -A/2, A/2, T, .004); mod.location.z = -50
    def poe(x, y, z, comp, giro): o = mod.copy(); C.collection.objects.link(o); o.scale = (comp/L, 1, 1); o.location = (x, y, z); o.rotation_euler = (random.uniform(-.008, .008), random.uniform(-.008, .008), giro + random.uniform(-.008, .008))
    for k in range(int(z1/(A + e))):
        z = (k + .5)*(A + e) + .004
        for (a, b, fixo, giro) in ((x0, x1, y0 + .05, 0), (x0, x1, y1 - .05, 0), (y0, y1, x0 + .05, math.pi/2), (y0, y1, x1 - .05, math.pi/2)):
            c = a - (L + e)/2*(k % 2) + (0 if giro == 0 else (L + e)/2)
            while c < b - .02:
                p_, q_ = max(c, a), min(c + L, b); q_ = b if b - q_ < .045 else q_
                if q_ - p_ > .03: poe(*(((p_ + q_)/2, fixo) if not giro else (fixo, (p_ + q_)/2)), z, q_ - p_, giro)
                c += L + e
def copa(c, r, h, tronco, sem=4):
    MAD = parede("casca", (.16, .115, .080), 1.); tubo([(c[0], c[1], -.1), (c[0] + .03, c[1], tronco*.5), (c[0] - .03, c[1] + .03, tronco)], .045, MAD, lados=20)
    for i, (dx, dy, dz) in enumerate(((.38, .05, .30), (-.35, .15, .35), (.02, -.35, .38), (.05, .25, .55))): tubo([(c[0] - .03, c[1] + .03, tronco - .05), (c[0] + dx*.5*r, c[1] + dy*.5*r, tronco + dz*.6*r), (c[0] + dx*1.3*r, c[1] + dy*1.3*r, tronco + dz*1.5*r)], .020, MAD, lados=12)
    for i, (dx, dy, dz, q) in enumerate(((-.05, 0, .50, .60), (.62, .1, .22, .50), (-.62, .15, .38, .52), (.10, -.48, .12, .42), (.22, .35, .80, .46), (-.28, -.20, .86, .36))): arbusto((c[0] + dx*r, c[1] + dy*r, tronco + dz*h), r*q, h*q, 2300, ((.050, .120, .030), (.075, .150, .040))[i % 2], sem + i, .075)
def bicicleta(c, giro, cor):
    def m():
        PN, AR, Q, SE = liso("pneu", (.020, .020, .020), .8), escovado("aro", (.60, .61, .62)), liso("quadro", cor, .28), liso("selim", (.13, .060, .028), .5); R_ = .335; a, b = Vector((-.51, 0, R_)), Vector((.53, 0, R_)); mc, se, gu, gb = Vector((-.08, 0, .29)), Vector((-.21, 0, .80)), Vector((.36, 0, .84)), Vector((.385, 0, .74))
        roda = lambda c_, r, e, mt: tubo([(c_.x + r*math.cos(i/24*6.283), 0, c_.z + r*math.sin(i/24*6.283)) for i in range(24)], e, mt, True, 24)
        for c_ in (a, b):
            roda(c_, R_ - .016, .017, PN); roda(c_, R_ - .040, .009, AR); cil(c_, .022, .07, AR, (0, 1, 0), 32)
            for i in range(28): g = i/28*6.283; p1 = c_ + Vector((math.cos(g + .35*(i % 2*2 - 1))*.02, (.02 if i % 4 < 2 else -.02), math.sin(g + .35*(i % 2*2 - 1))*.02)); p2 = c_ + Vector((math.cos(g)*(R_ - .04), 0, math.sin(g)*(R_ - .04))); cil((p1 + p2)/2, .0009, (p2 - p1).length, AR, p2 - p1, 6, 0)
        def t_(p, q, r, mt=Q): cil((p + q)/2, r, (q - p).length, mt, q - p, 32, 0)
        t_(mc, se, .015); t_(se - Vector((0, 0, .06)), gu, .014); t_(mc, gb, .018); t_(gu + Vector((0, 0, .02)), gb, .019); [t_(a + Vector((0, s*.05, 0)), p + Vector((0, s*.012, 0)), .008) for s in (-1, 1) for p in (mc, se - Vector((0, 0, .06)))]; [t_(gb + Vector((0, s*.03, 0)), b + Vector((0, s*.045, 0)), .010) for s in (-1, 1)]
        t_(se, se + Vector((-.02, 0, .10)), .012, AR); fofo(se + Vector((-.02, 0, .13)), (.27, .13, .06), SE, .7); t_(gu, gu + Vector((-.02, 0, .10)), .012, AR); tubo([(.20, -.29, .955), (.30, -.27, .95), (.36, -.10, .945), (.36, .10, .945), (.30, .27, .95), (.20, .29, .955)], .011, AR); [cil((.23, s*.283, .953), .016, .11, SE, (1, -s*.2, 0), 32) for s in (-1, 1)]
        torno([(.075, -.003), (.098, -.003), (.100, 0), (.098, .003), (.075, .003), (.075, -.003)], AR, mc + Vector((0, -.045, 0)), (0, 1, 0), 96); [bl(mc.x - .012, mc.x + .012, -.065 if s < 0 else .055, -.055 if s < 0 else .065, min(mc.z, mc.z + s*.17), max(mc.z, mc.z + s*.17), AR, .003) for s in (-1, 1)]; [bl(mc.x - .045, mc.x + .045, s*.11 - .045, s*.11 + .045, mc.z + s*.17 - .01, mc.z + s*.17 + .01, PN, .004) for s in (-1, 1)]
        for s in (-1, 1): t_(mc + Vector((0, -.045, s*.095)), a + Vector((0, -.045, s*.030)), .003, PN)
        for c_ in (a, b): malha("para", [(c_.x + (R_ + .022)*math.cos(g), y, c_.z + (R_ + .022)*math.sin(g)) for g in [(.15 if c_ is b else .55) + i/20*(1.9) for i in range(21)] for y in (-.026, .026)], [(2*i, 2*i + 1, 2*i + 3, 2*i + 2) for i in range(20)], Q).modifiers.new("s", "SOLIDIFY").thickness = .003
    e = grupo(m); e.location, e.rotation_euler = c, giro; return e

def entrada():
    """Entrada de casa: muro, pilares de tijolo, portão de correr com motor e cremalheira, e a casa atrás."""
    PT = liso("pintura", (.020, .022, .024), .42, .2, .5); MU = parede("muro", (.69, .645, .56), .7); CI = parede("cimento", (.40, .385, .36), .55); CA_ = parede("calcada", (.47, .455, .43), .7); AS = parede("asfalto", (.065, .065, .068), 1.6); PAR = parede("casa", (.60, .53, .43), .5); IN = INOX(); LA = escovado("latao", (.70, .47, .22), .30); ZI = liso("galvanizado", (.50, .51, .52), .42, .9, .3)
    CU = madeira("cumaru", (.36, .160, .064), (.215, .084, .031), .0050, (.03, -.14), aspero=.52); PO = madeira("porta", (.30, .130, .055), (.170, .066, .026), .0055, (.10, -.30), aspero=.42); BRA = liso("motor", (.60, .60, .58), .45, 0., .4); PR = liso("preto", (.018, .018, .019), .4, .2, .3)
    LED = luz_led("led", (1, .70, .42), 0); BOT = luz_led("botao", (.55, .80, 1), 0); SIN = luz_led("sinal", (1, .32, .02), 0); JAN = luz_led("janela", (1, .66, .34), 0); luzes = [(LED, 8.), (BOT, 5.), (JAN, 1.3)]
    XE, XD, F2, H = -3.50, 3.36, 3.35, 2.32
    # rua, sarjeta, calçada, chão de dentro
    bl(XE - .05, XD + .05, -2.15, F2 + .20, -.42, -.13, liso("base", (.085, .080, .075), .8, 0., .5), .008); bl(XE - .04, XD + .04, -2.14, -1.55, -.14, -.125, AS, .002); bl(XE - .04, XD + .04, -1.62, -1.50, -.14, -.108, CI, .006)
    for i in range(7): a = XE - .04 + i*.992; bl(a + .003, a + .989, -1.50, -1.36, -.14, -.02 if a < -.2 or a > 2.6 else -.085, CI, .012)
    for i in range(9):
        for j in range(3): a, b = XE - .04 + i*.771, -1.355 + j*.452; bl(a + .004, a + .767, b, b + .446, -.12, -.012 + random.uniform(-.002, .002), CA_, .005)
    bl(XE, XD, .0, F2, -.14, -.02, CI, .003)
    for j in range(8):
        for a, b in ((.18, 1.24), (1.60, 2.66)): bl(a, b, .42 + j*.355, .42 + j*.355 + .335, -.05, .006, CA_, .008)
    grama(1.26, 1.58, .42, 3.20, -.012, 7000, .045); grama(2.68, XD - .02, .42, 3.20, -.012, 9000, .045); grama(-.9, .16, .95, 3.20, -.012, 11000, .045); grama(XE + .02, -.9, .5, 3.2, -.012, 9000, .05)
    # muro com pingadeira, base escura e os pilares
    bl(XE, -.46, .02, .18, -.1, H, MU, .004); bl(XE, -.46, .006, .020, -.1, .16, CI, .003); bl(XE - .03, -.44, -.03, .23, H, H + .05, CI, .006)
    tijolinho(-.46, .0, -.06, .22, H + .10); tijolinho(3.02, 3.36, -.06, .38, H + .10)
    for a, b, c, d in ((-.50, .04, -.10, .26), (2.98, 3.40, -.10, .42)): bl(a, b, c, d, H + .10, H + .16, CI, .007)
    # portão: quadro de tubo, ripas de madeira, roldanas, cremalheira
    GX0, GX1, GY = -.06, 3.06, .29
    def folha():
        for a, b, c, d in ((GX0, GX1, .07, .15), (GX0, GX1, 2.17, 2.23), (GX0, GX0 + .06, .15, 2.17), (GX1 - .06, GX1, .15, 2.17)): bl(a, b, GY - .025, GY + .025, c, d, PT, .004)
        for x in (.96, 1.98): bl(x, x + .05, GY - .005, GY + .025, .15, 2.17, PT, .003)
        nr = 19; ps = 2.02/nr
        for i in range(nr):
            z = .15 + i*ps; pn(GX0 + .06, GX1 - .06, GY - .030, GY - .008, z + .007, z + ps - .007, CU, "x", .0035)
            for x in (GX0 + .09, .985, 2.005, GX1 - .09): cil((x, GY - .031, z + ps/2), .0055, .003, IN, (0, -1, 0), 24, .0005)
        for x in (.35, 2.65): bl(x - .09, x + .09, GY - .012, GY + .012, .018, .075, ZI, .003); cil((x, GY, .036), .034, .018, ZI, (0, 1, 0), 64, .002)
        bl(GX0 + .02, GX1 - .02, GY + .027, GY + .040, .098, .124, ZI, .001); n_ = 236  # cremalheira com dentes
        for i in range(n_): x = GX0 + .025 + i*(GX1 - GX0 - .05)/n_; bl(x, x + .0066, GY + .027, GY + .040, .088, .099, ZI, 0)
        cil((GX1 - .11, GY - .052, 1.08), .0105, .42, IN, (0, 0, 1), 48, .001); [cil((GX1 - .11, GY - .035, 1.08 + s_*.16), .007, .034, IN, (0, 1, 0), 32, .0005) for s_ in (-1, 1)]
    g = grupo(folha); bl(-3.2, 3.02, GY - .022, GY + .022, -.022, -.010, ZI, .001); cil((-.09, GY, -.006), .006, 6.2, ZI, (1, 0, 0), 24, 0)
    for y in (GY - .040, GY + .040): cil((.05, y, 2.29), .016, .07, PR, (0, 0, 1), 48, .002)
    bl(-.02, .12, GY - .07, GY + .07, 2.325, 2.337, ZI, .001)
    # motor com carenagem, base de concreto e engrenagem
    mx, my = .045, .475; bl(mx - .17, mx + .17, my - .10, my + .13, -.05, .030, CI, .006); bl(mx - .135, mx + .135, my - .085, my + .105, .030, .052, PR, .003); bl(mx - .125, mx + .125, my - .075, my + .095, .052, .270, BRA, .022); bl(mx - .125, mx + .125, my - .078, my + .098, .108, .114, PR, .001); bl(mx - .07, mx + .07, my - .080, my - .0745, .175, .225, PT, .002); bl(mx - .055, mx - .045, my - .0815, my - .0795, .196, .204, BOT, 0)
    cil((mx, GY + .058, .062), .026, .030, ZI, (0, 1, 0), 24, .002); cil((mx + .085, my - .075, .150), .010, .008, IN, (0, 1, 0), 48, .001)
    # interfone, câmera, número, caixa de correio, sinaleira
    ix = -.23; bl(ix - .058, ix + .058, -.083, -.060, 1.28, 1.50, IN, .004); bl(ix - .046, ix + .046, -.0855, -.082, 1.30, 1.485, PR, .002); cil((ix, -.088, 1.448), .015, .008, liso("lente", (.01, .01, .012), .05), (0, 1, 0), 64, .001); torno([(.0155, 0), (.0185, 0), (.0185, .002), (.0155, .002), (.0155, 0)], IN, (ix, -.0855, 1.448), (0, -1, 0), 64)
    for i in range(5): bl(ix - .022, ix + .022, -.0862, -.0850, 1.392 + i*.007, 1.395 + i*.007, IN, 0)
    torno([(.0135, 0), (.0175, 0), (.0175, .002), (.0135, .002), (.0135, 0)], BOT, (ix, -.0855, 1.338), (0, -1, 0), 64); cil((ix, -.0865, 1.338), .0125, .004, IN, (0, 1, 0), 64, .001); bl(ix - .075, ix + .075, -.125, -.060, 1.505, 1.513, PT, .001)
    cu = bpy.data.curves.new("n", "FONT"); cu.body, cu.size, cu.extrude, cu.align_x = "128", .30, .008, "CENTER"; o = bpy.data.objects.new("n", cu); C.collection.objects.link(o); o.location, o.rotation_euler = (-1.02, .006, 1.52), (math.pi/2, 0, 0); cu.materials.append(PT)
    bl(-1.22, -.82, .012, .022, 1.10, 1.24, IN, .002); bl(-1.18, -.86, .008, .013, 1.175, 1.20, PR, .001)
    cil((3.19, .0, H + .20), .035, .08, PR, ch=.004); cil((3.19, .0, H + .275), .038, .075, SIN, ch=.012)
    # floreira ao pé do muro
    bl(XE + .10, -.62, -.40, -.375, -.02, .30, CI, .004); bl(XE + .10, XE + .125, -.375, .004, -.02, .30, CI, .004); bl(-.645, -.62, -.375, .004, -.02, .30, CI, .004); bl(XE + .12, -.64, -.378, .0, -.02, .25, liso("terra", (.060, .042, .028), .95, 0., 1.), 0)
    for i, x in enumerate((-3.12, -2.52, -1.92, -1.32, -.88)):
        if i % 2 == 0: arbusto((x, -.19, .36), .20, .22, 1500, ((.045, .115, .035), (.080, .140, .045))[i//2 % 2], 30 + i, .045)
        else: folhagem((x, -.19, .24), .52, 26, 13 + i)
    # casa: parede, laje, porta, janela, tapete, vasos e bicicleta
    ZC = 2.86; bl(XE, XD, F2, F2 + .16, -.12, ZC, PAR, .004); bl(XE - .05, XD + .05, F2 - .85, F2 + .20, ZC, ZC + .16, MU, .008); bl(XE - .05, XD + .05, F2 - .85, F2 - .80, ZC - .06, ZC + .20, MU, .006)
    dx0, dx1 = .42, 1.42; bl(dx0 - .07, dx1 + .07, F2 - .035, F2 + .01, .0, 2.32, PT, .003); nr = 9
    for i in range(nr): a = dx0 + (dx1 - dx0)*i/nr; pn(a + .002, a + (dx1 - dx0)/nr - .002, F2 - .062, F2 - .030, .03, 2.25, PO, "z", .004)
    cil((dx1 - .12, F2 - .105, 1.10), .013, 1.20, LA, (0, 0, 1), 48, .001); [cil((dx1 - .12, F2 - .082, 1.10 + s_*.5), .008, .05, LA, (0, 1, 0), 32, .0005) for s_ in (-1, 1)]
    bl(.30, 1.54, F2 - .75, F2 - .03, -.03, .055, CI, .010); bl(.52, 1.32, F2 - .60, F2 - .16, .055, .070, tecido("capacho", (.26, .19, .12), 260), .004)
    wx0, wx1, wz0, wz1 = 1.95, 3.05, 1.02, 2.10; bl(wx0 - .05, wx1 + .05, F2 - .030, F2 - .001, wz0 - .05, wz1 + .05, PT, .003); bl(wx0, wx1, F2 - .034, F2 - .028, wz0, wz1, liso("dentro", (.30, .23, .16), .9), 0); bl(wx0, wx1, F2 - .036, F2 - .034, wz0, wz1, JAN, 0)
    VOAL = tecido("voal", (.70, .62, .50), 300); cortina(wx0 + .01, wx0 + .36, F2 - .058, wz0, wz1, VOAL, 5); cortina(wx1 - .36, wx1 - .01, F2 - .058, wz0, wz1, VOAL, 5); [setattr(o, "scale", (1, .35, 1)) or setattr(o, "location", (0, (F2 - .058)*.65, 0)) for o in list(C.collection.objects)[-2:]]
    bl(wx0, wx1, F2 - .092, F2 - .088, wz0, wz1, vidraca("vid", forca=.8), 0); bl((wx0 + wx1)/2 - .015, (wx0 + wx1)/2 + .015, F2 - .100, F2 - .080, wz0, wz1, PT, .002); [bl(a, b, F2 - .100, F2 - .030, c, d, PT, .002) for a, b, c, d in ((wx0 - .03, wx1 + .03, wz0 - .03, wz0), (wx0 - .03, wx1 + .03, wz1, wz1 + .03), (wx0 - .03, wx0, wz0, wz1), (wx1, wx1 + .03, wz0, wz1))]
    bicicleta((2.48, F2 - .27, .0), (math.radians(-8), 0, math.radians(3)), (.085, .16, .075))
    TE = liso("barro", (.40, .165, .085), .7, 0., .8); torno([(0, 0), (.14, 0), (.155, .01), (.20, .38), (.215, .38), (.215, .42), (.185, .42), (.17, .36), (0, .36)], TE, (.08, F2 - .42, -.02)); folhagem((.08, F2 - .42, .33), .78, 34, 15); torno([(0, 0), (.09, 0), (.13, .24), (.14, .24), (.14, .27), (.115, .27), (0, .23)], CI, (-.30, F2 - .30, -.02)); arbusto((-.30, F2 - .30, .36), .17, .18, 1200, sem=44, folha=.04)
    copa((-2.05, 1.75, 0), .95, .95, 2.35); arbusto((-1.0, 2.7, .30), .34, .38, 2600, sem=51); arbusto((3.10, 2.2, .20), .20, .30, 1500, sem=52)
    # luzes: arandelas nos pilares e na porta, balizadores no caminho, fita na pingadeira
    for x, y, z in ((-.23, -.06, 1.86), (3.19, -.06, 1.86), (.16, F2, 1.85), (1.68, F2, 1.85)):
        bl(x - .04, x + .04, y - .075, y - .015, z, z + .20, PT, .003); bl(x - .02, x + .02, y - .016, y + .002, z + .06, z + .14, PT, .002); bl(x - .03, x + .03, y - .065, y - .025, z - .001, z + .001, LED, 0)
        luzes += [(area((x, y - .050, z - .005), (x, y - .030, 0), .05, .04, 9), 9), (area((x, y - .050, z + .205), (x, y - .030, 9), .05, .04, 6), 6)]
    luzes.append((area(((XE - .46)/2, -.022, H - .004), ((XE - .46)/2, .035, 0), 2.9, .012, 12), 12)); bl(XE + .02, -.48, -.026, -.018, H - .003, H, LED, 0)
    for y in (1.25, 2.25): bl(-.02, .06, y - .04, y + .04, -.02, .40, PT, .004); bl(-.012, .052, y - .042, y + .042, .33, .37, LED, .001); luzes.append((area((.10, y, .34), (.9, y, -.1), .05, .05, 3), 3))
    luzes.append((area(((wx0 + wx1)/2, F2 - .15, 1.6), ((wx0 + wx1)/2, 0, .3), .9, .9, 6), 6)); luzes.append((area((.92, F2 - .45, ZC - .01), (.92, F2 - .40, 0), .1, .1, 14), 14))
    ambiente("courtyard.exr", .8, 2.4, .5); sol = poe_sol(48, 36)
    def anima(t):
        k = fase(t, .28, .92); g.location.x = -2.93*k; dia_e_noite(sol, luzes, t); SIN.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 9.*fase(t, .24, .30)*(1 - fase(t, .93, .98)); SIN.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.60, .20, .02, 1)
    return anima, dict(giro=-54, arco=-30, largura=9.7, alvo=(0, .7, 1.02), altura=14, dist=16, desvio=(.068, .0)), .2

def varanda():
    """Varanda de madeira: deck, três degraus, pergolado de ripas que giram, porta camarão e mesa posta."""
    CU = madeira("cumaru", (.36, .165, .068), (.225, .092, .035), .0050, (.03, -.14), aspero=.55); IT = madeira("itauba", (.42, .235, .110), (.290, .145, .062), .0060, (.06, -.16), aspero=.55); PO = madeira("porta", (.32, .145, .062), (.190, .076, .030), .0050, (.03, -.14), aspero=.46); PI = madeira("piso", (.50, .37, .245), (.38, .265, .160), .0050, (.03, -.12), aspero=.4)
    PAR = parede("casa", (.70, .66, .59), .5); DEN = parede("dentro", (.62, .54, .43), .3); CI = parede("cimento", (.42, .41, .39), .5); FE = liso("ferro", (.020, .020, .021), .42, .6, .4); LA = escovado("latao", (.70, .47, .22), .30); IN = INOX(); BR = liso("louca", (.72, .69, .63), .32, 0., .15); TE = liso("barro", (.40, .165, .085), .65, 0., .7); VI = vidraca("vidro")
    LED = luz_led("led", (1, .68, .38), 0); GL = luz_led("globo", (1, .70, .40), 0); luzes = [(LED, 8.), (GL, 6.)]; Z, X, Y0, Y1 = .51, 2.35, -1.95, 1.25
    bl(-3.05, 3.05, -3.18, Y1 + .30, -.30, -.045, liso("base", (.085, .080, .075), .8, 0., .5), .008)
    for a, b, c, d, k in ((-3.03, -1.62, -3.16, Y0 + .02, 17000), (.46, 3.03, -3.16, Y0 + .02, 30000), (-3.03, -X - .02, Y0, Y1, 21000), (X + .02, 3.03, Y0, Y1, 21000)): grama(a, b, c, d, -.04, k)
    bl(-1.62, .46, -3.16, Y0, -.10, -.030, CI, .004)
    for i in range(1): bl(-1.42, .26, -3.14, -2.93, -.05, -.005, CI, .008)
    # deck: réguas com fresta, saia de madeira e parafusos
    nr = 23; w_ = (Y1 - Y0)/nr
    for i in range(nr):
        y = Y0 + i*w_; j = -X + (.9 + 1.35*((i*.61) % 1)*1.6)
        for a, b in ((-X, j), (j, X)): pn(a + .0012, b - .0012, y + .0025, y + w_ - .0025, Z - .026, Z, CU, "x", .003)
        for x in [-X + .06, X - .06] + [-X + .06 + q*(2*X - .12)/8 for q in range(1, 8)]: [cil((x, y + w_*f, Z + .0002), .0042, .0012, IN, lados=16, ch=0) for f in (.25, .75)] if i < 12 else None
    for a, b, c, d, v in ((-X, X, Y0 + .012, Y0 + .036, "x"), (X - .036, X - .012, Y0 + .04, Y1, "y"), (-X + .012, -X + .036, Y0 + .04, Y1, "y")): [pn(a, b, c, d, -.03 + k*.125, -.03 + k*.125 + .121, IT, v, .003) for k in range(4)]
    # degraus com luz embaixo do focinho
    sx0, sx1 = -1.50, .34
    for i in range(3):
        z = Z*(3 - i)/4 - .002; y1 = Y0 + .012 - i*.31
        for k in range(2): pn(sx0, sx1, y1 - .155*(k + 1) + .002 - .012, y1 - .155*k - .002 - .012, z - .030, z, CU, "x", .004)
        pn(sx0 + .03, sx1 - .03, y1 - .290, y1 - .268, z - Z/4 - .002, z - .032, IT, "x", .002); bl(sx0 + .05, sx1 - .05, y1 - .300, y1 - .294, z - .036, z - .031, LED, 0); luzes.append((area(((sx0 + sx1)/2, y1 - .300, z - .038), ((sx0 + sx1)/2, y1 - .37, z - .3), sx1 - sx0 - .1, .012, 3.4), 3.4))
        for x in (sx0, sx1 - .04): pn(x, x + .04, y1 - .30, y1 - .012, -.03, z - .031, IT, "y", .003)
    bl(sx0 + .05, sx1 - .05, Y0 + .004, Y0 + .010, Z - .034, Z - .028, LED, 0); luzes.append((area(((sx0 + sx1)/2, Y0 + .002, Z - .038), ((sx0 + sx1)/2, Y0 - .07, Z - .3), sx1 - sx0 - .1, .012, 3.4), 3.4))
    # casa: parede com vão, sala rasa atrás e porta camarão de quatro folhas
    H, vx0, vx1, vz = 3.42, -1.55, .85, Z + 2.20; P0, P1 = Y1, Y1 + .16
    for a, b, c, d in ((-X - .55, vx0, -.05, H), (vx1, X + .55, -.05, H), (vx0, vx1, vz, H), (vx0, vx1, -.05, Z)): bl(a, b, P0, P1, c, d, PAR, .003)
    bl(-X - .60, X + .60, P0 - .10, P1 + .02, H, H + .06, CI, .006); bl(vx0 - .3, vx1 + .3, P1 - .02, P1 + 1.0, Z - .05, Z - .004, PI, .001); taco(vx0, vx1, P0 - .01, P1 + 1.0, Z, .16, 1.2, PI)
    bl(vx0 - .3, vx1 + .3, P1 + 1.0, P1 + 1.05, Z - .05, vz + .15, DEN, 0); bl(vx0 - .3, vx0 - .25, P1, P1 + 1.0, Z - .05, vz + .15, DEN, 0); bl(vx1 + .25, vx1 + .3, P1, P1 + 1.0, Z - .05, vz + .15, DEN, 0); bl(vx0 - .3, vx1 + .3, P1, P1 + 1.05, vz + .10, vz + .15, DEN, 0)
    pn(-1.15, .45, P1 + .64, P1 + .98, Z + .24, Z + .74, IT, "x", .004); [bl(x, x + .035, P1 + .68, P1 + .94, Z, Z + .24, FE, .002) for x in (-1.08, .345)]; vaso((-.95, P1 + .80, Z + .74), .085, .13, BR, .40, 24, 9); q = No("tela"); r_ = q.ruido(2.4, 3, .5, 1.2); TL = q.liga(cor=q.rampa(r_, (.36, (.62, .56, .45)), (.44, (.13, .10, .28)), (.52, (.66, .60, .50)), (.60, (.50, .20, .07))), aspero=.8, metal=0.); bl(-.70, .20, P1 + .965, P1 + .998, Z + 1.02, Z + 1.72, IT, .002); bl(-.68, .18, P1 + .962, P1 + .967, Z + 1.04, Z + 1.70, TL, 0)
    torno([(0, 0), (.055, 0), (.075, .05), (.060, .13), (.045, .15), (.040, .15), (0, .13)], TE, (.05, P1 + .80, Z + .74)); torno([(0, 0), (.040, 0), (.045, .09), (.015, .14), (.018, .24), (.013, .24), (0, .10)], LA, (.26, P1 + .80, Z + .74))
    luzes += [(area((-.35, P1 + .50, vz + .09), (-.35, P1 + .6, Z), 1.4, .3, 34), 34), (area((-.35, P1 + .30, vz + .05), (-.35, P0 - 2, Z), 1.6, .3, 14), 14)]
    for a, b, c, d in ((vx0, vx0 + .05, Z, vz), (vx1 - .05, vx1, Z, vz), (vx0, vx1, vz - .05, vz)): pn(a, b, P0 - .02, P1 + .01, c, d, PO, "x" if b - a > 1 else "z", .003)
    lf = (vx1 - vx0 - .10)/4; folhas = []
    def camarao(w, s):  # folha com almofada de venezianas, dobradiça na origem, abrindo no sentido s
        z0, z1 = Z + .012, vz - .055
        for a, b, c, d in ((0, .075, z0, z1), (w - .075, w, z0, z1), (.075, w - .075, z0, z0 + .14), (.075, w - .075, z1 - .09, z1), (.075, w - .075, z0 + .92, z0 + 1.0)): pn(min(s*a, s*b), max(s*a, s*b), -.018, .018, c, d, PO, "x" if b - a > .1 else "z", .003)
        for zz0, zz1 in ((z0 + .14, z0 + .92), (z0 + 1.0, z1 - .09)):
            k = round((zz1 - zz0)/.042)
            for i in range(k): o = pn(-(w - .15)/2, (w - .15)/2, -.022, .022, -.004, .004, PO, "x", .002); o.matrix_world = Matrix.Translation((s*w/2, 0, zz0 + (i + .5)*(zz1 - zz0)/k)) @ Matrix.Rotation(math.radians(-42), 4, "X") @ o.matrix_world
    for lado, xh in ((1, vx0 + .05), (-1, vx1 - .05)): folhas.append((lado, xh, grupo(lambda: camarao(lf - .003, lado)), grupo(lambda: camarao(lf - .003, lado))))
    # pergolado: colunas, vigas duplas, caibros e ripas que giram
    Zv = Z + 2.42
    for x in (-X + .22, X - .22): pn(x - .07, x + .07, Y0 + .13, Y0 + .27, Z - .02, Zv + .02, IT, "z", .006); bl(x - .085, x + .085, Y0 + .115, Y0 + .285, Z, Z + .07, FE, .003); [cil((x + s*.088, Y0 + .20, Z + .035), .008, .010, IN, (s, 0, 0), 6, .001) for s in (-1, 1)]
    for y in (Y0 + .095, Y0 + .275):
        pn(-X - .12, X + .12, y - .024, y + .024, Zv - .16, Zv + .03, IT, "x", .005)
        for x in (-X + .22, X - .22): [cil((x + s*.035, y + (-.027 if y < Y0 + .2 else .027), Zv - .065 + s*.045), .012, .008, FE, (0, 1, 0), 6, .001) for s in (-1, 1)]
    pn(-X - .12, X + .12, P0 - .055, P0 - .002, Zv - .16, Zv + .03, IT, "x", .005); nc = 6; ripas = []
    for i in range(nc): x = -X + .22 + i*(2*X - .44)/(nc - 1); pn(x - .024, x + .024, Y0 - .16, P0 - .002, Zv + .03, Zv + .17, IT, "y", .005)
    for i in range(nc - 1):
        a = -X + .22 + i*(2*X - .44)/(nc - 1) + .027; b = a + (2*X - .44)/(nc - 1) - .054
        for k in range(22): y = Y0 - .06 + k*.143; ripas.append(grupo(lambda: pn(a, b, y - .068, y + .068, Zv + .091, Zv + .109, CU, "x", .003), ((a + b)/2, y, Zv + .10)))
    # guarda-corpo do lado direito e na frente
    def guarda(p, q):
        p, q = Vector(p), Vector(q); d = (q - p); L = d.length; d.normalize(); v = "x" if abs(d.x) > .5 else "y"; k = max(2, round(L/1.1) + 1)
        for i in range(k): c = p + d*(.04 + (L - .08)*i/(k - 1)); pn(c.x - .035, c.x + .035, c.y - .035, c.y + .035, Z, Z + .98, IT, "z", .004)
        m = lambda e, z0, z1: pn(min(p.x, q.x) - (e if v == "y" else 0), max(p.x, q.x) + (e if v == "y" else 0), min(p.y, q.y) - (e if v == "x" else 0), max(p.y, q.y) + (e if v == "x" else 0), z0, z1, IT, v, .006); m(.055, Z + .98, Z + 1.015)
        for i in range(7): c = (p + q)/2; cil((c.x, c.y, Z + .12 + i*.115), .0035, L - .05, IN, d, 16, 0)
    guarda((X - .06, Y0 + .34, 0), (X - .06, Y1 - .02, 0)); guarda((.46, Y0 + .055, 0), (X - .32, Y0 + .055, 0))
    # mesa, bancos, cadeiras e mesa posta
    mx, my, mt = .95, -.45, Z + .75
    for i in range(5): pn(mx - .85, mx + .85, my - .42 + i*.168 + .002, my - .42 + (i + 1)*.168 - .002, mt - .035, mt, IT, "x", .004)
    for s in (-1, 1): pn(mx + s*.68 - .035, mx + s*.68 + .035, my - .36, my + .36, mt - .11, mt - .036, IT, "y", .004); [tabua((mx + s*.68, my + r_*.25, Z + .32), (0, r_*.20, -1), (1, 0, 0), (.66, .07, .07), IT, .004) for r_ in (-1, 1)]
    pn(mx - .66, mx + .66, my - .03, my + .03, Z + .30, Z + .37, IT, "x", .004)
    for i in range(3): pn(mx - .75, mx + .75, my - .86 + i*.105 + .002, my - .86 + (i + 1)*.105 - .002, Z + .43, Z + .46, IT, "x", .004)
    for s in (-1, 1): pn(mx + s*.60 - .03, mx + s*.60 + .03, my - .84, my - .57, Z, Z + .43, IT, "z", .004)
    AS_ = tecido("assento", (.52, .47, .39))
    def cadeira(c, giro):
        def m():
            for x in (-.22, .22): pn(x - .019, x + .019, -.23, -.19, 0, .44, IT, "z", .004); tabua((x, .225, .42), (0, .10, 1), (1, 0, 0), (.85, .038, .038), IT, .004)
            pn(-.24, .24, -.23, .23, .425, .450, IT, "x", .006); fofo((0, -.005, .470), (.44, .43, .05), AS_, .35); [tabua((0, .235 + .012*k, .60 + k*.085), (1, 0, 0), (0, .10, 1), (.41, .055, .018), IT, .004) for k in range(3)]
        e = grupo(m); e.location, e.rotation_euler = (*c, Z), (0, 0, giro)
    cadeira((mx - .42, my + .72), -.10); cadeira((mx + .40, my + .78), .16)
    for i, (x, y) in enumerate(((-.45, -.27), (.35, -.27), (-.42, .27), (.42, .27))): pratos((mx + x, my + y, mt), .135, 1, BR); pratos((mx + x, my + y, mt + .010), .10, 1, TE); copo((mx + x + .19, my + y*.72, mt), .034, .13, VI); [bl(mx + x + s*.165 - .007, mx + x + s*.165 + .007, my + y - .09, my + y + .09, mt, mt + .003, IN, .001) for s in (-1, 1)]
    pn(mx - .28, mx + .20, my - .085, my + .085, mt, mt + .018, CU, "x", .008); PAO = parede("pao", (.42, .225, .090), 1.4); fofo((mx - .10, my, mt + .055), (.24, .11, .08), PAO, .75); garrafinha((mx + .31, my + .02, mt), .038, .30, liso("vinho", (.025, .035, .012), .08), LA); tigela((mx - .62, my, mt), .13, .08, TE)
    LAR = [liso(f"fruta{i}", c, .42, 0., .8) for i, c in enumerate(((.62, .20, .015), (.38, .40, .030), (.45, .040, .022)))]
    for i, (x, y, z) in enumerate(((-.045, -.02, .06), (.045, -.03, .06), (.0, .05, .06), (0, 0, .115))): bpy.ops.mesh.primitive_uv_sphere_add(radius=.036, segments=32, ring_count=16, location=(mx - .62 + x, my + y, mt + z)); fim(bpy.context.object, LAR[(0, 1, 2, 0)[i]])
    # canto de descanso: banco baixo com almofadas, manta e mesinha
    bx, by = -1.78, .38
    for i in range(5): pn(bx - .36 + i*.145 + .002, bx - .36 + (i + 1)*.145 - .002, by - .78, by + .78, Z + .27, Z + .30, IT, "y", .004)
    for a in (-.66, .66): pn(bx - .34, bx + .34, by + a - .035, by + a + .035, Z, Z + .27, IT, "x", .004)
    SO = tecido("estofado", (.56, .52, .45)); ROX, MOS = tecido("roxo", (.125, .085, .24)), tecido("mostarda", (.50, .255, .055)); fofo((bx + .02, by, Z + .37), (.70, 1.50, .15), SO, .2); [fofo((bx - .27, by + a, Z + .62), (.18, .68, .42), SO, .32, (0, -.18, 0)) for a in (-.37, .37)]; fofo((bx - .10, by - .48, Z + .60), (.15, .42, .40), ROX, .38, (0, -.30, .15)); fofo((bx - .08, by + .50, Z + .60), (.15, .42, .40), MOS, .38, (0, -.32, -.10))
    pn(bx - .39, bx - .355, by - .78, by + .78, Z + .27, Z + .80, IT, "y", .005)
    cil((-1.02, .10, Z + .36), .22, .028, CU, ch=.005, lados=96); [cil((-1.02 + .13*math.cos(a), .10 + .13*math.sin(a), Z + .17), .013, .35, FE, (math.cos(a)*.2, math.sin(a)*.2, -1), 24) for a in (.5, 2.6, 4.7)]; copo((-1.08, .06, Z + .374), .038, .085, BR); bl(-1.02, -.88, .10, .20, Z + .374, Z + .394, liso("livro", (.13, .10, .28), .5), .002)
    # vasos
    for x, y, r, h, al, k, m in ((2.0, .92, .19, .42, .80, 34, TE), (-2.08, -1.55, .17, .36, .62, 30, CI), (1.42, 1.02, .13, .27, .46, 26, BR)): torno([(0, 0), (r*.68, 0), (r*.74, .01), (r, h), (r*.92, h), (r*.82, h*.86), (0, h*.86)], m, (x, y, Z)); folhagem((x, y, Z + h*.86), al, k, int(x*10) + 40)
    arbusto((-2.70, -2.55, .10), .27, .30, 2300, sem=60); arbusto((2.62, -2.55, .12), .30, .34, 2600, (.080, .140, .045), 61); arbusto((1.15, -2.36, .06), .22, .22, 1800, sem=62, folha=.045); arbusto((1.75, -2.40, .10), .24, .28, 1900, (.080, .140, .045), 63, .045); arbusto((-2.72, .60, .14), .24, .38, 2100, sem=64)
    for x, y in ((-2.05, -2.72), (2.15, -2.80)): cil((x, y, .12), .030, .40, FE, ch=.003); cil((x, y, .30), .031, .035, LED, ch=.001); luzes.append((area((x, y, .285), (x, y, -9), .16, .16, 6), 6))
    # luzes: varal de lâmpadas, pendente de palha sobre a mesa e arandelas na parede
    for y0_, y1_ in ((Y0 + .36, P0 - .08),):
        for x0_, x1_, q in ((-X + .30, X - .30, 0), (X - .30, -X + .30, 1)):
            pts = [Vector((x0_ + (x1_ - x0_)*i/24, y0_ + (y1_ - y0_)*(i/24), Zv - .07 - .20*math.sin(math.pi*((i/12) % 1)))) for i in range(25)]; tubo([tuple(p) for p in pts], .003, FE, lados=8)
            for p in pts[1::2]: cil(p - Vector((0, 0, .022)), .011, .036, FE, lados=24, ch=.001); bpy.ops.mesh.primitive_uv_sphere_add(radius=.021, segments=24, ring_count=12, location=p - Vector((0, 0, .058))); fim(bpy.context.object, GL)
    PA = madeira("palha", (.52, .36, .18), (.36, .22, .095), .003, (.02, -.05)); cil((mx, my, Zv - .30), .003, .62, FE, lados=12, ch=0)
    for k in range(17): q = k/16; r = .055 + .185*math.sin(q*1.62)**.8; tubo([(mx + r*math.cos(i/20*6.283), my + r*math.sin(i/20*6.283), Zv - .62 - .23*q) for i in range(20)], .0055, PA, True, 12)
    for i in range(22): a = i/22*6.283; tubo([(mx + (.055 + .185*math.sin(q*1.62)**.8)*math.cos(a), my + (.055 + .185*math.sin(q*1.62)**.8)*math.sin(a), Zv - .62 - .23*q) for q in (0, .15, .35, .6, .8, 1)], .003, PA, lados=8)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.045, segments=32, ring_count=16, location=(mx, my, Zv - .74)); fim(bpy.context.object, GL); luzes.append((area((mx, my, Zv - .80), (mx, my, 0), .20, .20, 20), 20))
    for x in (-2.12, 1.75): bl(x - .045, x + .045, P0 - .085, P0 - .02, Z + 1.62, Z + 1.84, FE, .003); bl(x - .02, x + .02, P0 - .021, P0 + .001, Z + 1.69, Z + 1.77, FE, .002); luzes += [(area((x, P0 - .055, Z + 1.615), (x, P0 - .035, 0), .05, .04, 8), 8), (area((x, P0 - .055, Z + 1.845), (x, P0 - .035, 9), .05, .04, 5), 5)]
    luzes.append((area((0, -.3, Zv - .12), (0, -.3, 0), 3.4, 1.6, 26), 26)); luzes.append((area((0, -.3, Zv - .42), (0, -.3, 9), 3.6, 2.4, 60), 60))  # a segunda acende as ripas por baixo
    for o, W in luzes:
        if isinstance(o, bpy.types.Object): o.data.color = (1, .77, .54)  # luz menos laranja: aqui quase tudo já é madeira
    ambiente("courtyard.exr", .8, 2.4, .5); sol = poe_sol(44, 40)
    def anima(t):
        k = fase(t, .20, .62); [setattr(o.rotation_euler, "x", -math.radians(72)*k) for o in ripas]; k = fase(t, .36, .92); a = math.radians(83)*k
        for lado, xh, f1, f2 in folhas:  # camarão: a primeira folha abre para fora e a segunda dobra sobre ela
            f1.location, f1.rotation_euler = (xh, P0 + .03, 0), (0, 0, -lado*a); x2, y2 = xh + lado*lf*math.cos(a), P0 + .03 - lf*math.sin(a); f2.location, f2.rotation_euler = (x2, y2, 0), (0, 0, lado*a)
        dia_e_noite(sol, luzes, t, 3.6)
    return anima, dict(giro=-52, arco=-32, largura=8.5, alvo=(0, -.75, 1.32), altura=15, dist=15, desvio=(.0, .0)), .2

# foto de perto de cada ofício: giro, largura do quadro, alvo, altura da câmera, distância e, se preciso, quanto está aberto (0 a 1) e luz a mais
PERTO = dict(moveis=(-22, 2.30, (.66, -.60, .92), 27, 5), vidro=(-52, 1.9, (-.40, .02, .54), 17, 6, .62, .15), portao=(146, 1.22, (.13, .38, .20), 24, 2.2, .55, 1.1), madeira=(-26, 3.0, (.30, -1.7, .86), 14, 6.5))

if __name__ == "__main__":
    anima, k, exp = dict(moveis=moveis, vidro=fachada, portao=entrada, madeira=varanda)[PECA](); giro, arco, desvio = k.pop("giro"), k.pop("arco"), k.pop("desvio"); L = int(TAM)
    for m in bpy.data.materials:  # folha pequena com luz por dentro fica avermelhada nesta escala
        if m.name.startswith("folha"): m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0
    def olha(g, sx=0.): eixo.rotation_euler, cam.data.shift_x = (0, 0, -math.radians(g)), sx; bpy.context.view_layer.update()
    if TS[0] == "perto":
        g, larg, alvo, alt, dist, *ajuste = PERTO[PECA]; aberto, luz = ajuste or (1, 0); v = Matrix.Rotation(math.radians(g), 4, "Z") @ Vector(alvo)  # o alvo é um ponto da cena, e a câmera gira em volta do zero
        anima(aberto); camera(larg, v, alt, dist); cam.data.dof.focus_distance, cam.data.dof.aperture_fstop = dist, 1.6; olha(g); foto(os.path.join(SAIDA, f"{PECA}-perto.png"), L, L//2, int(AM), exp + luz); sys.exit()
    camera(**k); cam.data.dof.use_dof = False
    for q in map(int, TS):
        t = q/(QUADROS - 1); anima(t); olha(giro - arco*suave(t), desvio[0] + (desvio[1] - desvio[0])*suave(t)); foto(os.path.join(SAIDA, f"{PECA}-{q:02}.png"), L, L*3//4, int(AM), exp)
