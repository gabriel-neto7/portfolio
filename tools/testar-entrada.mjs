// Testa os balões da página de entrada num Chrome de verdade: clique, clique fora, X, Esc, mouse parado, toque, teclado e menos movimento.
// Uso: node tools/testar-entrada.mjs <endereço da página de entrada>
import { spawn } from 'node:child_process';
const url = process.argv[2], PORTA = /\/en\//.test(url) ? 9715 : 9713;
setTimeout(() => { console.log('TEMPO'); process.exit(1); }, 150000);
const chrome = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe', ['--headless=new', `--remote-debugging-port=${PORTA}`, `--user-data-dir=${process.env.TEMP}/teste-entrada-${PORTA}`, 'about:blank'], { stdio: 'ignore' });
process.on('exit', () => chrome.kill());
const espera = (ms) => new Promise((r) => setTimeout(r, ms));
let aba;
for (let i = 0; i < 40 && !aba; i++) { await espera(300); try { aba = (await (await fetch(`http://127.0.0.1:${PORTA}/json`)).json()).find((t) => t.type === 'page'); } catch {} }
const ws = new WebSocket(aba.webSocketDebuggerUrl);
await new Promise((r) => { ws.onopen = r; });
let n = 0; const fila = new Map(), erros = [];
ws.onmessage = (m) => {
  const x = JSON.parse(m.data);
  if (x.id) fila.get(x.id)?.(x.result);
  if (x.method === 'Runtime.exceptionThrown') erros.push(x.params.exceptionDetails.exception?.description);
  if (x.method === 'Log.entryAdded' && /Content Security Policy/.test(x.params.entry.text)) erros.push(x.params.entry.text); // CSP
};
const cmd = (method, params = {}) => new Promise((r) => { const id = ++n; fila.set(id, r); ws.send(JSON.stringify({ id, method, params })); });
const js = async (expression) => (await cmd('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })).result?.value;
let ruim = 0;
const ok = (nome, veio, certo) => { const b = JSON.stringify(veio) === JSON.stringify(certo); if (!b) ruim++; console.log(b ? 'passou  ' : 'REPROVOU', nome, b ? '' : `veio ${JSON.stringify(veio)}, esperado ${JSON.stringify(certo)}`); };
for (const d of ['Page', 'Runtime', 'Log']) await cmd(`${d}.enable`);

const pagina = async (width, height, mobile) => {
  await cmd('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile });
  await cmd('Emulation.setTouchEmulationEnabled', { enabled: mobile });
  await cmd('Page.navigate', { url }); await espera(1500);
};
const aberto = () => js(`document.querySelector('dialog[open]')?.id ?? null`);
const foco = () => js(`document.activeElement.getAttribute('aria-controls') ?? document.activeElement.className`);
const cartao = (id) => `.cartao:has([aria-controls="${id}"])`;
const centro = (s) => js(`(()=>{const e=document.querySelector(${JSON.stringify(s)});if(!e.closest('dialog'))e.scrollIntoView({block:'center',behavior:'instant'});const r=e.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()`);
const mouse = (type, x, y) => cmd('Input.dispatchMouseEvent', { type, x, y, button: type === 'mouseMoved' ? 'none' : 'left', buttons: type === 'mousePressed' ? 1 : 0, clickCount: 1 });
const clica = async (x, y) => { await mouse('mouseMoved', x, y); await mouse('mousePressed', x, y); await mouse('mouseReleased', x, y); await espera(750); };
const tecla = async (key, code = key, vk = 0, extra = {}) => { await cmd('Input.dispatchKeyEvent', { type: 'keyDown', key, code, windowsVirtualKeyCode: vk, ...extra }); await cmd('Input.dispatchKeyEvent', { type: 'keyUp', key, code, windowsVirtualKeyCode: vk }); await espera(60); };
const esc = async () => { await tecla('Escape', 'Escape', 27); await espera(500); };
const longe = async () => { await mouse('mouseMoved', 3, 440); await mouse('mouseMoved', 3, 450); await espera(60); };

await pagina(1440, 900, false);
const ids = await js(`[...document.querySelectorAll('dialog')].map(d=>d.id)`);
ok('são oito cartões, todos fechados', [ids.length, await aberto()], [8, null]);
ok('todo cartão tem o seu balão, com nome', await js(`[...document.querySelectorAll('.cartao')].every(c=>{const d=c.nextElementSibling;return d?.id===c.querySelector('button').getAttribute('aria-controls')&&document.getElementById(d.getAttribute('aria-labelledby'))?.textContent.length>3})`), true);
// Regra do Gabriel (27/12/2026): imagem só onde há algo a mostrar. Nos projetos, as telas; nas histórias, só a prateleira da garrafa.
ok('fechado, só os projetos e a garrafa têm imagem', await js(`[...document.querySelectorAll('.cartao:has(img)')].map(c=>c.querySelector('button').getAttribute('aria-controls'))`), ['sudeste', 'cadence', 'cena-cafe']);
ok('o clique acerta o botão em qualquer ponto do cartão, também em cima das telas', await js(`[...document.querySelectorAll('.cartao')].filter(c=>{c.scrollIntoView({block:'center',behavior:'instant'});const r=c.getBoundingClientRect();return ![.1,.5,.9].every(x=>[.1,.5,.9].every(y=>document.elementFromPoint(r.x+r.width*x,r.y+r.height*y)?.closest('button')===c.querySelector('button')))}).map(c=>c.className)`), []);

for (const id of ids) {
  await clica(...await centro(cartao(id)));
  const abriu = await aberto();
  await clica(...await centro(`#${id} .fecha`));
  ok(`${id}: clique abre, X fecha e o foco volta`, [abriu, await aberto(), await foco()], [id, null, id]);
}
await longe(); await clica(...await centro(cartao('cadence')));
ok('balão dentro da tela', await js(`(()=>{const r=document.querySelector('dialog[open]').getBoundingClientRect();return r.top>=0&&r.left>=0&&r.bottom<=innerHeight&&r.right<=innerWidth})()`), true);
await clica(700, 450); ok('clique dentro não fecha', await aberto(), 'cadence');
await clica(20, 450); ok('clique fora fecha', await aberto(), null);
await longe(); await clica(...await centro(cartao('cadence')));
await mouse('mousePressed', 700, 450); await mouse('mouseMoved', 20, 450); await mouse('mouseReleased', 20, 450); await espera(600);
ok('arrastar de dentro para fora não fecha', await aberto(), 'cadence');
await esc(); ok('Esc fecha e o foco volta', [await aberto(), await foco()], [null, 'cadence']);

// Cresce do lugar do cartão e volta para ele.
await longe(); const [cx, cy] = await centro(cartao('cena-caixa'));
const perto = `(()=>{const c=document.querySelector('${cartao('cena-caixa')}').getBoundingClientRect(),d=document.querySelector('#cena-caixa').getBoundingClientRect();return Math.abs(c.x-d.x)<12&&Math.abs(c.y-d.y)<12&&Math.abs(c.width-d.width)<24})()`;
ok('nasce do tamanho e no lugar do cartão', await js(`(()=>{document.querySelector('[aria-controls=cena-caixa]').click();return ${perto}})()`), true);
await espera(700); ok('e termina maior que ele', await js(perto), false);
ok('volta para o cartão ao fechar', await js(`new Promise(r=>{const d=document.querySelector('#cena-caixa');let u=false;d.querySelector('.fecha').click();(function f(){if(!d.open)return r(u);u=${perto};requestAnimationFrame(f)})()})`), true);

// Mouse parado.
await longe(); await mouse('mouseMoved', cx, cy); await espera(1450); ok('mouse parado 1,45 s ainda não abre', await aberto(), null);
await espera(700); ok('mouse parado 1,75 s abre', await aberto(), 'cena-caixa');
await esc(); await mouse('mouseMoved', cx + 2, cy); await espera(2300); ok('não reabre em seguida', await aberto(), null);
await longe(); await mouse('mouseMoved', cx, cy); await espera(2100); ok('saiu e voltou: abre de novo', await aberto(), 'cena-caixa'); await esc();
await longe(); await mouse('mouseMoved', cx, cy); await espera(900); await longe(); await espera(1500); ok('passar por cima e sair não abre', await aberto(), null);
await js(`scrollTo({top:document.querySelector('${cartao('cena-caixa')}').getBoundingClientRect().top+scrollY-880,behavior:'instant'});addEventListener('pointermove',e=>{ultimo=[e.screenX,e.screenY]},true)`); await mouse('mouseMoved', 300, 500); await espera(100);
await js(`document.querySelector('${cartao('cena-caixa')}').scrollIntoView({block:'center',behavior:'instant'})`); 
// Depois de rolar, o Chrome manda um movimento sem o mouse ter saído do lugar. Aqui ele é imitado.
await espera(300); await js(`document.querySelector('${cartao('cena-caixa')}').dispatchEvent(new PointerEvent('pointermove',{bubbles:true,pointerType:'mouse',screenX:ultimo[0],screenY:ultimo[1]}))`); await espera(2300); ok('rolar a página com o mouse parado não abre', await aberto(), null);

// Teclado: Enter abre, Tab fica preso dentro, Esc devolve.
await longe(); await js(`document.querySelector('[aria-controls=cadence]').focus()`);
await tecla('Enter', 'Enter', 13, { text: '\r' }); await espera(600); ok('Enter abre com o foco no X', [await aberto(), await foco()], ['cadence', 'fecha']);
let escapou = false; for (let i = 0; i < 8; i++) { await tecla('Tab', 'Tab', 9); escapou ||= await js(`document.activeElement!==document.body&&!document.activeElement.closest('dialog')`); }
ok('Tab não sai do balão', escapou, false); await esc(); ok('Esc devolve o foco ao cartão', [await aberto(), await foco()], [null, 'cadence']);

// Celular.
await pagina(390, 844, true);
ok('390 px: sem rolagem lateral', await js(`(scrollTo(9999,0),[document.documentElement.scrollWidth<=390,scrollX])`), [true, 0]);
// O body corta o que passa da largura, então a rolagem sozinha não acusaria texto ou cartão cortado.
ok('390 px: nada cortado na lateral', await js(`[...document.querySelectorAll('.barra a:not(.some), h1, h2, .cartao, .bt, .retrato, .ramos, main p, .ferramentas li, .fim li')].filter(e=>!e.closest('dialog')&&!e.parentElement.closest('.ramos')).filter(e=>{const r=e.getBoundingClientRect();return r.right>391||r.left< -1}).map(e=>e.tagName+'.'+e.className)`), []);
ok('390 px: nome e + inteiros dentro de cada cartão', await js(`[...document.querySelectorAll('.cartao')].filter(c=>{const k=c.getBoundingClientRect();return [...c.querySelectorAll('h3,p,.mais,.fer li')].some(e=>{const r=e.getBoundingClientRect();return r.right>k.right-8||r.bottom>k.bottom-8||r.left<k.left+8})}).map(c=>c.querySelector('button').getAttribute('aria-controls'))`), []);
for (const id of ids) {
  const [x, y] = await centro(cartao(id));
  const toque = async (px, py) => { await cmd('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: px, y: py }] }); await cmd('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); await espera(800); };
  await toque(x, y);
  const visto = [await aberto(), await js(`(()=>{const d=document.querySelector('dialog[open]');if(!d)return false;const r=d.getBoundingClientRect();return d.scrollWidth<=d.clientWidth&&r.left>=0&&r.right<=390&&r.top>=0&&r.bottom<=innerHeight})()`)];
  await toque(...await centro(`#${id} .fecha`));
  ok(`${id}: toque abre, cabe na tela e o X fecha`, [...visto, await aberto()], [id, true, null]);
}

// Quem pede menos movimento vê o balão abrir e fechar na hora.
await cmd('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
await pagina(1440, 900, false);
ok('menos movimento: abre na hora', await js(`(async()=>{document.querySelector('[aria-controls=cena-cafe]').click();await new Promise(r=>setTimeout(r,60));const d=document.querySelector('#cena-cafe');return [getComputedStyle(d).transform,getComputedStyle(d.querySelector('img')).animationName]})()`), ['none', 'none']);
await esc(); ok('menos movimento: Esc fecha', await aberto(), null);
for (const w of [320, 360]) { await pagina(w, 700, true); ok(`tela de ${w} não estoura para o lado`, await js('document.documentElement.scrollWidth'), w); }
// Topo em cápsula: cabe em qualquer largura, nas três famílias de página, e acompanha a rolagem.
const entrada = new URL(url).pathname;
for (const p of ['', 'cadence/', 'demos/metal/']) for (const w of [320, 360, 390, 768, 1024, 1440]) {
  await cmd('Emulation.setDeviceMetricsOverride', { width: w, height: 760, deviceScaleFactor: 1, mobile: w < 700 });
  await cmd('Page.navigate', { url: new URL(entrada + p, url).href }); await espera(450);
  ok(`cápsula em ${entrada}${p} com ${w} px`, await js(`(()=>{const b=document.querySelector('.barra').getBoundingClientRect(),l=[...document.querySelectorAll('.barra a')].map(a=>a.getBoundingClientRect()).filter(r=>r.width);return {dentro:b.left>=6&&b.right<=innerWidth-6,meio:Math.abs(b.left+b.right-document.documentElement.clientWidth)<3,links:l.length>=3&&l.every((r,i)=>r.height>=40&&r.left>=b.left&&r.right<=b.right&&(!i||r.left>=l[i-1].right-.5)),umaLinha:b.height<=64}})()`), { dentro: true, meio: true, links: true, umaLinha: true });
}
// Pedido do Gabriel (27/12/2026): no celular os itens do topo estavam grudados.
await pagina(390, 844, true);
ok('390 px: topo com respiro (20 px entre os itens, 12 até o botão)', await js(`(()=>{const v=[...document.querySelectorAll('.barra nav > a')].filter(a=>a.offsetWidth).map(a=>{const r=a.getBoundingClientRect(),p=a.classList.contains('principal')?0:parseFloat(getComputedStyle(a).paddingLeft);return [r.left+p,r.right-p]}),d=v.slice(1).map((x,i)=>x[0]-v[i][1]);return d.length===4&&d.slice(0,-1).every(x=>x>=20)&&d.at(-1)>=12})()`), true);
for (const w of [390, 1440]) {
  await pagina(w, 844, w < 700); ok(`cápsula em ${w}: no alto da página, nada marcado`, await js(`document.querySelectorAll('.barra [aria-current]').length`), 0);
  for (const s of ['projetos', 'demos', 'experiencia', 'contato']) { await js(`document.querySelector('#${s}').scrollIntoView({behavior:'instant'})`); await espera(700); ok(`cápsula em ${w}: marca ${s} e segue no alto`, await js(`[document.querySelector('.barra [aria-current]')?.getAttribute('href'),Math.round(document.querySelector('.barra').getBoundingClientRect().top)<=20]`), ['#' + s, true]); }
}
ok('nenhum erro nem bloqueio da CSP', erros, []);
console.log(ruim ? `${ruim} reprovaram` : 'todos passaram');
process.exit(ruim ? 1 : 0);
