// Galpão que gira e aproxima até a solda.
// Giro: um vídeo de meia volta a 60 quadros por segundo (o galpão é igual do outro lado).
// Zoom: em 10 ângulos do giro existe um conjunto de 6 fotos, cada uma 1,6x mais perto, empilhadas em volta do mesmo ponto.
// Ao aproximar, o galpão continua girando até o próximo desses ângulos e a câmera já vai chegando.
const RAZAO = 1.6;
const NIVEIS = 6;
const VELOCIDADE = 4; // zoom: no máximo 4 níveis por segundo
const VOLTA = 10; // segundos de meia volta; o arquivo tem um pouco mais, para emendar sem tranco
// [quadro do giro, ponto fixo do zoom em % da imagem]; tools/galpao.py imprime estes números
const ANGULOS = [[0, 4.6663, 36.4431], [55, 9.8274, 41.3751], [122, 90.2553, 41.3216], [177, 95.3684, 36.385], [232, 96.3383, 31.2997],
  [287, 93.5322, 26.5106], [342, 86.8515, 56.6485], [435, 13.0642, 56.703], [488, 6.5812, 26.398], [545, 3.6506, 31.3568]];
const NA_BASE = [6, 7]; // nestes dois ângulos o zoom vai para a base do pilar

const EN = document.documentElement.lang === 'en';
const $ = (s) => document.querySelector(s);
const cena = $('.cena');
const lente = $('.lente');
const parada = $('.lente img');
const perto = [...document.querySelectorAll('.perto')];
const palavra = $('.palavra');
const ficha = $('.ficha');
const detalhe = $('.detalhe');
const dica = $('.dica');
const pausa = $('[data-pausa]');
const sair = $('[data-sair]');
let [vivo, reserva] = document.querySelectorAll('.lente video');
vivo.id = 'giro-a';
reserva.id = 'giro-b';
const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;

let zoom = 0; // o que está na tela: 0 é a obra inteira, 6 é a solda
let alvo = 0; // o que a pessoa pediu
let ritmoZoom = 0; // níveis por segundo
let tempo = 0; // posição no giro, em segundos
let destino = 0; // para onde o arraste levou o giro
let angulo = -1; // conjunto de fotos em uso
let caminho = 0; // quanto faltava girar quando o zoom começou
let alinhado = false;
let entrada = 0; // 0 a 1: aparecimento da primeira foto depois de alinhar
let querGirar = !calmo;
let voltaAGirar = 0; // hora de retomar o giro depois de um arraste
let pronto = false;
let laco = 0;
let pintado = '';
let antes = 0;
let centro = [0, 0];

const limitar = (n, a, b) => Math.min(b, Math.max(a, n));
const volta = (t) => ((t % VOLTA) + VOLTA) % VOLTA;
const carregada = (img) => img.pronta === true;

// ---------- só baixa o que vai aparecer ----------
async function baixarVideo() {
  if (pronto || navigator.connection?.saveData) return;
  // Baixa o arquivo inteiro antes: o Cloudflare não entrega vídeo em partes, e o Safari exige isso para tocar direto.
  const r = await fetch(innerWidth < 821 ? '/video/galpao-1280.mp4' : '/video/galpao-1600.mp4');
  if (!r.ok) return;
  const url = URL.createObjectURL(await r.blob());
  const abrir = (v) => new Promise((ok) => {
    v.addEventListener('canplaythrough', ok, { once: true });
    v.src = url;
    v.load();
  });
  await abrir(vivo);
  pronto = true;
  acordar();
  setTimeout(() => abrir(reserva), 4000); // só é preciso no fim da primeira meia volta
}
// O vídeo espera a página carregar, a foto parada aparecer e a cena estar na tela. Assim não disputa a internet com a foto.
new IntersectionObserver(([e], obs) => {
  if (!e.isIntersecting) return;
  obs.disconnect();
  const ir = () => parada.decode().catch(() => {}).then(() => setTimeout(() => baixarVideo().catch(() => {}), 900));
  if (document.readyState === 'complete') ir(); else addEventListener('load', ir, { once: true });
}).observe(cena);

