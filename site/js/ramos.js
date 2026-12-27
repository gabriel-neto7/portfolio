// Cartão das demonstrações. Cada peça tem 33 quadros prontos: 0 é a pose de espera, 32 é a peça montada, de frente.
// O quadro sai do lugar da peça na bandeja, então clicar, arrastar e usar as setas passam pela mesma conta.
const caixa = document.querySelector('.ramos');
const pecas = [...caixa.querySelectorAll('.peca')];
const grupos = ['.fundo', '.palavra', '.soltas', '.ficha > div', '.itens ul'].map((s) => [...caixa.querySelectorAll(s)]);
const conta = caixa.querySelector('.conta');
const N = pecas.length, QUADROS = 33, PASTA = caixa.dataset.pasta;
const calmo = matchMedia('(prefers-reduced-motion: reduce)');
const quadros = pecas.map(() => []);
let giro = 0, alvo = 0, atual = -1, laco = 0;
let abertura = 0; // só na chegada: a peça da frente vai de 0 a 1 e se monta

const resto = (n) => ((n % N) + N) % N;
const longe = (i, g) => resto(i - g + N / 2) - N / 2; // distância até a frente, de -2,5 a 2,5

function desenhar(i, q) {
  let img = quadros[i][q];
  // Quadro que ainda não chegou: usa o mais próximo que já existe.
  for (let d = 1; !img && d < QUADROS; d++) img = quadros[i][q - d] || quadros[i][q + d];
  const tela = pecas[i].firstElementChild;
  if (!img || tela.quadro === img) return;
  tela.quadro = img;
  const c = tela.getContext('2d');
  c.clearRect(0, 0, tela.width, tela.height);
  c.drawImage(img, 0, 0, tela.width, tela.height);
}

function posicionar() {
  const L = caixa.clientWidth, cel = L <= 760, rx = L * (cel ? 0.36 : 0.375), ry = cel ? 165 : 160;
  pecas.forEach((p, i) => {
    const d = longe(i, giro), a = (d * 2 * Math.PI) / N, f = (Math.cos(a) + 1) / 2;
    p.style.transform = `translate(${Math.sin(a) * rx * (cel ? 1.25 - f * 0.25 : 1)}px, ${-(1 - f) * ry}px) scale(${0.13 + 0.87 * f ** 2.1})`;
    p.style.zIndex = 5 + Math.round(f * 20);
    desenhar(i, Math.round(Math.max(0, 1 - Math.abs(d)) * abertura * (QUADROS - 1)));
    p.classList.toggle('parada', Math.abs(d) < 0.004 && abertura === 1 && p.dataset.nitida === '1');
    p.classList.toggle('lado', Math.abs(Math.abs(d) - 1) < 0.05);
  });
  caixa.classList.toggle('girando', Math.abs(giro - Math.round(giro)) > 0.03);
  marcar(resto(Math.round(giro)));
}

function marcar(n) {
  if (n === atual) return;
  atual = n;
  caixa.dataset.ramo = pecas[n].dataset.ramo;
  for (const g of grupos) g.forEach((e, i) => e.classList.toggle('on', i === n));
  pecas.forEach((p, i) => { p.classList.toggle('on', i === n); p.setAttribute('aria-pressed', i === n); });
  conta.textContent = `${n + 1} ${caixa.dataset.de} ${N}`;
  [n, resto(n + 1), resto(n - 1)].reduce((antes, i) => antes.then(() => carregar(i)), Promise.resolve());
}

function animar(destino, tempo = 1150) {
  alvo = destino;
  cancelAnimationFrame(laco);
  if (calmo.matches) { giro = destino; posicionar(); return; }
  const de = giro, t0 = performance.now();
  const passo = (t) => {
    const x = Math.min(1, Math.max(0, (t - t0) / tempo));
    giro = de + (destino - de) * (x < 0.5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2);
    if (x === 1) giro = destino;
    posicionar();
    if (x < 1) laco = requestAnimationFrame(passo);
  };
  laco = requestAnimationFrame(passo);
}
const irPara = (i) => animar(Math.round(alvo + longe(i, alvo)));

const baixar = (url) => { const i = new Image(); i.src = url; return i.decode().then(() => i); };
const endereco = (i, q) => `${PASTA}${pecas[i].dataset.ramo}-${String(q).padStart(2, '0')}.webp`;
const pedidos = [];
// Primeiro de 4 em 4, para já dar movimento; depois completa. A foto nítida entra quando a peça para.
function carregar(i) {
  return (pedidos[i] ??= (async () => {
    const p = pecas[i], nitida = p.querySelector('img');
    nitida.src = nitida.dataset.src;
    nitida.decode().then(() => { p.dataset.nitida = '1'; posicionar(); }).catch(() => {});
    if (calmo.matches) return;
    for (const resta of [0, 2, 1, 3]) {
      await Promise.all([...Array(QUADROS).keys()].filter((q) => q % 4 === resta && !quadros[i][q])
        .map((q) => baixar(endereco(i, q)).then((img) => { quadros[i][q] = img; }).catch(() => {})));
      posicionar();
    }
    vida(i);
  })());
}

