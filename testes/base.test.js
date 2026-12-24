import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile, readdir } from 'node:fs/promises';

const pasta = new URL('../banco/dados/', import.meta.url);
const textos = await Promise.all((await readdir(pasta)).map(a => readFile(new URL(a, pasta), 'utf8')));

test('todo e-mail usa um domínio reservado para exemplos', () => {
  for (const t of textos) for (const e of t.match(/[\w.+-]+@[\w.-]+/g) ?? []) assert.match(e, /\.example$/);
});
test('todo telefone usa um código de área que não existe', () => {
  for (const t of textos) for (const f of t.match(/\(\d{2}\) ?\d{4,5}-\d{4}/g) ?? []) assert.ok(f.startsWith('(00) 90000-'), f);
});
test('toda pessoa tem gestor cadastrado', () => {
  const { pessoas } = JSON.parse(textos.find(t => t.startsWith('{')));
  const ids = new Set(pessoas.map(p => p.id));
  for (const p of pessoas) if (p.dados.gestor) assert.ok(ids.has(p.dados.gestor), p.id);
});
