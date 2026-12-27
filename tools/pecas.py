# As cinco peças do cartão de demonstrações, uma por ramo. Cada uma gira e se monta enquanto vem para a frente.
# Uso: blender -b --factory-startup -P tools/pecas.py -- <pasta> <tamanho> <amostras> <peça> <t> [<t>...]
#      t vai de 0 (de lado, fechada) a 1 (de frente, pronta).   Peças: metal portao moveis vidro madeira
import sys, os, math, random
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from oficina import *
from mathutils import Quaternion
SAIDA, TAM, AM, PECA, *TS = sys.argv[sys.argv.index("--") + 1:]
suave = lambda t: t*t*(3 - 2*t)
pulso = lambda t: math.sin(math.pi*min(1, max(0, t)))**2  # abre no meio do caminho e fecha no fim

def metal():
    Z0 = .022
    caixa((-.06, 0, .011), (.27, .25, .021), ACO, .0014)
    perfil(.20, .20, .009, .014, .016, .41, ACO, "z", (-.06, 0, Z0)); C.collection.objects[-1].rotation_euler = (0, 0, math.pi/2)
    for sx in (-1, 1): cordao((-.06 + sx*.10, -.098, Z0), (-.06 + sx*.10, .098, Z0), (sx, 0, 0), (0, 0, 1), .009)
    cordao((-.142, -.0045, Z0), (.022, -.0045, Z0), (0, -1, 0), (0, 0, 1), .008)
    zv, hv, bv, X = .245, .25, .125, .0605
    for sz in (-1, 1):
        ze = zv + sz*(hv/2 - .006)
        for sy in (-1, 1): caixa((-.06, sy*.052, ze), (.170, .092, .010), ACO)
        cordao((-.14, -.0045, ze + .005), (.02, -.0045, ze + .005), (0, -1, 0), (0, 0, 1), .006)
        cordao((.0255, -.095, ze + .005), (.0255, -.008, ze + .005), (-1, 0, 0), (0, 0, 1), .006)
    for x in (-.175, .055):
        for y in (-.095, .095): porca((x, y, Z0), (0, 0, 1), .020, .020)
    def viga():
        caixa((.0505, 0, zv), (.020, .17, .33), ACO, .0012)
        perfil(hv, bv, .007, .011, .012, .235, QUENTE, "x", (X, 0, zv))
        for sz in (-1, 1): cordao((X, -bv/2, zv + sz*hv/2), (X, bv/2, zv + sz*hv/2), (1, 0, 0), (0, 0, sz), .008)
        for sy in (-1, 1): cordao((X, sy*.0035, zv - hv/2 + .025), (X, sy*.0035, zv + hv/2 - .025), (1, 0, 0), (0, sy, 0), .0065)
    v = grupo(viga)
    ps = [grupo(lambda: porca((X, y*(1.1 if abs(z) > .1 else .86), zv + z), (1, 0, 0), .020, .014), (X, y, zv + z)) for z in (-.137, -.072, .072, .137) for y in (-.058, .058)]
    def anima(t):
        k = pulso(t); v.location.x = .075*k
        for i, p in enumerate(ps): p.location.x = X + (.075 + .10 + .02*(i % 3))*k; p.rotation_euler.x = 9*k
    return anima, dict(giro=-34, arco=48, largura=.72, alvo=(.02, 0, .185))

