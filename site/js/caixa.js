// Cena "O caixa parou de falar com o servidor", em 4 passos:
// 1 chamou, 2 ninguém respondeu, 3 achei onde parava, 4 voltou a falar.
//
// O passo muda conforme a página rola. Se a pessoa clicar num passo, o clique
// manda, até a cena sair da tela. O desenho de cada passo está no CSS, que
// olha o atributo data-passo. Sem JavaScript, a página fica no passo 3.
//
// Segurança: não lê nada que o visitante digita, não usa innerHTML nem rede.

const PASSO_PARADO = 3;

// Recebe quanto a cena já subiu na tela (0 = começou a aparecer) e devolve
// o passo de 1 a 4.
export function passoDaRolagem(avanco) {
  if (avanco < 0.55) return 1;
  if (avanco < 0.78) return 2;
  if (avanco < 1.02) return 3;
  return 4;
}

function iniciar(cena) {
  const botoes = [...cena.querySelectorAll('[data-ir]')];
  let escolhidoNoClique = false;
  let quadroPedido = false;

  function mostrar(passo) {
    if (cena.dataset.passo === String(passo)) return;
    cena.dataset.passo = String(passo);
    for (const b of botoes) {
      if (b.dataset.ir === String(passo)) b.setAttribute('aria-current', 'step');
      else b.removeAttribute('aria-current');
    }
  }

  function olharRolagem() {
    quadroPedido = false;
    const r = cena.getBoundingClientRect();
    const alturaTela = window.innerHeight;
    if (r.bottom < 0 || r.top > alturaTela) {
      escolhidoNoClique = false;
      mostrar(PASSO_PARADO);
      return;
    }
    if (escolhidoNoClique) return;
    const percurso = Math.min(r.height + 72, alturaTela * 1.15);
    mostrar(passoDaRolagem((alturaTela - r.top) / percurso));
  }

  for (const b of botoes) {
    b.addEventListener('click', () => {
      escolhidoNoClique = true;
      mostrar(b.dataset.ir);
    });
  }
  window.addEventListener('scroll', () => {
    if (quadroPedido) return;
    quadroPedido = true;
    requestAnimationFrame(olharRolagem);
  }, { passive: true });
  window.addEventListener('resize', olharRolagem);
  olharRolagem();
}

if (typeof document !== 'undefined') {
  const cena = document.querySelector('[data-passo]');
  if (cena) iniciar(cena);
}
