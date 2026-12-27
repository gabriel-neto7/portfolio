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

def peca_vidro():
    VI, IN, PR = vidro("vidro", (.40, .88, .72), 3.2), INOX(), liso("borracha", (.02, .02, .02), .6); AG = vidro("agua", dens=0, ior=1.33)
    BORDA = vidro("borda", dens=0, aspero=.18); b = BORDA.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.32, .86, .68, 1); b.inputs["Transmission Weight"].default_value = .55
    b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (.20, .85, .62, 1), .22  # a borda do vidro grosso acende com a luz que corre por dentro dele
    T, G, E, zc = .205, .012, .015, .245
    torno([(.046, 0), (.046, .010), (.043, .013), (.0145, .013), (.0135, .016)], IN, (0, .085, 0)); cil((0, .085, .128), .0135, .232, IN, (0, 0, 1), 64, .001)
    def aranha():
        cil((0, .072, zc), .0210, .052, IN, (0, 1, 0), 96, .003); cil((0, .085, zc), .0195, .046, IN, (0, 0, 1), 96, .002)
        for sx in (-1, 1):
            for sz in (-1, 1):
                p = Vector((sx*.058, 0, zc + sz*.058)); tubo([(sx*.010, .072, zc + sz*.010), (sx*.030, .070, zc + sz*.030), (sx*.050, .060, zc + sz*.050), (p.x, .046, p.z), (p.x, .030, p.z)], .0085, IN)
                cil((p.x, .018, p.z), .0175, .012, IN, (0, 1, 0), 96, .002); cil((p.x, .0095, p.z), .0165, .003, PR, (0, 1, 0), 64, .0004)
    aranha(); qs = []; softbox((-1.23, -.71, -.46), .30, 1.1, 22, alvo=(0, 0, .2))  # risco de luz que corre no vidro quando ele gira
    for sx in (-1, 1):
        for sz in (-1, 1):
            c = Vector((sx*(T/2 + G/2), 0, zc + sz*(T/2 + G/2))); p = Vector((sx*.058, 0, zc + sz*.058))
            def m():
                caixa(c, (T, E, T), VI, .0014); o = C.collection.objects[-1]; o.data.materials.append(BORDA)
                for q in o.data.polygons: q.material_index = 0 if abs(q.normal.y) > .5 else 1
                cil((p.x, -.0110, p.z), .0165, .006, IN, (0, 1, 0), 96, .0022); cil((p.x, -.0142, p.z), .0050, .0012, PR, (0, 1, 0), 6, 0)
                random.seed(int(50 + sx*3 + sz)); feitos = [(p.x, p.z, .022)]
                for _ in range(260):
                    r = .0011 + .0062*random.random()**4; x, z = c.x + random.uniform(-.47, .47)*T, c.z + random.uniform(-.47, .47)*T
                    if any((x - a)**2 + (z - b)**2 < (r + d + .0006)**2 for a, b, d in feitos): continue
                    feitos.append((x, z, r)); bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=24, ring_count=14, location=(x, -E/2 - r*.08, z)); o = bpy.context.object
                    o.scale = (random.uniform(.9, 1.05), .52, random.uniform(.95, 1.25)); fim(o, AG)
            qs.append((grupo(m, c), c, sx, sz))
    def anima(t):
        k = pulso(t)
        for e, c, sx, sz in qs: e.location = c + Vector((sx*.045, -.05, sz*.045))*k; e.rotation_euler = (sz*.35*k, 0, -sx*.45*k)
    return anima, dict(giro=-30, arco=36, largura=.72, alvo=(0, 0, .20))

