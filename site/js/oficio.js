// Projeto grande das páginas de ofício. São 48 fotos prontas: 0 é fechado e de dia, 47 é aberto e com a luz acesa.
// Arrastar, usar as setas e apertar o botão só escolhem qual foto aparece.
const cena = document.querySelector('.cena');
const foto = cena.querySelector('img');
const tela = cena.querySelector('canvas');
const botao = document.querySelector('[data-abrir]');
const pincel = tela.getContext('2d');
const ULTIMO = 47;
const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;
const quadros = [];
let atual = calmo ? ULTIMO : 0;
let laco = 0;
let pedido = null;
let mexeu = false; // quem já pegou na peça não é interrompido pela abertura automática

const endereco = (q) => foto.dataset.quadros.replace('NN', String(q).padStart(2, '0'));

function mostrar(q) {
  atual = Math.min(ULTIMO, Math.max(0, q));
  const n = Math.round(atual);
  // Foto que ainda não chegou: usa a mais próxima que já existe.
  let img = quadros[n];
  for (let d = 1; !img && d <= ULTIMO; d++) img = quadros[n - d] || quadros[n + d];
  if (img) {
    pincel.clearRect(0, 0, tela.width, tela.height);
    pincel.drawImage(img, 0, 0, tela.width, tela.height);
    cena.classList.add('viva');
  }
  const aberto = n > ULTIMO / 2;
  botao.textContent = aberto ? botao.dataset.fechar : botao.dataset.abrir;
  cena.setAttribute('aria-valuenow', Math.round((n / ULTIMO) * 100));
  cena.setAttribute('aria-valuetext', aberto ? cena.dataset.aberto : cena.dataset.fechado);
}

// Primeiro de 4 em 4, para já dar movimento; depois completa.
function carregar() {
  return (pedido ??= new Promise((pronto) => {
    (async () => {
      for (const resta of [3, 1, 0, 2]) {
        await Promise.all([...Array(ULTIMO + 1).keys()].filter((q) => q % 4 === resta).map(async (q) => {
          const img = new Image();
          img.src = endereco(q);
          try { await img.decode(); quadros[q] = img; } catch { /* falhou: a vizinha cobre o lugar dela */ }
        }));
        if (resta === 1) pronto();
      }
      if (cena.classList.contains('viva')) mostrar(atual);
    })();
  }));
}

function animar(destino) {
  cancelAnimationFrame(laco);
  if (calmo) { mostrar(destino); return; }
  const de = atual, t0 = performance.now(), tempo = Math.abs(destino - de) * 78;
  const passo = (t) => {
    const x = tempo ? Math.min(1, Math.max(0, (t - t0) / tempo)) : 1;
    mostrar(de + (destino - de) * (x * x * (3 - 2 * x)));
    if (x < 1) laco = requestAnimationFrame(passo);
  };
  laco = requestAnimationFrame(passo);
}

async function pegar() { mexeu = true; cancelAnimationFrame(laco); await carregar(); }

botao.addEventListener('click', async () => {
  const destino = atual > ULTIMO / 2 ? 0 : ULTIMO;
  await pegar();
  animar(destino);
});

cena.addEventListener('keydown', async (e) => {
  const destino = { ArrowRight: atual + 3, ArrowUp: atual + 3, ArrowLeft: atual - 3, ArrowDown: atual - 3, Home: 0, End: ULTIMO }[e.key];
  if (destino === undefined) return;
  e.preventDefault();
  await pegar();
  mostrar(destino);
});

let toque = null;
cena.addEventListener('dragstart', (e) => e.preventDefault());
cena.addEventListener('pointerdown', (e) => {
  if (e.button) return;
  pegar();
  toque = { x: e.clientX, de: atual, id: e.pointerId };
  cena.setPointerCapture(e.pointerId);
});
cena.addEventListener('pointermove', (e) => {
  if (toque?.id === e.pointerId) mostrar(toque.de + ((e.clientX - toque.x) / cena.clientWidth) * ULTIMO * 1.25);
});
for (const fim of ['pointerup', 'pointercancel']) cena.addEventListener(fim, () => { toque = null; });

mostrar(atual);
// Com movimento reduzido fica a foto do estado aberto, e o resto só baixa se a pessoa mexer.
if (!calmo) {
  new IntersectionObserver(async ([e], obs) => {
    if (!e.isIntersecting) return;
    obs.disconnect();
    await foto.decode().catch(() => {}); // a primeira foto antes de tudo
    await carregar();
    if (!mexeu) animar(ULTIMO);
  }, { threshold: 0.3 }).observe(cena);
}
