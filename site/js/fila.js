// Demonstração da janela deslizante do Throttle, contada como um porteiro.
//
// Regra (a mesma do Throttle): no máximo LIMITE pedidos liberados dentro dos
// últimos JANELA_MS milissegundos. Um pedido novo olha quantos entraram nessa
// janela: se ainda cabe, ocupa um espaço; se lotou, volta depois (HTTP 429).
//
// Na tela: cada espaço mostra o número do cliente e um enchimento que desce
// até o tempo dele acabar. Aí o espaço fica livre para o próximo.
//
// Segurança: o script não lê nada que o visitante digita, não usa
// innerHTML e não faz nenhuma chamada de rede.

export const LIMITE = 5;
export const JANELA_MS = 6000;
const MAXIMO_RECUSADOS = 4; // quantos aparecem no quadro "voltam depois"

// Decide se um pedido no instante "agora" passa, dado o histórico
// de horários já liberados. Devolve true (passa) ou false (429).
// Também limpa do histórico o que já saiu da janela.
export function decidir(liberadas, agora, limite = LIMITE, janelaMs = JANELA_MS) {
  while (liberadas.length && liberadas[0] <= agora - janelaMs) liberadas.shift();
  if (liberadas.length < limite) {
    liberadas.push(agora);
    return true;
  }
  return false;
}

function iniciar(painel) {
  const espacos = [...painel.querySelectorAll('[data-espaco]')];
  const quadroRecusados = painel.querySelector('[data-recusados]');
  const totalEntraram = painel.querySelector('[data-entraram]');
  const totalVoltaram = painel.querySelector('[data-voltaram]');
  const botaoRajada = painel.querySelector('[data-acao="rajada"]');
  const botaoPausa = painel.querySelector('[data-acao="pausar"]');
  const textos = {
    pausar: painel.dataset.textoPausar,
    continuar: painel.dataset.textoContinuar,
  };
  const reduzirMovimento = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const liberadas = [];
  const pendentes = [];
  const recusados = [];
  const ocupados = espacos.map(() => null); // null = livre, ou { numero, t }
  let numero = 0;
  let contaEntraram = 0;
  let contaVoltaram = 0;
  let rodando = !reduzirMovimento;
  let relogio = 0; // tempo da demonstração, para em pausa
  let proxima = 0;
  let ultimoQuadro = 0;

  function liberarVencidos(t) {
    for (let i = 0; i < ocupados.length; i += 1) {
      if (ocupados[i] && t - ocupados[i].t >= JANELA_MS) ocupados[i] = null;
    }
  }

  function ocupar(t, animar) {
    const i = ocupados.findIndex((o) => o === null);
    ocupados[i] = { numero, t };
    if (!animar) return;
    espacos[i].querySelector('b').animate(
      [{ transform: 'scale(.86)' }, { transform: 'scale(1.05)' }, { transform: 'none' }],
      { duration: 260, easing: 'ease-out' },
    );
  }

  function recusar() {
    const el = document.createElement('span');
    el.className = 'senha';
    el.textContent = String(numero);
    quadroRecusados.appendChild(el);
    recusados.push(el);
    while (recusados.length > MAXIMO_RECUSADOS) recusados.shift().remove();
  }

  function chegar(t, animar = true) {
    numero += 1;
    liberarVencidos(t);
    if (decidir(liberadas, t)) {
      contaEntraram += 1;
      ocupar(t, animar && !reduzirMovimento);
    } else {
      contaVoltaram += 1;
      recusar();
    }
    totalEntraram.textContent = String(contaEntraram);
    totalVoltaram.textContent = String(contaVoltaram);
  }

  function desenhar() {
    liberarVencidos(relogio);
    espacos.forEach((espaco, i) => {
      const o = ocupados[i];
      const resta = o ? 1 - (relogio - o.t) / JANELA_MS : 0;
      espaco.style.setProperty('--resta', resta.toFixed(3));
      const texto = o ? String(o.numero) : '';
      const etiqueta = espaco.querySelector('b');
      if (etiqueta.textContent !== texto) etiqueta.textContent = texto;
    });
  }

  function quadro(agoraReal) {
    if (!ultimoQuadro) ultimoQuadro = agoraReal;
    const passo = Math.min(agoraReal - ultimoQuadro, 100);
    ultimoQuadro = agoraReal;
    if (rodando) {
      relogio += passo;
      while (pendentes.length && pendentes[0] <= relogio) chegar(pendentes.shift());
      if (relogio >= proxima) {
        chegar(relogio);
        proxima = relogio + 500 + Math.random() * 1000;
      }
      desenhar();
    }
    requestAnimationFrame(quadro);
  }

  function atualizarBotao() {
    botaoPausa.textContent = rodando ? textos.pausar : textos.continuar;
  }

  botaoPausa.addEventListener('click', () => {
    rodando = !rodando;
    atualizarBotao();
  });

  // A rajada entra numa fila de chegada: um pedido a cada 250 ms.
  botaoRajada.addEventListener('click', () => {
    for (let i = 0; i < 8; i += 1) pendentes.push(relogio + i * 250);
    pendentes.sort((a, b) => a - b);
    rodando = true;
    atualizarBotao();
  });

  // Estado inicial já com alguns clientes, para a página não abrir vazia.
  [1200, 2600, 3300, 5200, 6900, 7400, 7900, 8600, 9100, 10300, 11200]
    .forEach((t) => chegar(t, false));
  relogio = JANELA_MS * 2;
  proxima = relogio + 500;
  desenhar();
  atualizarBotao();
  requestAnimationFrame(quadro);
}

if (typeof document !== 'undefined') {
  const painel = document.querySelector('[data-fila]');
  if (painel) iniciar(painel);
}
