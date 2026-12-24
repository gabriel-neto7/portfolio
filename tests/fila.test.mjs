// Testes da regra da janela deslizante (site/js/fila.js), a mesma do Throttle.
import test from 'node:test';
import assert from 'node:assert/strict';
import { decidir, LIMITE, JANELA_MS } from '../site/js/fila.js';
import { ler } from './util.mjs';

test('libera até o limite dentro da janela e bloqueia a próxima', () => {
  const log = [];
  const r = Array.from({ length: LIMITE + 1 }, (_, i) => decidir(log, 1000 + i * 10));
  assert.deepEqual(r, [...Array(LIMITE).fill(true), false]);
});

test('quando a mais antiga sai da janela, abre uma vaga', () => {
  const log = [];
  for (let i = 0; i < LIMITE; i += 1) decidir(log, i * 100);
  assert.equal(decidir(log, JANELA_MS - 1), false, 'ainda dentro da janela');
  assert.equal(decidir(log, JANELA_MS), true, 'a primeira saiu');
});

test('bloqueadas não ocupam vaga (rajada de 20 libera só o limite)', () => {
  const log = [];
  const passaram = Array.from({ length: 20 }, (_, i) => decidir(log, 5000 + i)).filter(Boolean).length;
  assert.equal(passaram, LIMITE);
  assert.equal(log.length, LIMITE);
});

test('os scripts não usam innerHTML, eval nem rede', () => {
  const codigo = (ler('site/js/fila.js') + ler('site/js/caixa.js')).replace(/^\s*\/\/.*$/gm, '');
  assert.doesNotMatch(codigo, /innerHTML|outerHTML|insertAdjacentHTML|document\.write|eval\(|new Function|fetch\(|XMLHttpRequest|WebSocket|sendBeacon|localStorage|cookie/);
});

test('respeita quem pede menos movimento', () => {
  assert.match(ler('site/js/fila.js'), /prefers-reduced-motion: reduce/);
});

test('o estilo desliga transições e animações para quem pede menos movimento', () => {
  const css = ler('site/css/style.css');
  const bloco = css.slice(css.indexOf('prefers-reduced-motion: reduce'));
  assert.match(bloco, /animation: none !important/);
  assert.match(bloco, /transition: none !important/);
  // Outro !important em transição venceria a regra acima.
  assert.equal((css.match(/transition:[^;]*!important/g) || []).length, 1);
});