def peca_madeira():
    TO = madeira("tora", (.30, .108, .032), (.125, .038, .011), .0046, (.012, .008), (.122, (.50, .30, .125), (.30, .155, .060)), False, .58, .035)
    s = No("casca"); s.pos = s.local; g, m = s.ruido(38, 12, .75, .4, (.22, 1, 1)), s.ruido(160, 8, .75, 0, (.4, 1, 1))
    cor = s.mix(s.rampa(g, (.36, 0.), (.64, 1.)), (.022, .014, .010), (.105, .066, .042)); cor = s.mix(s.rampa(s.ruido(15, 6), (.55, 0.), (.75, .35)), cor, (.13, .12, .10))
    s.relevo(g, .9, .006); s.relevo(m, .6, .0018); s.p.inputs["Specular IOR Level"].default_value = .05; CAS = s.liga(cor=cor, aspero=.92, metal=0.)
    COMP, R0 = .34, .150
    def raio(a, x):
        q = Vector((x*2.2, math.cos(a)*1.4, math.sin(a)*1.4)); b = Vector((x*16, math.cos(a)*9, math.sin(a)*9))
        return R0*(1 + .055*math.cos(2*a + .6) + .09*noise.noise(q) + .012*x/COMP) + .0050*(1 - abs(noise.noise(b))*2.4) + .0022*noise.noise(b*2.7)
    def lado(z, x, sy):
        y = R0
        for _ in range(7):
            r = raio(math.atan2(z, sy*y), x); y = math.sqrt(max(1e-7, r*r - z*z))
        return sy*y
    cortes = [-.118, -.078, -.040, -.004, .032, .070, .112]; pr = []
    for i, (a, b) in enumerate(zip(cortes, cortes[1:])):
        b -= .003
        def m():
            nx, nz = 190, 16; vs, fs, mats = [], [], []; anel = 2*(nz + 1)
            for ix in range(nx + 1):
                x = -COMP/2 + COMP*ix/nx
                for j in range(nz + 1): z = a + (b - a)*j/nz; vs.append((x, lado(z, x, 1), z))
                for j in range(nz + 1): z = b - (b - a)*j/nz; vs.append((x, lado(z, x, -1), z))
                if ix:
                    k = ix*anel
                    for j in range(anel): fs.append((k - anel + j, k - anel + (j + 1) % anel, k + (j + 1) % anel, k + j)); mats.append(0 if j in (nz, anel - 1) else 1)
            fs += [tuple(range(anel))[::-1], tuple(range(nx*anel, (nx + 1)*anel))]; mats += [0, 0]
            o = malha("prancha", vs, fs, TO); o.data.materials.append(CAS)
            for f, q in zip(o.data.polygons, mats): f.material_index = q; f.use_smooth = q == 1
            e = o.modifiers.new("e", "EDGE_SPLIT"); e.split_angle = .9
        pr.append(grupo(m))
    z0 = .124
    def anima(t):
        k = suave(min(1, max(0, (t - .25)/.75)))
        for i, p in enumerate(pr): p.location.z = z0 + i*.0265*k; p.rotation_euler.z = math.radians((i - 1.2)*8.5)*k
    return anima, dict(giro=58, arco=54, largura=.72, alvo=(0, 0, .165))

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
def bolacha():
    global madeira
    a = peca_madeira; T = madeira("tora", (.30, .108, .032), (.125, .038, .011), .0046, (.002, .001), (.034, (.50, .30, .125), (.30, .155, .060)), False, .58, .012)
    CA = liso("casca", (.05, .032, .02), .95, 0., 1.5); n = 220; vs, fs = [], []
    R = lambda i: .046*(1 + .05*math.cos(2*i/n*2*math.pi)) + .0024*noise.noise(Vector((math.cos(i/n*2*math.pi)*6, math.sin(i/n*2*math.pi)*6, 3)))
    for x in (-.007, .007): vs += [(x, R(i)*math.cos(i/n*2*math.pi), R(i)*math.sin(i/n*2*math.pi)) for i in range(n)]
    fs = [tuple(range(n))[::-1], tuple(range(n, 2*n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = malha("bolacha", vs, fs, T); o.data.materials.append(CA)
    for k, f in enumerate(o.data.polygons): f.material_index = int(k > 1); f.use_smooth = k > 1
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
    madeira=[(lambda: cavaco(2.6, .010, .024, .026), (1.1, .5, .2), .085), (bolacha, (0, .35, .75), .125), (lambda: cavaco(1.4, .012, .020, .016), (.5, 1.0, .1), .068), (lambda: cavaco(3.2, .006, .016, .014), (1.3, -.4, .6), .058)])

if __name__ == "__main__":
    if TS[0] == "soltas":
        for i, (monta, giro, larg) in enumerate(SOLTAS[PECA]):
            e = grupo(monta); e.rotation_euler = giro; camera(larg*1.25, (0, 0, 0), 20, 1.6); cam.data.dof.use_dof = False; girar(0)
            renderizar(os.path.join(SAIDA, f"solta-{PECA}-{i}.png"), int(TAM), int(AM), -.75); [bpy.data.objects.remove(o) for o in [*e.children, e]]
        sys.exit()
    base(); anima, k = dict(metal=metal, portao=portao, moveis=moveis, vidro=peca_vidro, madeira=peca_madeira)[PECA](); giro, arco = k.pop("giro"), k.pop("arco"); camera(**k)
    if TS[0] == "sequencia": TS = [i/32 for i in range(33)]
    for t in map(float, TS):
        anima(t); girar(giro - arco*(1 - suave(t))); renderizar(os.path.join(SAIDA, f"{PECA}-{round(t*1000):04}.png"), int(TAM), int(AM))