function usarAngulo(n) {
  angulo = n;
  alinhado = false;
  entrada = 0;
  lente.style.setProperty('--px', `${ANGULOS[n][1]}%`);
  lente.style.setProperty('--py', `${ANGULOS[n][2]}%`);
  perto.forEach((img, i) => {
    img.sizes = parada.sizes;
    img.pronta = false;
    img.srcset = [800, 1600].map((t) => `/img/galpao-${n}-${i + 1}-${t}.webp ${t}w`).join(', ');
    // decode() prepara a foto fora da tela, para ela não travar o movimento quando aparecer.
    img.decode().then(() => { if (angulo === n) img.pronta = true; acordar(); }).catch(() => {});
  });
  detalhe.textContent = EN
    ? `${NA_BASE.includes(n) ? 'Anchor bolts, plate and weld.' : 'Weld, bolts and plate.'} Your next client sees your work up close.`
    : `${NA_BASE.includes(n) ? 'Chumbador, chapa e solda.' : 'Solda, parafuso e chapa.'} Quem vai contratar vê o seu capricho de perto.`;
}

// ---------- giro ----------
function tocar(ritmo) {
  if (vivo.paused) { vivo.currentTime = volta(tempo); vivo.play().catch(() => { querGirar = false; }); }
  vivo.playbackRate = Math.round(ritmo * 20) / 20;
  // Fim da meia volta: o segundo vídeo começa por baixo, acerta o passo e só então aparece.
  if (vivo.currentTime >= VOLTA) {
    if (reserva.paused && reserva.src) reserva.play().catch(() => {});
    const atraso = vivo.currentTime - VOLTA - reserva.currentTime;
    reserva.playbackRate = vivo.playbackRate * (1 + limitar(atraso * 6, -0.4, 0.7));
    if ((reserva.currentTime > 0 && Math.abs(atraso) < 0.01) || vivo.currentTime > vivo.duration - 0.08) {
      vivo.pause();
      vivo.currentTime = 0;
      [vivo, reserva] = [reserva, vivo];
      vivo.playbackRate = ritmo;
    }
  }
  tempo = volta(vivo.currentTime);
  destino = tempo;
}
function parar() {
  if (!vivo.paused) { tempo = volta(vivo.currentTime); destino = tempo; vivo.pause(); }
  if (!reserva.paused) { reserva.pause(); reserva.currentTime = 0; }
}