def portao():
    """Trecho cortado de um portão, em tamanho real: montante, fechadura, travessas e ripas de cumaru."""
    PRETO = liso("pintura", (.020, .022, .025), .40, 0., .5); IN, LA, CU = INOX(), LATAO(), CUMARU(); X, H = .155, .43
    def oco(c, t, esp=.003):  # tubo retangular deitado, aberto na ponta cortada
        (x, y, z), (lx, ly, lz) = c, t
        for s in (-1, 1): caixa((x, y + s*(ly/2 - esp/2), z), (lx, esp, lz), PRETO, .0010); caixa((x, y, z + s*(lz/2 - esp/2)), (lx, ly, esp), PRETO, .0010)
    caixa((X, 0, H/2 + .002), (.072, .046, H), PRETO, .0040); caixa((X, 0, H + .004), (.072, .046, .004), PRETO, .0015)
    ripas = []
    for k, (z, comp) in enumerate(((.036, .285), (H - .034, .235))): oco((X - .036 - comp/2, 0, z), (comp, .040, .060))
    for i, comp in enumerate((.335, .300, .345, .285, .315)):
        z = .102 + i*.0565; ripas.append(grupo(lambda: tabua((X - .036 - comp/2, 0, z), (1, 0, 0), (0, 0, 1), (comp, .049, .022), CU, .0025)))
    # fechadura: espelho de inox, cilindro e maçaneta
    caixa((X, -.0255, .225), (.046, .005, .235), IN, .0022)
    for z in (.120, .330): cil((X, -.0290, z), .0060, .0026, IN, (0, -1, 0), 48, .0008); caixa((X, -.0304, z), (.0084, .0006, .0014), PRETO, 0)
    torno([(0, .011), (.0088, .011), (.0100, .0095), (.0100, 0)], LA, (X, -.0275, .172), (0, -1, 0), 96); caixa((X, -.0390, .172), (.0024, .0010, .0100), PRETO, 0)
    torno([(.0190, 0), (.0190, .007), (.0175, .0095), (0, .0095)], IN, (X, -.0275, .262), (0, -1, 0), 128)
    a = grupo(lambda: (cil((X, -.052, .262), .0098, .036, IN, (0, 1, 0), 96, .001), tubo([(X, -.060, .262), (X, -.074, .262), (X - .006, -.081, .262), (X - .022, -.082, .262), (X - .128, -.080, .262)], .0098, IN, lados=48)), (X, 0, .262))
    def chave():
        caixa((X, -.0560, .172), (.0024, .034, .0088), LA, .0004)
        torno([(.0050, -.0013), (.0150, -.0013), (.0158, 0), (.0150, .0013), (.0050, .0013), (.0050, -.0013)], LA, (X, -.0860, .172), (1, 0, 0), 96)
        tubo([(X + .019*math.sin(q)*.45, -.0935 - .002*math.cos(q), .155 + .019*math.cos(q)) for q in [i/16*2*math.pi for i in range(16)]], .0013, IN, True)
        outra = Vector((X + .003, -.0945, .136)); caixa(outra - Vector((0, 0, .040)), (.0088, .0024, .044), IN, .0004); torno([(.0050, -.0013), (.0135, -.0013), (.0142, 0), (.0135, .0013), (.0050, .0013), (.0050, -.0013)], IN, outra - Vector((0, 0, .008)), (0, 1, 0), 96)
    c = grupo(chave, (X, 0, .172))
    def anima(t):
        for i, o in enumerate(ripas): o.location.x = -.16*(1 - suave(min(1, max(0, (t - .30 - i*.06)/.42)))) if t > .02 else 0
        k = suave(min(1, t/.10)) if t < .10 else 1
        if t < .30: 
            for o in ripas: o.location.x = -.16*suave(min(1, t/.30))
        c.location.y = -.05*pulso((t - .1)/.5); a.rotation_euler.y = -.50*pulso((t - .55)/.45)
    return anima, dict(giro=-27, arco=40, largura=.72, alvo=(-.01, 0, .195))

def moveis():
    NO, CA, LA = NOGUEIRA(), CARVALHO(), LATAO(); BR = liso("louca", (.72, .69, .63), .38, 0., .3); TE = liso("barro", (.42, .17, .085), .7, 0., .8)
    LED = luz_led("led", (1, .62, .30), 48)
    L, P, H, e, z0 = .40, .23, .43, .018, .030
    for x in (-L/2 + .05, L/2 - .05):
        for y in (-P/2 + .045, P/2 - .045): torno([(.007, 0), (.011, .030)], LA, (x, y, 0))
    for x in (-L/2 + e/2, L/2 - e/2): tabua((x, 0, z0 + H/2), (0, 0, 1), (0, 1, 0), (H, P, e), NO)
    for z in (z0 + e/2, z0 + .118, z0 + H - e/2): tabua((0, 0, z), (1, 0, 0), (0, 1, 0), (L - 2*e, P, e if z != z0 + .118 else .014), NO)
    tabua((0, P/2 - .006, z0 + H/2), (1, 0, 0), (0, 0, 1), (L - 2*e, H - 2*e, .008), CA)
    zp = z0 + .268; tabua((0, .014, zp), (1, 0, 0), (0, 1, 0), (L - 2*e - .002, P - .05, .012), CA)
    for z in (z0 + H - e - .003, zp - .0075): caixa((0, -.02 + .10, z), (L - .07, .008, .003), LED, 0)
    # dentro: louça e vaso
    torno([(0, .002), (.022, .002), (.034, .022), (.038, .046), (.032, .070), (.017, .086), (.0145, .098), (.019, .106), (.0165, .106), (.012, .098), (0, .09)], TE, (-.095, .02, zp + .006))
    for i in range(4): torno([(0, .0), (.020, .0), (.034, .013), (.043, .021), (.0415, .0215), (.032, .0145), (0, .003)], BR, (.075, .012, zp + .006 + i*.0075))
    for i, x in enumerate((-.10, -.045)): torno([(0, 0), (.019, 0), (.0225, .010), (.0225, .052), (.0205, .052), (.020, .008), (0, .006)], BR, (x, .01 + i*.02, z0 + .125))
    torno([(0, 0), (.030, 0), (.046, .024), (.051, .044), (.049, .044), (.043, .024), (0, .006)], TE, (.075, .01, z0 + .125))
    # portas ripadas
    hz = z0 + .125 + (H - .125 - .003)/2; hp = H - .125 - .006; lp = L/2 - .0015
    def porta(s):
        def m():
            tabua((s*(lp/2 + .0008), -P/2 - .008, hz), (0, 0, 1), (1, 0, 0), (hp, lp, .012), NO)
            nr = 14; pr = lp/nr
            for i in range(nr):
                o = tabua((s*(.0008 + pr*(i + .5)), -P/2 - .0165, hz), (0, 0, 1), (1, 0, 0), (hp, pr*.90, .012), NO, .0052)
            torno([(.0045, 0), (.0045, .013), (.0105, .017), (.0125, .022), (.0115, .026), (0, .0275)], LA, (s*.0215, -P/2 - .0215, hz - .01), (0, -1, 0))
        return grupo(m, (s*L/2, -P/2, 0))
    pe, pd = porta(-1), porta(1)
    # gaveta com encaixe cauda de andorinha
    def gav():
        tabua((0, -P/2 - .009, z0 + .061), (1, 0, 0), (0, 0, 1), (L - .003, .104, .020), NO, .0016)
        for i in range(2): torno([(.0045, 0), (.0045, .013), (.0105, .017), (.0125, .022), (.0115, .026), (0, .0275)], LA, ((-1, 1)[i]*.09, -P/2 - .0185, z0 + .061), (0, -1, 0))
        for s in (-1, 1):
            x = s*(L/2 - e - .010); tabua((x, 0, z0 + .064), (0, 1, 0), (0, 0, 1), (P - .02, .078, .012), CA)
            for k in range(4):
                zc = z0 + .064 - .039 + .078*(k + .5)/4; a, b = .0040, .0068
                y0, y1, xx = -P/2 + .0015, -P/2 + .0165, x + s*.0062
                vs = [(xx, y0, zc - b), (xx, y0, zc + b), (xx, y1, zc + a), (xx, y1, zc - a)]; malha("pino", vs + [(q[0] - s*.004, q[1], q[2]) for q in vs], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)], NO)
        tabua((0, 0, z0 + .032), (1, 0, 0), (0, 1, 0), (L - 2*e - .03, P - .02, .006), CA)
        tabua((0, P/2 - .016, z0 + .060), (1, 0, 0), (0, 0, 1), (L - 2*e - .03, .066, .010), CA)
    g = grupo(gav)
    def anima(t):
        k = suave(min(1, max(0, (t - .35)/.65))); pe.rotation_euler.z = -math.radians(122)*k; pd.rotation_euler.z = math.radians(128)*k; g.location.y = -.105*suave(min(1, max(0, (t - .5)/.5)))
    return anima, dict(giro=17, arco=62, largura=.90, alvo=(.02, -.03, .20))

