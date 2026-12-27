// Cartões que abrem como balão. O <dialog> do navegador já prende o foco e desfoca o resto; aqui entram o crescer do lugar do cartão, o clique fora e o mouse parado.
const ESPERA = 1750;
const calmo = matchMedia('(prefers-reduced-motion: reduce)');
let aberto = null; // o cartão que está aberto
let abriuEm = 0;
let relogio = 0;
let preso = null; // o cartão que acabou de fechar debaixo do mouse: não reabre sozinho
let lugar = '';

const balaoDe = (cartao) => cartao.nextElementSibling;

// Posição e tamanho do cartão, escritos como transformação do balão.
function noLugarDo(cartao, balao) {
  const c = cartao.getBoundingClientRect(), b = balao.getBoundingClientRect();
  return `translate(${c.x - b.x}px, ${c.y - b.y}px) scale(${c.width / b.width}, ${c.height / b.height})`;
}

function mover(cartao, balao, abrindo) {
  const ordem = (de, ate) => (abrindo ? [de, ate] : [ate, de]);
  const jeito = { duration: calmo.matches ? 0 : abrindo ? 420 : 320, fill: abrindo ? 'backwards' : 'both', easing: 'cubic-bezier(.2, .85, .25, 1)' };
  balao.getAnimations({ subtree: true }).filter((a) => !a.animationName).forEach((a) => a.cancel()); // deixa só o movimento de câmera, que é do CSS
  const caixa = balao.animate({ transform: ordem(noLugarDo(cartao, balao), 'none') }, jeito);
  // O conteúdo entra junto com o balão: esperar o tamanho certo deixava um retângulo vazio na tela.
  balao.firstElementChild.animate({ opacity: abrindo ? [0, .8, 1] : [1, 0, 0] }, { ...jeito, easing: 'linear' });
  balao.animate({ opacity: ordem(0, 1) }, { ...jeito, pseudoElement: '::backdrop' });
  return caixa.finished;
}

function abrir(cartao) {
  clearTimeout(relogio);
  if (aberto) return;
  const balao = balaoDe(cartao);
  aberto = cartao;
  abriuEm = performance.now();
  cartao.querySelector('button').focus({ preventScroll: true }); // é para cá que o navegador devolve o foco ao fechar
  balao.showModal();
  balao.scrollTop = 0;
  mover(cartao, balao, true).catch(() => {}); // fechou no meio do caminho
  cartao.classList.add('aberto');
}

function fechar() {
  if (!aberto) return;
  const cartao = aberto, balao = balaoDe(cartao);
  aberto = null;
  mover(cartao, balao, false).then(() => balao.close());
}

for (const cartao of document.querySelectorAll('.cartao')) {
  const balao = balaoDe(cartao);
  const adiantar = () => balao.querySelectorAll('img').forEach((i) => { i.loading = 'eager'; }); // baixa a cena antes de abrir
  cartao.addEventListener('pointerenter', adiantar);
  cartao.addEventListener('focusin', adiantar);
  cartao.addEventListener('click', () => abrir(cartao));
  balao.querySelector('.fecha').addEventListener('click', fechar);
  balao.addEventListener('cancel', (e) => { e.preventDefault(); fechar(); }); // Esc
  balao.addEventListener('close', () => { aberto = null; preso = true; cartao.classList.remove('aberto'); });
  // Clique fora conta só se também começou fora: selecionar texto e soltar lá não fecha. Logo depois de abrir pelo mouse parado, o clique era para abrir.
  let fora = false;
  balao.addEventListener('pointerdown', (e) => { fora = e.target === balao && performance.now() - abriuEm > 450; });
  balao.addEventListener('click', (e) => { if (fora && e.target === balao) fechar(); });
}

// Mouse parado em cima do cartão. Depois de fechar, o que ficou debaixo do mouse só volta a valer quando o mouse sai de cima.
addEventListener('pointermove', (e) => {
  const agora = `${e.screenX},${e.screenY}`;
  if (e.pointerType !== 'mouse' || agora === lugar) return; // a página rolou, o mouse não se mexeu
  lugar = agora;
  clearTimeout(relogio);
  const cartao = e.target.closest?.('.cartao') ?? null;
  if (preso === true) preso = cartao;
  if (cartao !== preso) preso = null;
  if (cartao && !preso && !aberto && !e.buttons) relogio = setTimeout(() => abrir(cartao), ESPERA);
});
for (const nome of ['pointerdown', 'wheel', 'scroll', 'keydown', 'blur']) addEventListener(nome, () => clearTimeout(relogio), { passive: true });
document.documentElement.addEventListener('pointerleave', () => clearTimeout(relogio));

// Topo: a mancha clara desliza até a parte da página que está à vista.
const topo = [...document.querySelectorAll('.barra a[href^="#"]')].map((a) => [a, document.querySelector(a.hash)]);
const luz = document.querySelector('.barra .luz');
function marcarTopo() {
  const fim = scrollY + innerHeight > document.documentElement.scrollHeight - 60;
  const aqui = fim ? topo.at(-1)[0] : topo.findLast(([, parte]) => parte.getBoundingClientRect().top < innerHeight * 0.45)?.[0];
  for (const [a] of topo) if (a === aqui) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
  luz.style.opacity = aqui && !aqui.classList.contains('principal') ? 1 : 0; // o Contato já tem cor própria
  if (aqui) { luz.style.width = `${aqui.offsetWidth}px`; luz.style.transform = `translateX(${aqui.offsetLeft}px)`; }
}
addEventListener('scroll', marcarTopo, { passive: true });
addEventListener('resize', marcarTopo);
document.fonts.ready.then(marcarTopo);
