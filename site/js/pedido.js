// Mostra como o pedido de orçamento chega escrito: toca numa opção e a mensagem muda.
for (const tipo of ['servico', 'cidade']) {
  const botoes = [...document.querySelectorAll(`[data-${tipo}]`)];
  const vai = document.querySelector(`[data-vai="${tipo}"]`);
  for (const b of botoes) {
    b.addEventListener('click', () => {
      botoes.forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
      vai.textContent = b.dataset[tipo];
    });
  }
}

// A marca do topo troca de versão enquanto passa por cima do bloco escuro.
const topo = document.querySelector('header');
new IntersectionObserver(([e]) => topo.classList.toggle('no-escuro', e.isIntersecting), { rootMargin: '-45px 0px -100% 0px' })
  .observe(document.querySelector('.caso'));