def folhagem(c, alt, n, semente=3):
    """Vaso com folhas compridas, que caem com o próprio peso."""
    random.seed(semente); V = liso("folha", (.040, .125, .035), .42, 0., .2); V.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = .15
    for k in range(n):
        a, inc, comp = k*2.4 + random.uniform(-.3, .3), random.uniform(.35, 1.25), alt*random.uniform(.7, 1.1); vs, fs, m = [], [], 18
        x = z = 0
        for i in range(m + 1):
            q = i/m; ang = 1.5 - inc*(.35 + 1.5*q); lg = comp*.105*math.sin(math.pi*min(1, q*.94 + .06))**.8
            if i: x += math.cos(ang)*comp/m; z += math.sin(ang)*comp/m
            for s in (-1, 0, 1): vs.append((x*math.cos(a) - s*lg*math.sin(a), x*math.sin(a) + s*lg*math.cos(a), z + abs(s)*lg*.35))
            if i: j = 3*i; fs += [(j - 3, j, j + 1, j - 2), (j - 2, j + 1, j + 2, j - 1)]
        o = malha("folha", vs, fs, V); o.location = c; o.modifiers.new("s", "SOLIDIFY").thickness = alt*.006; u = o.modifiers.new("u", "SUBSURF"); u.levels = u.render_levels = 1

