// Galpão que gira e aproxima até a solda.
// Giro: um vídeo de meia volta (o galpão é igual do outro lado). Zoom: 7 fotos, cada uma 1,6x mais perto,
// empilhadas em volta do mesmo ponto; o navegador só aumenta a pilha, então o movimento fica liso.
const RAZAO = 1.6;
const NIVEIS = 6;
const QUADROS = 240;
const FPS = 24;
const VOLTA = QUADROS / FPS; // segundos de meia volta

const cena = document.querySelector('.cena');
const lente = cena.querySelector('.lente');
const video = cena.querySelector('video');
const perto = [...cena.querySelectorAll('.perto')];
const longe = cena.querySelector('.lente img');
const palavra = document.querySelector('.palavras');
const ficha = document.querySelector('.fichas');
const detalhe = document.querySelector('.detalhe');
const dica = document.querySelector('.dica');
const pausa = document.querySelector('[data-pausa]');
const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;

let zoom = 0; // o que está na tela, de 0 (obra inteira) a 6 (solda)
let alvo = 0; // para onde a pessoa pediu
let tempo = 0; // posição no giro, em segundos
let girando = !calmo;
let pronto = false; // o vídeo já pode aparecer
let laco = 0;

const limitar = (n, a, b) => Math.min(b, Math.max(a, n));
const volta = (t) => ((t % VOLTA) + VOLTA) % VOLTA;

// ---------- só baixa o que vai aparecer ----------
function baixarFotos(ate) {
  perto.slice(0, ate).forEach((img) => {
    if (!img.dataset.srcset) return;
    img.srcset = img.dataset.srcset;
    delete img.dataset.srcset;
  });
}
async function baixarVideo() {
  if (video.src || navigator.connection?.saveData) return;
  // Baixa o arquivo inteiro antes: o Cloudflare não entrega vídeo em partes, e o Safari exige isso para tocar direto.
  const r = await fetch(innerWidth < 821 ? '/video/galpao-800.mp4' : '/video/galpao-1280.mp4');
  if (!r.ok) return;
  video.src = URL.createObjectURL(new Blob([await r.arrayBuffer()], { type: 'video/mp4' }));
  video.loop = true;
  video.addEventListener('canplaythrough', () => {
    pronto = true;
    if (girando) video.play().catch(parar);
    acordar();
  }, { once: true });
  video.load();
}
// O vídeo espera a página terminar de carregar e a cena estar na tela.
new IntersectionObserver(([e], obs) => {
  if (!e.isIntersecting) return;
  obs.disconnect();
  const ir = () => setTimeout(() => baixarVideo().catch(() => {}), 300);
  if (document.readyState === 'complete') ir(); else addEventListener('load', ir, { once: true });
}).observe(cena);

// ---------- desenho ----------
function desenhar() {
  laco = 0;
  if (girando && !video.paused) tempo = video.currentTime;

  // Para aproximar, o galpão antes volta para o ângulo das fotos, pelo lado mais curto.
  const falta = tempo > VOLTA / 2 ? VOLTA - tempo : -tempo;
  const alinhado = Math.abs(falta) < 0.03;
  if (alvo > 0 && !alinhado) {
    tempo = volta(tempo + Math.sign(falta) * Math.min(Math.abs(falta), Math.max(0.05, Math.abs(falta) * 0.14)));
  } else {
    if (alvo > 0) tempo = 0;
    const d = alvo - zoom;
    zoom = Math.abs(d) < 0.002 ? alvo : zoom + d * (calmo ? 1 : 0.13);
  }
  if (video.paused && pronto && !video.seeking && Math.abs(video.currentTime - tempo) > 0.02) video.currentTime = tempo;

  const f = zoom / NIVEIS;
  lente.style.transform = `translate(${(f * centroX).toFixed(2)}px, ${(f * centroY).toFixed(2)}px)`;
  // Cada foto tem a própria escala, perto de 1 quando está em uso: por isso não borra.
  [longe, ...perto].forEach((img, i) => {
    img.style.transform = `scale(${(RAZAO ** (zoom - i)).toFixed(4)})`;
    img.style.visibility = zoom - i > 3.2 ? 'hidden' : 'visible';
  });
  // Ou o vídeo ou a foto: os dois juntos deixam um fantasma nas bordas.
  const emVideo = pronto && zoom < 0.02 && !(alvo > 0 && alinhado);
  video.style.opacity = emVideo ? 1 : 0;
  longe.style.opacity = emVideo ? 0 : 1;
  perto.forEach((img, i) => { img.style.opacity = img.complete && img.naturalWidth ? limitar((zoom - i) * 2.5, 0, 1) : 0; });
  palavra.style.opacity = limitar(1 - zoom * 0.9, 0, 1);
  ficha.classList.toggle('some', zoom > 0.8);
  detalhe.hidden = zoom < NIVEIS - 1.2;

  if (alvo !== zoom || (alvo > 0 && !alinhado) || (girando && zoom === 0) || (pronto && video.paused && Math.abs(video.currentTime - tempo) > 0.02)) acordar();
}
function acordar() { if (!laco) laco = requestAnimationFrame(desenhar); }

