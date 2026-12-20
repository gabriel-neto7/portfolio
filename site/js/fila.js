// Demonstração da janela deslizante do Throttle.
//
// Regra (a mesma do Throttle): no máximo LIMITE requisições liberadas
// dentro dos últimos JANELA_MS milissegundos. Uma requisição nova olha
// quantas foram liberadas nessa janela: se ainda cabe, passa (verde);
// se não cabe, fica na espera e recebe HTTP 429 (âmbar).
//
// O trilho mostra os últimos 12 segundos: a metade direita é a janela.
// Cada senha nasce na borda direita (agora) e anda para a esquerda.
//
// Segurança: o script não lê nada que o visitante digita, não usa
// innerHTML e não faz nenhuma chamada de rede.

export const LIMITE = 5;
export const JANELA_MS = 6000;
const VISIVEL_MS = JANELA_MS * 2;

// Decide se uma requisição no instante "agora" passa, dado o histórico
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
  const trilho = painel.querySelector('.trilho');
  const totalLiberadas = painel.querySelector('[data-liberadas]');
  const totalBloqueadas = painel.querySelector('[data-bloqueadas]');
  const botaoRajada = painel.querySelector('[data-acao="rajada"]');
  const botaoPausa = painel.querySelector('[data-acao="pausar"]');
  const textos = {
    pausar: painel.dataset.textoPausar,
    continuar: painel.dataset.textoContinuar,
    rodar: painel.dataset.textoRodar,
  };
  const reduzirMovimento = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const liberadas = [];
  const senhas = [];
  const pendentes = [];
  let numero = 0;
  let contaOk = 0;
  let contaEspera = 0;
  let rodando = !reduzirMovimento;
  let proxima = 0;
  let relogio = 0; // tempo da demonstração, para em pausa
  let ultimoQuadro = 0;

  function chegar(t) {
    numero += 1;
    const passou = decidir(liberadas, t);
    const el = document.createElement('span');
    el.className = `senha ${passou ? 'ok' : 'espera'}`;
    el.textContent = String(numero).padStart(3, '0');
    trilho.appendChild(el);
    senhas.push({ el, t, passou });
    if (passou) contaOk += 1; else contaEspera += 1;
    totalLiberadas.textContent = String(contaOk);
    totalBloqueadas.textContent = String(contaEspera);
  }

  function desenhar() {
    const largura = trilho.clientWidth;
    const altura = trilho.clientHeight;
    for (let i = senhas.length - 1; i >= 0; i -= 1) {
      const s = senhas[i];
      const idade = relogio - s.t;
      if (idade > VISIVEL_MS) {
        s.el.remove();
        senhas.splice(i, 1);
        continue;
      }
      const x = largura * (1 - idade / VISIVEL_MS) - 20;
      const y = s.passou ? altura * 0.3 : altura * 0.78;
      s.el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`;
      s.el.style.opacity = idade > JANELA_MS ? '0.35' : '1';
    }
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
        proxima = relogio + 400 + Math.random() * 900;
      }
      desenhar();
    }
    requestAnimationFrame(quadro);
  }

  // Estado inicial já com algumas senhas, para a página não abrir vazia.
  relogio = VISIVEL_MS;
  [1200, 2600, 3300, 5200, 6900, 7400, 7900, 8600, 9100, 10300, 11200]
    .forEach((t) => chegar(t));
  proxima = relogio + 500;
  desenhar();

  function atualizarBotao() {
    if (reduzirMovimento && !rodando && contaOk + contaEspera <= 11) {
      botaoPausa.textContent = textos.rodar;
    } else {
      botaoPausa.textContent = rodando ? textos.pausar : textos.continuar;
    }
    botaoPausa.setAttribute('aria-pressed', String(!rodando));
  }

  botaoPausa.addEventListener('click', () => {
    rodando = !rodando;
    atualizarBotao();
  });

  // A rajada entra numa fila de chegada: uma requisição a cada 250 ms.
  botaoRajada.addEventListener('click', () => {
    for (let i = 0; i < 8; i += 1) pendentes.push(relogio + i * 250);
    pendentes.sort((a, b) => a - b);
    rodando = true;
    atualizarBotao();
  });

  window.addEventListener('resize', desenhar);
  atualizarBotao();
  requestAnimationFrame(quadro);
}

if (typeof document !== 'undefined') {
  const painel = document.querySelector('[data-fila]');
  if (painel) iniciar(painel);
}