def peca_vidro():
    """Box de banheiro, em escala: a porta corre, o nicho acende e o chuveiro liga."""
    PR = liso("preto", (.016, .017, .018), .38, .6, .3); VI = vidro("vidro", (.40, .88, .72), 5.); AG = vidro("agua", dens=0, ior=1.33); LED = luz_led("led", (1, .74, .45), 0)
    BORDA = vidro("borda", dens=0, aspero=.18); b = BORDA.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.30, .84, .66, 1); b.inputs["Transmission Weight"].default_value = .5
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (.20, .85, .62, 1), .30
    L, P, H, e = .36, .27, .425, .0055; x0, x1, y0, y1 = -L/2, L/2, -P/2, P/2
    # azulejo esmaltado: cada peça com um tom e uma leve inclinação, como o feito à mão
    s = No("azulejo"); ob = s.n.new("ShaderNodeObjectInfo"); cor = s.rampa(ob.outputs["Random"], (0., (.62, .58, .50)), (.5, (.76, .73, .66)), (1., (.86, .84, .78)))
    s.relevo(s.ruido(38, 3), .25, .0012); s.p.inputs["Coat Weight"].default_value = .5; s.p.inputs["Coat Roughness"].default_value = .06; AZ = s.liga(cor=cor, aspero=.16, metal=0.)
    RE = liso("rejunte", (.36, .34, .31), .9); PE = liso("pedra", (.33, .31, .28), .5, 0., .6); tw, th, g = .0225, .0530, .0011
    bpy.ops.mesh.primitive_cube_add(size=1); mod = bpy.context.object; mod.scale = (tw - g, .004, th - g); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); fim(mod, AZ, .0011, 2)
    nx0, nx1, nz0, nz1 = x0 + 8*tw, x0 + 14*tw, .012 + 3*th, .012 + 5*th
    def azulejo(p, giro):
        o = mod.copy(); C.collection.objects.link(o); o.location = p; o.rotation_euler = (random.uniform(-.010, .010), random.uniform(-.004, .004), giro + random.uniform(-.012, .012))
    for i in range(16):
        for k in range(8):
            x, z = x0 + (i + .5)*tw, .012 + (k + .5)*th
            if not (nx0 < x < nx1 and nz0 < z < nz1): azulejo((x, y1 - .001, z), 0)
    for j in range(12):
        for k in range(8): azulejo((x0 + .001, y0 + (j + .5)*tw, .012 + (k + .5)*th), math.pi/2)
    mod.location = (0, 0, -5)
    for c, m in (((0, y1 + .008, .012 + nz0/2 - .006), (L + .012, .014, nz0 - .012)), ((0, y1 + .008, (nz1 + H + .012)/2), (L + .012, .014, H + .012 - nz1)), (((x0 - .006 + nx0)/2, y1 + .008, (nz0 + nz1)/2), (nx0 - x0 + .006, .014, nz1 - nz0)), (((x1 + .006 + nx1)/2, y1 + .008, (nz0 + nz1)/2), (x1 + .006 - nx1, .014, nz1 - nz0))): caixa(c, m, RE, .0008)
    caixa((x0 - .008, .007, .012 + H/2), (.014, P + .016, H), RE, .0008)
    # nicho com luz, frascos e planta
    nc = ((nx0 + nx1)/2, (nz0 + nz1)/2); caixa((nc[0], y1 + .032, nc[1]), (nx1 - nx0 + .008, .004, nz1 - nz0 + .008), PE)
    for sg in (-1, 1): caixa((nc[0], y1 + .015, nc[1] + sg*(nz1 - nz0)/2), (nx1 - nx0 + .008, .038, .004), PE, .0006); caixa((nc[0] + sg*(nx1 - nx0)/2, y1 + .015, nc[1]), (.004, .038, nz1 - nz0), PE, .0006)
    caixa((nc[0], y1 + .006, nz1 - .004), (nx1 - nx0 - .008, .005, .0025), LED, 0)
    BA, BR = liso("barro", (.42, .17, .085), .5, 0., .4), liso("frasco", (.10, .055, .020), .12)
    for x, m, a in ((-.042, BR, .042), (-.018, BA, .034)):
        torno([(0, 0), (.0085, 0), (.0095, .002), (.0095, a*.70), (.0040, a*.84), (.0036, a), (0, a)], m, (nc[0] + x, y1 + .013, nz0 + .002)); cil((nc[0] + x, y1 + .013, nz0 + a + .004), .0028, .007, PR)
    torno([(0, 0), (.010, 0), (.0125, .018), (.0110, .018), (.0105, .014), (0, .014)], liso("vaso", (.75, .72, .66), .5), (nc[0] + .034, y1 + .013, nz0 + .002)); folhagem((nc[0] + .034, y1 + .013, nz0 + .016), .044, 9)
    # piso, ralo linear e soleira
    caixa((0, 0, .005), (L + .03, P + .03, .010), PE, .002); caixa((-.01, y1 - .030, .0104), (.20, .010, .0012), PR, .0003)
    for q in ((0, y0 - .006, .0125, L + .012, .012), (x1 + .006, 0, .0125, .012, P)): caixa(q[:3], (q[3], q[4], .006), PR, .001)
    # chuveiro e registro
    cx, cy, cz = x0 + .100, .020, .372
    tubo([(cx, y1 - .002, cz + .026), (cx, y1 - .040, cz + .026), (cx, cy + .014, cz + .026), (cx, cy, cz + .024), (cx, cy, cz + .004)], .0042, PR); cil((cx, y1 - .005, cz + .026), .0105, .004, PR, (0, 1, 0), 64, .0008)
    cil((cx, cy, cz), .042, .0050, PR, (0, 0, 1), 128, .0016); cil((cx, cy, cz + .006), .013, .009, PR, (0, 0, 1), 64, .002)
    for z, rr in ((.205, .0145), (.165, .0095)): cil((cx, y1 - .006, z), rr, .006, PR, (0, 1, 0), 96, .0012); cil((cx, y1 - .015, z), rr*.62, .016, PR, (0, 1, 0), 96, .0016)
    # banquinho com toalha
    CU = madeira("teca", (.36, .175, .075), (.20, .085, .032), .0016, (.02, -.05), aspero=.5, onda_=.010)
    for i in range(4): tabua((.090, .015 + i*.0125, .076), (1, 0, 0), (0, 1, 0), (.082, .0112, .0055), CU, .0012)
    for x in (.056, .124):
        for y in (.018, .049): tabua((x, y, .0425), (0, 0, 1), (0, 1, 0), (.064, .0075, .0075), CU, .0010)
    TO = liso("toalha", (.70, .64, .55), .95, 0., 1.)
    for i in range(3): o = tabua((.090, .034, .0835 + i*.0085), (1, 0, 0), (0, 1, 0), (.052 - i*.002, .038, .0080), TO, .0036); o.rotation_euler.z += .04*(i - 1)
    # vidros: lateral fixa, frente fixa e porta de correr
    def pano(c, m, gotas=0, sem=1):
        o = caixa(c, m, VI, .0009); o.data.materials.append(BORDA); fino = 0 if m[0] < m[1] else 1
        for q in o.data.polygons: q.material_index = 0 if abs(q.normal[fino]) > .5 else 1
        random.seed(sem); feitos = []
        for _ in range(gotas):
            r = .0006 + .0026*random.random()**4; x, z = c[0] + random.uniform(-.47, .47)*m[0], c[2] + random.uniform(-.48, .30)*m[2]
            if any((x - a)**2 + (z - b)**2 < (r + d)**2 for a, b, d in feitos): continue
            feitos.append((x, z, r)); bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=16, ring_count=10, location=(x, c[1] - m[1]/2 - r*.08, z)); g = bpy.context.object; g.scale = (1, .5, random.uniform(1., 1.7)); fim(g, AG)
    hv = .385; zv = .016 + hv/2; pano((x1 + .006, 0, zv), (e, P, hv)); pano((x0/2 - .002, y0 - .003, zv), (L/2 + .008, e, hv), 150, 5)
    caixa((0, y0 - .012, hv - .004), (L + .026, .0060, .0100), PR, .0012)
    for x in (x0 + .03, -.03): cil((x, y0 - .0075, hv - .004), .0070, .010, PR, (0, 1, 0), 64, .001)
    caixa((x0 + .003, y0 - .003, zv), (.006, .012, hv), PR, .001); caixa((x1 + .006, y1 - .003, zv), (.012, .006, hv), PR, .001)
    yp = y0 - .0215
    def porta():
        pano((.089, yp, zv + .002), (L/2 + .010, e, hv - .004), 90, 9)
        for x in (.030, .148): cil((x, yp - .0050, hv - .004), .0125, .0048, PR, (0, 1, 0), 96, .0012); cil((x, yp - .0082, hv - .004), .0042, .0016, PR, (0, 1, 0), 6, .0003); cil((x, yp + .006, hv - .004), .0125, .0040, PR, (0, 1, 0), 96, .0010)
        for s in (-1, 1): cil((.024, yp + s*.013, .205), .0032, .110, PR, (0, 0, 1), 48, .0008); [cil((.024, yp + s*.008, .205 + k*.042), .0026, .012, PR, (0, 1, 0), 32, 0) for k in (-1, 1)]
    pt = grupo(porta)
    # água: riscos que caem em ciclos inteiros, para o movimento emendar sem salto
    W = vidro("jato", dens=0, ior=1.2); q = W.node_tree.nodes["Principled BSDF"]; q.inputs["Emission Color"].default_value, q.inputs["Emission Strength"].default_value, q.inputs["Transmission Weight"].default_value = (.86, .95, 1, 1), .55, .5
    random.seed(12); jatos = []
    for k in range(150):
        rr, a = .037*math.sqrt(random.random()), random.uniform(0, 6.283); bpy.ops.mesh.primitive_uv_sphere_add(radius=.00095, segments=10, ring_count=8); o = bpy.context.object; o.scale = (1, 1, random.uniform(7, 15)); fim(o, W)
        jatos.append((o, cx + rr*math.cos(a), cy + rr*math.sin(a), random.random(), 1 + (k % 2)))
    resp = []
    for k in range(46):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=random.uniform(.0007, .0014), segments=10, ring_count=8); o = bpy.context.object; fim(o, W); a = random.uniform(0, 6.283); resp.append((o, a, random.uniform(.015, .042), random.random(), random.uniform(.010, .026), .036*math.sqrt(random.random())))
    softbox((1.15, -.80, -.42), .07, .9, .22, alvo=(0, -.1, .2))
    def anima(t, fase=0.):
        pt.location.x = -.150*suave(min(1, max(0, (t - .18)/.62))); LED.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 130*suave(min(1, max(0, (t - .50)/.30)))
        ate = (t - .55)/.30  # a água desce do chuveiro até o chão
        for o, x, y, f0, v in jatos:
            f = (f0 + v*(fase + t*3)) % 1; o.location = (x, y, cz - .006 - f*(cz - .020)); o.hide_render = f > ate
        for o, a, d, f0, alt, r0 in resp:
            f = (f0 + 2*(fase + t*3)) % 1; o.location = (cx + (r0 + d*f)*math.cos(a), cy + (r0 + d*f)*math.sin(a), .012 + alt*4*f*(1 - f)); o.hide_render = ate < 1
    return anima, dict(giro=-27, arco=44, largura=.70, alvo=(.0, 0, .195))

