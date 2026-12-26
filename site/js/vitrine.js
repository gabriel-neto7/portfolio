// Vitrine giratória de /sites/: troca o ramo em destaque por clique, seta do teclado ou arraste.
const cenas = ['aco', 'portao', 'moveis', 'vidro', 'madeira'];
const $$ = (s) => [...document.querySelectorAll(s)];
const palco = document.querySelector('main');
const menu = document.querySelector('nav');
const pratos = $$('.pratos li');
let atual = 0;

// O navegador escolhe o arquivo pelo tamanho na tela: grande só para o prato da frente.
const FRENTE = '(max-width: 820px) min(104vw, 54svh), min(76svh, 54vw)';
const LADO = '(max-width: 820px) 44vw, 23vw';

// Imagem que ainda não apareceu fica em data-src e só baixa quando a cena dela entra.
function carregar(img) {
  if (img.dataset.srcset) img.srcset = img.dataset.srcset;
  if (img.dataset.src) img.src = img.dataset.src;
  delete img.dataset.srcset;
  delete img.dataset.src;
}

function mostrar(n) {
  atual = (n + cenas.length) % cenas.length;
  document.body.dataset.cena = cenas[atual];
  // Cada prato fica numa posição de -2 a 2; o 0 é o da frente.
  pratos.forEach((p, i) => {
    const pos = ((i - atual + 7) % 5) - 2;
    const img = p.firstElementChild;
    p.dataset.pos = pos;
    img.sizes = pos === 0 ? FRENTE : LADO;
    if (Math.abs(pos) < 2) carregar(img);
  });
  document.querySelectorAll('.soltas > *')[atual].querySelectorAll('img').forEach(carregar);
  for (const grupo of ['.palavras > *', '.soltas > *', '.fichas > *']) {
    $$(grupo).forEach((e, i) => e.classList.toggle('ativa', i === atual));
  }
  $$('nav button').forEach((b, i) => (i === atual ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current')));
  marcar();
}

// A pílula do menu desliza até o ramo atual.
function marcar() {
  const b = menu.children[atual];
  menu.style.setProperty('--x', `${b.offsetLeft}px`);
  menu.style.setProperty('--l', `${b.offsetWidth}px`);
}

$$('[data-ir]').forEach((b) => b.addEventListener('click', () => mostrar(Number(b.dataset.ir))));
$$('[data-girar]').forEach((b) => b.addEventListener('click', () => mostrar(atual + Number(b.dataset.girar))));
document.addEventListener('keydown', (e) => {
  if (e.key === 'ArrowRight') mostrar(atual + 1);
  if (e.key === 'ArrowLeft') mostrar(atual - 1);
});

let inicio = null;
palco.addEventListener('pointerdown', (e) => {
  if (!e.target.closest('a, button')) inicio = e.clientX;
});
addEventListener('pointermove', (e) => {
  if (inicio !== null) palco.style.setProperty('--arrasto', `${(e.clientX - inicio) * 0.6}px`);
  if (e.pointerType === 'mouse') {
    palco.style.setProperty('--mx', (e.clientX / innerWidth - 0.5).toFixed(3));
    palco.style.setProperty('--my', (e.clientY / innerHeight - 0.5).toFixed(3));
  }
});
function soltar(e) {
  if (inicio === null) return;
  const andou = e.clientX - inicio;
  inicio = null;
  palco.style.setProperty('--arrasto', '0px');
  if (e.type === 'pointerup' && Math.abs(andou) > 50) mostrar(atual + (andou < 0 ? 1 : -1));
}
addEventListener('pointerup', soltar);
addEventListener('pointercancel', soltar);

addEventListener('resize', marcar);
document.fonts.ready.then(marcar);
