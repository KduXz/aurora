import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile, readdir } from 'node:fs/promises';
import { criarBanco } from './d1.js';

const pasta = new URL('../banco/dados/', import.meta.url);
globalThis.caches = { default: { match: async () => undefined, put: async () => {} } };
const { default: servico } = await import('../api/_worker.js');

function ambiente() {
  return {
    DB: criarBanco(),
    ASSETS: { fetch: async p => {
      const nome = new URL(p.url).pathname.split('/').pop();
      try { return new Response(await readFile(new URL(nome, pasta))); } catch { return new Response('não encontrado', { status: 404 }); }
    } }
  };
}
const chamar = (env, caminho, opcoes) => servico.fetch(new Request('https://demo.example' + caminho, opcoes), env, { waitUntil() {} });

test('todas as bases saem do banco iguais ao que foi gerado', async () => {
  const env = ambiente();
  for (const arquivo of (await readdir(pasta)).filter(a => a.startsWith('reg-'))) {
    const esperado = JSON.parse(await readFile(new URL(arquivo, pasta), 'utf8'));
    const r = await chamar(env, '/api/registros?modulo=' + arquivo.slice(4, -5));
    assert.equal(r.status, 200);
    assert.deepEqual(await r.json(), esperado, arquivo);
  }
});

test('a carga acontece uma vez só', async () => {
  const env = ambiente();
  await chamar(env, '/api/registros?modulo=google');
  const antes = env.DB.contar('registros');
  await chamar(env, '/api/registros?modulo=google');
  assert.equal(env.DB.contar('registros'), antes);
});

test('nenhum método de escrita é aceito', async () => {
  const env = ambiente();
  for (const method of ['POST', 'PUT', 'PATCH', 'DELETE']) assert.equal((await chamar(env, '/api/base', { method })).status, 405, method);
});

test('módulo fora da lista é recusado antes de chegar ao banco', async () => {
  const env = ambiente();
  for (const m of ['', 'usuarios', "x'; DROP TABLE registros; --", '../base']) assert.equal((await chamar(env, '/api/registros?modulo=' + encodeURIComponent(m))).status, 400, m);
});

test('erro do banco não mostra detalhe interno', async () => {
  const env = { ...ambiente(), DB: { prepare() { throw new Error('segredo'); } } };
  const r = await chamar(env, '/api/base');
  assert.equal(r.status, 503);
  assert.ok(!(await r.text()).includes('segredo'));
});

test('as respostas levam os cabeçalhos de segurança', async () => {
  const r = await chamar(ambiente(), '/api/base');
  assert.match(r.headers.get('content-security-policy'), /connect-src 'self'/);
  assert.equal(r.headers.get('x-content-type-options'), 'nosniff');
});