def peca_madeira():
    """Escada caracol, em escala: os degraus giram até o lugar, o corrimão acompanha e a luz sobe por baixo."""
    CA = madeira("carvalho", (.44, .225, .082), (.265, .118, .040), .0017, (.02, -.05), aspero=.44, onda_=.009); ES = madeira("piso", (.235, .098, .038), (.120, .044, .016), .0016, (.02, -.05), aspero=.42, onda_=.010)
    FE = liso("ferro", (.018, .018, .019), .42, .7, .4); N, RI, RE_, Z1, PA = 14, .0100, .1500, .044, .0270; ABRE = 37.; h = .0095
    # piso redondo de tábuas
    for i in range(12):
        a, b = (i - 6)*.0345, (i - 5)*.0345 - .0011; R = .2075; ys = [a + (b - a)*k/10 for k in range(11)]; lado = lambda y: math.sqrt(max(1e-6, R*R - y*y))
        pts = [(lado(y), y - (a + b)/2) for y in ys] + [(-lado(y), y - (a + b)/2) for y in reversed(ys)]; m = len(pts)
        malha("piso", [(x, y, z) for z in (0, .012) for x, y in pts], [tuple(range(m))[::-1], tuple(range(m, 2*m))] + [(j, (j + 1) % m, m + (j + 1) % m, m + j) for j in range(m)], ES, .0010).location = (0, (a + b)/2, 0)
    torno([(.2078, 0), (.2125, 0), (.2125, .0122), (.2116, .0130), (.2087, .0130), (.2078, .0122), (.2078, 0)], FE, lados=256)
    cil((0, 0, .245), .0105, .466, CA, (0, 0, 1), 96, .001); cil((0, 0, .018), .024, .012, FE, (0, 0, 1), 96, .003); torno([(0, 0), (.0135, 0), (.0150, .004), (.0135, .010), (.0080, .0155), (0, .018)], CA, (0, 0, .476))
    leds, degraus, hastes = [], [], []
    def forma(meia, r):  # contorno do degrau visto de cima, com a ponta de fora arredondada
        pts = [(RI*.6, -.0085), *[(r*math.cos(a), r*math.sin(a)) for a in [-meia + 2*meia*i/18 for i in range(19)]], (RI*.6, .0085)]; return pts
    for i in range(N):
        z = Z1 + i*PA; ult = i == N - 1; meia = math.radians(36 if ult else 20.5); LED = luz_led(f"led{i}", (1, .60, .27), 0); leds.append(LED)
        def m():
            pts = forma(meia, RE_); n = len(pts); malha("degrau", [(x, y, z + k) for k in (0, h) for x, y in pts], [tuple(range(n))[::-1], tuple(range(n, 2*n))] + [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)], CA, .0016)
            cil((0, 0, z + h/2 - PA/2 + h/2), .0142, PA - .002, CA, (0, 0, 1), 96, .0012)
            d = Vector((math.cos(-meia*.86), math.sin(-meia*.86), 0)); o = tabua(d*.083 + Vector((0, 0, z - .0012)), d, (-d.y, d.x, 0), (.112, .0040, .0022), LED, 0)
            for a in ((-meia*.80, meia*.10, meia*.85) if ult else (-meia*.70, meia*.35)):
                hastes.append((cil((.1435*math.cos(a), .1435*math.sin(a), z + h + .046), .0017, .096, FE, (0, 0, 1), 24, 0), i, math.degrees(a), z + h)); cil((.1435*math.cos(a), .1435*math.sin(a), z + h + .001), .0036, .002, FE, (0, 0, 1), 32, .0004)
        degraus.append(grupo(m))
    # corrimão: refeito a cada quadro, porque a hélice muda enquanto a escada abre
    CO = madeira("corrimao", (.36, .170, .060), (.225, .095, .032), .0030, (.02, -.05), aspero=.40, onda_=.004); n, sec = 260, 16
    me = bpy.data.meshes.new("corrimao"); me.from_pydata([(0, 0, 0)]*((n + 1)*sec), [], [(i*sec + j, i*sec + (j + 1) % sec, (i + 1)*sec + (j + 1) % sec, (i + 1)*sec + j) for i in range(n) for j in range(sec)] + [tuple(range(sec))[::-1], tuple(range(n*sec, (n + 1)*sec))])
    corr = bpy.data.objects.new("corrimao", me); C.collection.objects.link(corr); fim(corr, CO)
    def altura(graus, passo):  # altura do corrimão em cada ângulo; no patamar ele fica plano, sem quebra
        k = (graus + 8)/passo; k = N - 1 - math.log1p(math.exp(min(50, (N - 1 - k)*4)))/4; return Z1 + h + .097 + PA*max(-.4, k)
    def corrimao(passo):
        a0, a1 = -math.radians(17), math.radians(passo*(N - 1) + 32)
        def ponto(q):
            a = a0 + (a1 - a0)*q; return Vector((.1435*math.cos(a), .1435*math.sin(a), altura(math.degrees(a), passo)))
        for i in range(n + 1):
            q = i/n; p = ponto(q); tg = (ponto(min(1, q + .004)) - ponto(max(0, q - .004))).normalized(); lado = tg.cross(Vector((0, 0, 1))).normalized(); cima = lado.cross(tg); ponta = min(1, min(q, 1 - q)*60 + .55)
            for j in range(sec):
                b = j/sec*2*math.pi; cb, sb = math.cos(b), math.sin(b); me.vertices[i*sec + j].co = p + (lado*.0062*math.copysign(abs(cb)**.7, cb) + cima*.0044*math.copysign(abs(sb)**.7, sb))*ponta
        me.update()
    torno([(0, 0), (.021, 0), (.026, .004), (.030, .040), (.0275, .040), (.0255, .034), (0, .034)], liso("vaso", (.70, .66, .60), .6, 0., .8), (.150, -.105, .012)); folhagem((.150, -.105, .044), .125, 17, 5)
    def anima(t, fase=0.):
        passo = 13 + (ABRE*.0 + 27.5 - 13)*suave(min(1, max(0, (t - .08)/.72)))
        for i, d in enumerate(degraus): d.rotation_euler.z = math.radians(passo*i)
        corrimao(passo)
        for o, i, a, pe in hastes:  # cada haste termina dentro do corrimão, em qualquer momento do giro
            c = altura(passo*i + a, passo) - .001 - pe; o.scale.z = c/.096; o.location.z = pe + c/2
        for i, l in enumerate(leds):
            liga = suave(min(1, max(0, (t - .42 - i*.032)/.14))); onda = .72 + .28*math.cos(2*math.pi*(fase - i/N)); l.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 46*liga*onda
    return anima, dict(giro=60, arco=56, largura=.74, alvo=(0, 0, .222))