// ---------- um quadro ----------
// Mola sem balanço: acelera, tem velocidade máxima e freia. É o que tira os trancos do zoom.
function amortecer(quer, dt) {
  const suave = 0.3;
  const w = 2 / suave;
  const d = limitar(zoom - quer, -VELOCIDADE * suave, VELOCIDADE * suave);
  const temp = (ritmoZoom + w * d) * dt;
  const e = 1 / (1 + w * dt + 0.48 * (w * dt) ** 2 + 0.235 * (w * dt) ** 3);
  ritmoZoom = (ritmoZoom - w * temp) * e;
  zoom = zoom - d + (d + temp) * e;
  if (Math.abs(quer - zoom) < 0.002 && Math.abs(ritmoZoom) < 0.05) { zoom = quer; ritmoZoom = 0; }
}
function desenhar(agora) {
  laco = 0;
  const dt = Math.min(0.034, (agora - antes) / 1000 || 0.016);
  antes = agora;
  const chega = (forca) => 1 - Math.exp(-dt * forca);
  let teto = NIVEIS;

  if (alvo > 0 && angulo < 0) {
    // Escolhe o próximo ângulo com fotos, sempre no sentido do giro.
    const falta = ANGULOS.map(([q]) => { const f = volta(q / 60 - tempo); return f > VOLTA - 0.03 ? 0 : f; });
    usarAngulo(pronto ? falta.indexOf(Math.min(...falta)) : 0);
    caminho = pronto ? Math.min(...falta) : 0;
  }
  if (angulo >= 0) {
    const certo = ANGULOS[angulo][0] / 60;
    let falta = volta(certo - tempo);
    if (falta > VOLTA / 2) falta = 0;
    if (!alinhado) {
      if (falta < 0.012 || !pronto || calmo) {
        parar();
        tempo = certo;
        destino = certo;
        if (pronto) vivo.currentTime = certo;
        alinhado = true;
      } else {
        tocar(limitar(0.5 + falta * 2.4, 0.5, 2.6));
        // O vídeo pode voltar um tiquinho ao dar play: sem o limite, a conta vira NaN e o galpão some.
        teto = 0.9 * limitar(1 - falta / Math.max(caminho, 0.01), 0, 1) ** 1.5;
      }
    } else {
      entrada = Math.min(1, entrada + dt * 5);
      // Não passa de uma foto que ainda não chegou.
      const falha = perto.findIndex((img) => !carregada(img));
      if (falha >= 0) teto = falha + 0.9;
    }
  } else if (pronto) {
    if (voltaAGirar && agora > voltaAGirar) voltaAGirar = 0;
    if (querGirar && !voltaAGirar) tocar(1);
    else {
      parar();
      tempo += (destino - tempo) * chega(12);
      const t = volta(tempo);
      if (!vivo.seeking && Math.abs(vivo.currentTime - t) > 0.012) vivo.currentTime = t;
    }
  }

  const quer = Math.min(alvo, teto);
  if (calmo) zoom = quer; else amortecer(quer, dt);
  if (alvo === 0 && zoom === 0 && angulo >= 0) { angulo = -1; alinhado = false; }

  // Só girando, nada mais muda na tela: não gasta processador redesenhando.
  const cara = [zoom, angulo, alinhado, entrada, pronto, centro, vivo.id].join();
  if (cara !== pintado) { pintado = cara; pintar(); }

  const mexendo = zoom !== alvo || ritmoZoom !== 0 || (angulo >= 0 && (!alinhado || entrada < 1)) || (pronto && angulo < 0 && (querGirar || Math.abs(destino - tempo) > 0.002 || Math.abs(vivo.currentTime - volta(tempo)) > 0.012));
  if (mexendo) acordar();
}
function pintar() {
  const f = zoom / NIVEIS;
  lente.style.transform = `translate(${(f * centro[0]).toFixed(2)}px, ${(f * centro[1]).toFixed(2)}px)`;
  // Cada foto tem a própria escala, perto de 1 quando está em uso: por isso não borra.
  const escala = (n) => `scale(${(RAZAO ** (zoom - n)).toFixed(4)})`;
  for (const e of [parada, vivo, reserva]) e.style.transform = escala(0);
  parada.style.opacity = pronto ? 0 : 1;
  vivo.style.opacity = pronto && zoom < 3.2 ? 1 : 0;
  reserva.style.opacity = 0;
  perto.forEach((img, i) => {
    img.style.transform = escala(i + 1);
    const o = alinhado && carregada(img) ? limitar((zoom - i) * 2.5, 0, 1) * (i ? 1 : entrada) : 0;
    img.style.opacity = o;
    img.style.visibility = o === 0 || zoom - i > 4.2 ? 'hidden' : 'visible';
  });
  palavra.style.opacity = limitar(1 - zoom * 0.9, 0, 1);
  ficha.classList.toggle('some', zoom > 0.25);
  detalhe.hidden = zoom < NIVEIS - 1.2;
}
function acordar() { if (!laco) laco = requestAnimationFrame(desenhar); }

// Na vista geral o galpão fica de lado, para dar lugar ao texto; no fim do zoom o nó vai para o meio da tela.
function medir() {
  centro = [cena.clientWidth / 2 - lente.offsetLeft, cena.clientHeight * 0.5 - lente.offsetTop];
  acordar();
}

// ---------- o que a pessoa faz ----------
function botaoPausa() {
  pausa.setAttribute('aria-label', querGirar ? (EN ? 'Stop spinning' : 'Parar o giro') : (EN ? 'Spin' : 'Girar'));
  pausa.querySelector('path').setAttribute('d', querGirar ? 'M9 6v12M15 6v12' : 'M9 6l9 6l-9 6Z');
}
function aproximar(n) {
  if (!Number.isFinite(n)) return; // pinça com os dois dedos no mesmo ponto
  // Só encosta no zero quando está voltando: no dedo e no touchpad cada passo é pequeno e precisa somar.
  const voltando = n < alvo;
  alvo = limitar(n, 0, NIVEIS);
  if (voltando && alvo < 0.15) alvo = 0;
  acordar();
}
function rodar(s) {
  if (angulo >= 0 || !pronto) return;
  if (!voltaAGirar) { parar(); destino = tempo; }
  voltaAGirar = performance.now() + 2500;
  dica.classList.add('some');
  destino += s;
  acordar();
}