// data-vivo="esquerda,topo,largura,altura em %,quadros por segundo": 24 quadros que emendam, só com a peça parada e à vista.
async function vida(i) {
  const p = pecas[i], tela = p.querySelector('.vivo');
  if (!tela) return;
  const [x, y, l, a, qps] = tela.dataset.vivo.split(',').map(Number);
  Object.assign(tela.style, { left: `${x}%`, top: `${y}%`, width: `${l}%`, height: `${a}%` });
  const fotos = await Promise.all([...Array(24).keys()].map((q) => baixar(`${PASTA}${p.dataset.ramo}-laco-${String(q).padStart(2, '0')}.webp`))).catch(() => null);
  if (!fotos) return;
  tela.width = fotos[0].naturalWidth; tela.height = fotos[0].naturalHeight;
  const c = tela.getContext('2d');
  let antes = -1;
  (function quadro(t) {
    const q = Math.floor((t / 1000) * qps) % 24;
    if (q !== antes && p.classList.contains('parada') && !caixa.classList.contains('longe')) {
      antes = q;
      c.clearRect(0, 0, tela.width, tela.height);
      c.drawImage(fotos[q], 0, 0);
      tela.classList.add('pronto');
    }
    requestAnimationFrame(quadro);
  })(performance.now());
}

let toque = null, arrastou = false;
caixa.addEventListener('dragstart', (e) => e.preventDefault()); // sem isto o navegador arrasta a foto, e não a bandeja
caixa.addEventListener('pointerdown', (e) => {
  if (e.button || e.target.closest('a, .passos')) return;
  toque = { x: e.clientX, giro, id: e.pointerId }; arrastou = false;
});
addEventListener('pointermove', (e) => {
  if (toque && e.pointerId === toque.id) {
    const dx = e.clientX - toque.x;
    if (!arrastou && Math.abs(dx) > 6) { arrastou = true; cancelAnimationFrame(laco); toque.giro = giro; toque.x = e.clientX; caixa.classList.add('puxando'); caixa.setPointerCapture(e.pointerId); return; }
    if (arrastou && !calmo.matches) { giro = toque.giro - dx / (caixa.clientWidth * (caixa.clientWidth <= 760 ? 0.55 : 0.36)); posicionar(); }
  }
  if (e.pointerType === 'mouse' && !calmo.matches) {
    const r = caixa.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight) return;
    caixa.style.setProperty('--mx', ((e.clientX - r.left) / r.width - 0.5).toFixed(3));
    caixa.style.setProperty('--my', ((e.clientY - r.top) / r.height - 0.5).toFixed(3));
  }
});
function soltar(e) {
  if (!toque || e.pointerId !== toque.id) return;
  const dx = e.clientX - toque.x, de = toque.giro;
  toque = null; caixa.classList.remove('puxando');
  if (!arrastou) return;
  setTimeout(() => { arrastou = false; }); // o clique que vem junto com o fim do arraste não conta
  // Um puxão curto já troca de peça; se o navegador assumiu a rolagem, volta para a mais próxima.
  const perto = Math.round(e.type === 'pointerup' && Math.abs(dx) > 40 ? giro + (giro - de > 0 ? 0.35 : -0.35) : giro);
  animar(calmo.matches && Math.abs(dx) > 40 ? alvo - Math.sign(dx) : perto, 650);
}
addEventListener('pointerup', soltar);
addEventListener('pointercancel', soltar);

// O desenho da peça da frente continua na frente: tocar nele não troca para uma peça escondida atrás.
function noDesenhoDaFrente(e) {
  const tela = pecas[atual].firstElementChild, r = tela.getBoundingClientRect();
  const x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
  if (!e.detail || x < 0 || y < 0 || x >= 1 || y >= 1) return false; // clique do teclado, ou fora da peça
  return tela.getContext('2d').getImageData(x * tela.width, y * tela.height, 1, 1).data[3] > 60;
}
pecas.forEach((p, i) => p.addEventListener('click', (e) => { if (!arrastou && !noDesenhoDaFrente(e)) irPara(i); }));
caixa.querySelectorAll('[data-anda]').forEach((b) => b.addEventListener('click', () => animar(Math.round(alvo) + Number(b.dataset.anda))));
caixa.addEventListener('keydown', (e) => {
  const lado = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
  if (lado) { e.preventDefault(); animar(Math.round(alvo) + lado); }
});
addEventListener('resize', posicionar);

// Nada baixa antes de o cartão chegar perto da tela. Na primeira vez, a peça da frente se monta.
new IntersectionObserver(([e], obs) => {
  if (!e.isIntersecting) return;
  obs.disconnect();
  Promise.all(pecas.map((p, i) => baixar(endereco(i, 0)).then((img) => { quadros[i][0] = img; }).catch(() => {}))).then(posicionar);
  posicionar();
  carregar(0).then(() => {
    if (calmo.matches) { abertura = 1; posicionar(); return; }
    const t0 = performance.now();
    (function abrir(agora) {
      abertura = Math.min(1, Math.max(0, (agora - t0) / 1500));
      posicionar();
      if (abertura < 1) requestAnimationFrame(abrir);
    })(t0);
  });
}, { rootMargin: '600px' }).observe(caixa);
new IntersectionObserver(([e]) => caixa.classList.toggle('longe', !e.isIntersecting)).observe(caixa);