# --- pedaços soltos que voam em volta, como os ingredientes ---
def parafuso(mat, D=.020, L=.062):
    cil((0, 0, L/2 + D*.32), D*.866, D*.64, mat, (0, 0, 1), 6, .0016); cil((0, 0, 0), D/2*.96, L, mat, (0, 0, 1), 64, .001)
    vs, fs, n, passo = [], [], 40, D*.125; voltas = int(L*.62/passo)
    for i in range(n*voltas + 1):
        a, z = i/n*2*math.pi, -L/2 + .001 + i/n*passo
        for rr, dz in ((D/2*.94, 0), (D/2*1.07, passo/2), (D/2*.94, passo)): vs.append((rr*math.cos(a), rr*math.sin(a), z + dz))
        if i: k = 3*i; fs += [(k-3, k, k+1, k-2), (k-2, k+1, k+2, k-1)]
    malha("rosca", vs, fs, mat)
def anel(ri, re, h, mat, lados=128): torno([(ri, -h/2), (re - .0008, -h/2), (re, -h/2 + .0008), (re, h/2 - .0008), (re - .0008, h/2), (ri, h/2), (ri, -h/2)], mat, lados=lados)
def cavaco(voltas, r0, r1, larg):
    """Fita de plaina, enrolada e levemente cônica."""
    MA = madeira("fita", (.60, .34, .13), (.36, .17, .058), .0040, (.05, -.10)); n, vs, fs = 260, [], []
    for i in range(n + 1):
        q = i/n; a = q*voltas*2*math.pi; r = r0 + (r1 - r0)*q; lg = larg*(1 - .55*max(0, q - .82)/.18)*(.55 + .45*min(1, q/.12)); d = .012*q + .0006*math.sin(a*1.7)
        for j in range(9): u = j/8 - .5; rr = r + .0004*math.sin(i*.21 + j) + .0016*u*u; vs.append((rr*math.cos(a), rr*math.sin(a), u*lg + d))
        if i: k = 9*i; fs += [(k - 9 + j, k + j, k + j + 1, k - 8 + j) for j in range(8)]
    o = malha("fita", vs, fs, MA); s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .0007