// A página rola livre por cima do galpão. A roda e o dedo só aproximam depois que a pessoa clica nele.
let ativa = false;
const toque = matchMedia('(hover: none)').matches ? 'Toque' : '';
const avisar = () => { dica.textContent = dica.dataset[(ativa ? 'ativa' : 'parada') + toque]; };
avisar();
function ativar(sim) {
  if (sim === ativa) return;
  ativa = sim;
  cena.classList.toggle('ativa', sim);
  sair.hidden = !sim;
  avisar();
  dica.classList.remove('some');
}
function sairDoZoom() { aproximar(0); ativar(false); }
sair.addEventListener('click', sairDoZoom);
document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && ativa) sairDoZoom(); });
document.addEventListener('pointerdown', (e) => { if (ativa && !e.target.closest('.palco')) sairDoZoom(); });
// Saiu da tela pela barra lateral ou pelo menu: volta ao normal.
new IntersectionObserver(([e]) => { if (ativa && !e.isIntersecting) sairDoZoom(); }, { threshold: 0.35 }).observe(cena);

cena.addEventListener('wheel', (e) => {
  if (!ativa) return;
  // Já está todo afastado e a pessoa segue rolando para baixo: solta a página.
  if (e.deltaY > 0 && alvo === 0) { ativar(false); return; }
  e.preventDefault();
  aproximar(alvo - limitar(e.deltaY, -120, 120) / 140);
}, { passive: false });
cena.addEventListener('dblclick', () => { ativar(true); aproximar(alvo > NIVEIS / 2 ? 0 : NIVEIS); });
cena.addEventListener('keydown', (e) => {
  const acao = { Enter: () => clicar(), '+': () => aproximar(alvo + 1), '=': () => aproximar(alvo + 1), '-': () => aproximar(alvo - 1),
    ArrowUp: () => aproximar(alvo + 1), ArrowDown: () => aproximar(alvo - 1), ArrowLeft: () => rodar(-0.4), ArrowRight: () => rodar(0.4) }[e.key];
  if (acao) { e.preventDefault(); acao(); }
});
document.querySelectorAll('[data-zoom]').forEach((b) => b.addEventListener('click', () => {
  aproximar(Math.round(alvo) + 2 * Number(b.dataset.zoom));
  ativar(alvo > 0);
}));
pausa.addEventListener('click', () => {
  querGirar = !querGirar;
  voltaAGirar = 0;
  if (querGirar && alvo) sairDoZoom();
  botaoPausa();
  acordar();
});

// O clique liga o zoom e já chega um pouco, para a pessoa ver que funcionou.
function clicar() { ativar(true); aproximar(Math.max(alvo, 1.6)); }

// Um dedo ou o mouse: para o lado gira; com o zoom ligado, para cima ou para baixo aproxima. Dois dedos: pinça.
const dedos = new Map();
let eixo = '';
let pinca = 0;
let embalo = 0;
const distancia = () => { const [a, b] = [...dedos.values()]; return Math.hypot(a.x - b.x, a.y - b.y); };
cena.addEventListener('pointerdown', (e) => {
  cena.setPointerCapture(e.pointerId);
  dedos.set(e.pointerId, { x: e.clientX, y: e.clientY });
  eixo = '';
  embalo = 0;
  if (dedos.size === 2) pinca = distancia();
});
cena.addEventListener('pointermove', (e) => {
  const d = dedos.get(e.pointerId);
  if (!d) return;
  const dx = e.clientX - d.x;
  const dy = e.clientY - d.y;
  if (dedos.size === 2) {
    ativar(true);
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
  if (eixo === 'lado') {
    const s = (dx / cena.clientWidth) * VOLTA * 0.9;
    embalo = embalo * 0.6 + s * 0.4;
    rodar(s);
  } else if (ativa) aproximar(alvo - (dy / cena.clientHeight) * 9);
});
for (const t of ['pointerup', 'pointercancel']) {
  cena.addEventListener(t, (e) => {
    dedos.delete(e.pointerId);
    if (eixo === 'lado') rodar(embalo * 5); // solta com um resto de embalo
    else if (!eixo && t === 'pointerup' && !ativa) clicar();
    eixo = '';
  });
}

botaoPausa();
addEventListener('resize', medir);
medir();