// Na vista geral o galpão fica de lado, para dar lugar ao texto; no fim do zoom o nó vai para o meio da tela.
let centroX = 0;
let centroY = 0;
function medir() {
  centroX = cena.clientWidth / 2 - lente.offsetLeft;
  centroY = cena.clientHeight * 0.5 - lente.offsetTop;
  acordar();
}

// ---------- o que a pessoa faz ----------
function parar() {
  girando = false;
  if (!video.paused) { tempo = video.currentTime; video.pause(); }
  pausa.setAttribute('aria-label', 'Girar');
  pausa.querySelector('path').setAttribute('d', 'M9 6l9 6l-9 6Z');
}
function girar() {
  girando = true;
  alvo = 0;
  video.currentTime = tempo;
  video.play().catch(() => {});
  pausa.setAttribute('aria-label', 'Parar o giro');
  pausa.querySelector('path').setAttribute('d', 'M9 6v12M15 6v12');
  acordar();
}
function aproximar(n) {
  parar();
  dica.classList.add('some');
  alvo = limitar(n, 0, NIVEIS);
  baixarFotos(alvo > 0 ? NIVEIS : 0);
  acordar();
}
function rodar(s) {
  if (alvo > 0 || zoom > 0.02) return;
  parar();
  dica.classList.add('some');
  tempo = volta(tempo + s);
  acordar();
}

cena.addEventListener('wheel', (e) => {
  e.preventDefault();
  aproximar(alvo - limitar(e.deltaY, -120, 120) / 140);
}, { passive: false });
cena.addEventListener('dblclick', () => aproximar(alvo > NIVEIS / 2 ? 0 : NIVEIS));
cena.addEventListener('keydown', (e) => {
  const acao = { '+': () => aproximar(alvo + 1), '=': () => aproximar(alvo + 1), '-': () => aproximar(alvo - 1),
    ArrowUp: () => aproximar(alvo + 1), ArrowDown: () => aproximar(alvo - 1), ArrowLeft: () => rodar(-0.4), ArrowRight: () => rodar(0.4) }[e.key];
  if (acao) { e.preventDefault(); acao(); }
});
document.querySelectorAll('[data-zoom]').forEach((b) => b.addEventListener('click', () => aproximar(Math.round(alvo) + 2 * Number(b.dataset.zoom))));
pausa.addEventListener('click', () => (girando ? parar() : girar()));

// Um dedo ou o mouse: para o lado gira, para cima ou para baixo aproxima. Dois dedos: pinça.
const dedos = new Map();
let eixo = '';
let pinca = 0;
const distancia = () => { const [a, b] = [...dedos.values()]; return Math.hypot(a.x - b.x, a.y - b.y); };
cena.addEventListener('pointerdown', (e) => {
  cena.setPointerCapture(e.pointerId);
  dedos.set(e.pointerId, { x: e.clientX, y: e.clientY });
  eixo = '';
  if (dedos.size === 2) pinca = distancia();
});
cena.addEventListener('pointermove', (e) => {
  const d = dedos.get(e.pointerId);
  if (!d) return;
  const dx = e.clientX - d.x;
  const dy = e.clientY - d.y;
  if (dedos.size === 2) {
    Object.assign(d, { x: e.clientX, y: e.clientY });
    const nova = distancia();
    aproximar(alvo + Math.log(nova / pinca) / Math.log(RAZAO));
    pinca = nova;
    return;
  }
  if (!eixo) {
    if (Math.hypot(dx, dy) < 6) return;
    eixo = Math.abs(dx) > Math.abs(dy) ? 'lado' : 'cima';
  }
  Object.assign(d, { x: e.clientX, y: e.clientY });
  if (eixo === 'lado') rodar((dx / cena.clientWidth) * VOLTA * 0.9);
  else aproximar(alvo - (dy / cena.clientHeight) * 9);
});
for (const t of ['pointerup', 'pointercancel']) cena.addEventListener(t, (e) => { dedos.delete(e.pointerId); eixo = ''; });

if (calmo) parar();
addEventListener('resize', medir);
medir();