def cubinho(semente, lado):
    """Caco de vidro temperado: ele quebra em cubinhos, não em lâminas."""
    random.seed(semente); V = vidro("caco", (.40, .88, .72), 9., .02); b = V.node_tree.nodes["Principled BSDF"]; b.inputs["Transmission Weight"].default_value = .82; b.inputs["Base Color"].default_value = (.45, .92, .76, 1); b.inputs["Emission Color"].default_value = (.20, .85, .62, 1); b.inputs["Emission Strength"].default_value = .10; bpy.ops.mesh.primitive_cube_add(size=lado); o = bpy.context.object
    for v in o.data.vertices: v.co += Vector([random.uniform(-.2, .2)*lado for _ in range(3)])
    fim(o, V, lado*.05, 4)
def gota(r):
    torno([(0, -r)] + [(r*math.sin(a)*(1 if a < 1.6 else (1 - (a - 1.6)/1.54)**.55), -r*math.cos(a)*(1 if a < 1.6 else 1 + .75*((a - 1.6)/1.54)**2)) for a in [i/40*3.14 for i in range(1, 40)]] + [(0, r*1.78)], vidro("agua", dens=0, ior=1.33), lados=96)
def chave_solta():
    L = LATAO(); caixa((0, 0, -.022), (.0088, .0024, .046), L, .0005); torno([(.0050, -.0013), (.0150, -.0013), (.0158, 0), (.0150, .0013), (.0050, .0013), (.0050, -.0013)], L, (0, 0, .016), (0, 1, 0), 96)
    for i in range(5): caixa((.0050, 0, -.020 - i*.0048), (.0030, .0022, .0026 + .001*(i % 2)), L, .0004)
