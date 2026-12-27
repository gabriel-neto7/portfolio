// Testes gerais dos scripts e do movimento na página.
import test from 'node:test';
import assert from 'node:assert/strict';
import { ler } from './util.mjs';

test('o script do caixa não usa innerHTML, eval nem rede', () => {
  const codigo = ler('site/js/caixa.js').replace(/^\s*\/\/.*$/gm, '');
  assert.doesNotMatch(codigo, /innerHTML|outerHTML|insertAdjacentHTML|document\.write|eval\(|new Function|fetch\(|XMLHttpRequest|WebSocket|sendBeacon|localStorage|cookie/);
});

test('os scripts da entrada, do carrossel e dos ofícios não escrevem HTML nem falam com fora', () => {
  for (const f of ['entrada', 'ramos', 'oficio']) {
    const codigo = ler(`site/js/${f}.js`).replace(/^\s*\/\/.*$/gm, '');
    assert.doesNotMatch(codigo, /innerHTML|outerHTML|insertAdjacentHTML|document\.write|\beval\(|new Function|XMLHttpRequest|WebSocket|sendBeacon|localStorage|sessionStorage|document\.cookie|https?:/, f);
  }
});

test('o estilo desliga transições e animações para quem pede menos movimento', () => {
  const css = ler('site/css/style.css');
  const bloco = css.slice(css.indexOf('prefers-reduced-motion: reduce'));
  assert.match(bloco, /animation: none !important/);
  assert.match(bloco, /transition: none !important/);
  // Outro !important em transição venceria a regra acima.
  assert.equal((css.match(/transition:[^;]*!important/g) || []).length, 1);
});
