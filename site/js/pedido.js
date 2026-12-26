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