def retalho(): perfil(.10, .068, .0055, .0085, .008, .020, ACO, "z", (0, 0, -.010))
def ripa(): tabua((0, 0, 0), (1, 0, 0), (0, 0, 1), (.085, .049, .022), CUMARU(), .0025)
def dobradica():
    I = INOX(); caixa((-.022, 0, 0), (.036, .0025, .075), I, .0008); caixa((.022, 0, 0), (.036, .0025, .075), I, .0008); cil((0, 0, 0), .0058, .078, I, (0, 0, 1), 64, .0008)
    for x in (-.026, .026):
        for z in (-.025, 0, .025): cil((x, -.0014, z), .0036, .0008, liso("furo", (.02, .02, .02), .6), (0, -1, 0), 32, 0)
def puxador(): torno([(0, -.014), (.0065, -.014), (.0062, 0), (.0135, .006), (.0165, .013), (.0155, .019), (0, .0215)], LATAO())
def cavilha():
    n = 18; f = [(.0062*(1 - .09*(i % 2))*math.cos(i/n*math.pi), .0062*(1 - .09*(i % 2))*math.sin(i/n*math.pi)) for i in range(2*n)]
    o = malha("cavilha", [(x, y, z) for z in (-.019, .019) for x, y in f], [tuple(range(2*n))[::-1], tuple(range(2*n, 4*n))] + [(i, (i + 1) % (2*n), 2*n + (i + 1) % (2*n), 2*n + i) for i in range(2*n)], CARVALHO(), .0008)
def amostra(): tabua((0, 0, 0), (1, 0, 0), (0, 1, 0), (.070, .050, .010), NOGUEIRA(), .0016)
def rotula(): I = INOX(); cil((0, 0, 0), .0175, .012, I, (0, 0, 1), 96, .002); cil((0, 0, -.018), .0075, .028, I, (0, 0, 1), 64, .001); cil((0, 0, .0062), .0055, .001, liso("furo", (.02, .02, .02), .6), (0, 0, 1), 6, 0)
SOLTAS = dict(
    metal=[(lambda: parafuso(ZN), (.35, .95, .2), .105), (lambda: cil((0, 0, 0), .0173, .016, ZN, (0, 0, 1), 6, .0014) and cil((0, 0, 0), .0102, .0166, liso("furo", (.02, .02, .022), .5), (0, 0, 1), 64, 0), (.9, .4, .2), .055), (lambda: anel(.0105, .019, .0034, ZN), (.8, .7, 0), .055), (retalho, (1.0, .35, .5), .150)],
    portao=[(chave_solta, (-.75, .7, .3), .085), (lambda: parafuso(INOX(), .010, .046), (.4, -1.0, .2), .066), (dobradica, (-.7, .3, -.5), .115), (ripa, (.4, .5, .35), .125)],
    moveis=[(puxador, (.9, .5, 0), .055), (cavilha, (.9, .9, 0), .055), (amostra, (.8, .4, .5), .100), (lambda: cavaco(2.1, .008, .017, .018), (1.0, .4, .3), .060)],
    vidro=[(lambda: gota(.010), (.25, .3, 0), .046), (lambda: cubinho(3, .020), (.6, .5, .4), .046), (rotula, (.9, .5, 0), .062), (lambda: cubinho(11, .017), (.2, .9, .7), .042)],
    madeira=[(lambda: cavaco(2.6, .010, .024, .026), (1.1, .5, .2), .085), (cavilha, (.9, .9, 0), .055), (lambda: tabua((0, 0, 0), (1, 0, 0), (0, 1, 0), (.070, .050, .010), CARVALHO(), .0022), (.8, .4, .5), .100), (lambda: cavaco(3.2, .006, .016, .014), (1.3, -.4, .6), .058)])

if __name__ == "__main__":
    if TS[0] == "soltas":
        for i, (monta, giro, larg) in enumerate(SOLTAS[PECA]):
            e = grupo(monta); e.rotation_euler = giro; camera(larg*1.25, (0, 0, 0), 20, 1.6); cam.data.dof.use_dof = False; girar(0)
            renderizar(os.path.join(SAIDA, f"solta-{PECA}-{i}.png"), int(TAM), int(AM), -.75); [bpy.data.objects.remove(o) for o in [*e.children, e]]
        sys.exit()
    base(); anima, k = dict(metal=metal, portao=portao, moveis=moveis, vidro=peca_vidro, madeira=peca_madeira)[PECA](); giro, arco = k.pop("giro"), k.pop("arco"); camera(**k)
    if TS[0] == "laco":  # movimento contínuo depois que a peça para: 24 quadros que emendam
        for f in range(24): anima(1, f/24); girar(giro); renderizar(os.path.join(SAIDA, f"laco-{PECA}-{f:02}.png"), int(TAM), int(AM))
        sys.exit()
    if TS[0] == "sequencia": TS = [i/32 for i in range(33)]
    for t in map(float, TS):
        anima(t); girar(giro - arco*(1 - suave(t))); renderizar(os.path.join(SAIDA, f"{PECA}-{round(t*1000):04}.png"), int(TAM), int(AM))
