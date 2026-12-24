// Testes da cena do caixa (site/js/caixa.js): em que passo a rolagem deixa a cena.
import test from 'node:test';
import assert from 'node:assert/strict';
import { passoDaRolagem } from '../site/js/caixa.js';

test('começa no passo 1 e termina no 4', () => {
  assert.equal(passoDaRolagem(0), 1);
  assert.equal(passoDaRolagem(2), 4);
});

test('rolando para baixo, passa pelos 4 passos em ordem e nunca volta', () => {
  const vistos = [];
  for (let a = 0; a <= 1.5; a += 0.01) vistos.push(passoDaRolagem(a));
  assert.deepEqual([...new Set(vistos)], [1, 2, 3, 4]);
  assert.deepEqual(vistos, [...vistos].sort((x, y) => x - y));
});
