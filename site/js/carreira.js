// Página /carreira/: a demonstração do Throttle só carrega quando chega perto
// da tela, e fica em pausa enquanto está fora dela.
//
// Segurança: não lê nada que o visitante digita, não usa innerHTML nem rede.

const painel = document.querySelector('[data-fila]');
const botao = painel.querySelector('[data-acao="pausar"]');
let naTela = false;
let carregou = false;
let pareiSozinho = false; // true = a pausa foi daqui, não do visitante

function ajustar() {
  const rodando = botao.textContent === painel.dataset.textoPausar;
  if (!naTela && rodando) {
    pareiSozinho = true;
    botao.click();
  } else if (naTela && pareiSozinho) {
    pareiSozinho = false;
    if (!rodando) botao.click();
  }
}

new IntersectionObserver(async (avisos) => {
  naTela = avisos.at(-1).isIntersecting;
  if (!naTela && !carregou) return;
  await import('./fila.js');
  carregou = true;
  ajustar();
}, { rootMargin: '150px' }).observe(painel);
