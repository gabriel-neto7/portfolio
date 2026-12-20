// Funções de apoio dos testes (sem bibliotecas de fora).
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

export const RAIZ = join(dirname(fileURLToPath(import.meta.url)), '..');
export const SITE = join(RAIZ, 'site');
export const ler = (caminho) => readFileSync(join(RAIZ, caminho), 'utf8');

// Lista todos os arquivos de uma pasta, sem entrar em .git e node_modules.
export function listarArquivos(pasta = RAIZ) {
  const saida = [];
  for (const nome of readdirSync(pasta)) {
    if (nome === '.git' || nome === 'node_modules') continue;
    const caminho = join(pasta, nome);
    if (statSync(caminho).isDirectory()) saida.push(...listarArquivos(caminho));
    else saida.push(caminho);
  }
  return saida;
}

// Lê largura e altura de um arquivo WebP e diz se ele tem metadados (EXIF/XMP).
export function infoWebp(caminho) {
  const b = readFileSync(caminho);
  if (b.toString('ascii', 0, 4) !== 'RIFF' || b.toString('ascii', 8, 12) !== 'WEBP') {
    throw new Error(`${caminho} não é WebP`);
  }
  let largura = 0;
  let altura = 0;
  const pedacos = [];
  for (let i = 12; i + 8 <= b.length;) {
    const tipo = b.toString('ascii', i, i + 4);
    const tam = b.readUInt32LE(i + 4);
    const dados = i + 8;
    pedacos.push(tipo);
    if (tipo === 'VP8 ' && !largura) {
      largura = b.readUInt16LE(dados + 6) & 0x3fff;
      altura = b.readUInt16LE(dados + 8) & 0x3fff;
    } else if (tipo === 'VP8L' && !largura) {
      const bits = b.readUInt32LE(dados + 1);
      largura = (bits & 0x3fff) + 1;
      altura = ((bits >> 14) & 0x3fff) + 1;
    } else if (tipo === 'VP8X') {
      largura = b.readUIntLE(dados + 4, 3) + 1;
      altura = b.readUIntLE(dados + 7, 3) + 1;
    }
    i = dados + tam + (tam % 2);
  }
  return { largura, altura, temMetadados: pedacos.includes('EXIF') || pedacos.includes('XMP ') };
}
