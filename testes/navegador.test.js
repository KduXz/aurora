import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import vm from 'node:vm';

const codigo = await readFile(new URL('../navegador/dados.js', import.meta.url), 'utf8');
const pasta = new URL('../banco/dados/', import.meta.url);

// Abre a camada de dados como se fosse o navegador, com o calendário no dia pedido.
function abrir(dia = '2026-12-24T12:00:00', papel = 'admin') {
  const agora = new Date(dia).getTime();
  class Relogio extends Date { constructor(...a) { a.length ? super(...a) : super(agora); } static now() { return agora; } }
  const janela = {
    AURORA_SEM_BANCO: true, Date: Relogio, Blob, URL, setTimeout: f => f(), console,
    localStorage: { getItem: () => papel, setItem() {}, removeItem() {} },
    fetch: async caminho => new Response(await readFile(new URL(caminho.replace('dados/', ''), pasta)))
  };
  janela.window = janela;
  vm.runInNewContext(codigo, janela);
  return janela.banco.conectar();
}

test('filtra, ordena e pagina', async () => {
  const b = abrir();
  const { data } = await b.from('registros').select('*').eq('modulo', 'ouvidoria').eq('competencia', '2026-10').order('id', { ascending: false }).range(0, 1);
  assert.equal(data.length, 2);
  assert.ok(data[0].id > data[1].id);
  assert.ok(data.every(r => r.competencia === '2026-10'));
});

test('criar, alterar e excluir deixam histórico', async () => {
  const b = abrir();
  const { data: novo } = await b.from('registros').insert({ modulo: 'ouvidoria', competencia: '2026-12', dados: { assunto: 'Teste' } }).select().single();
  await b.from('registros').update({ dados: { assunto: 'Teste alterado' } }).eq('id', novo.id);
  await b.from('registros').delete().eq('id', novo.id);
  const { data } = await b.from('historico').select('*').eq('registro_id', novo.id);
  assert.deepEqual([...data].map(h => h.acao), ['criou', 'editou', 'excluiu']);
  assert.equal(data[1].antes.assunto, 'Teste');
});

test('o que a tela recebe é cópia: mexer nela não altera a base', async () => {
  const b = abrir();
  const { data: a } = await b.from('pessoas').select('*');
  a[0].dados.nome = 'Outro nome';
  const { data: c } = await b.from('pessoas').select('*');
  assert.notEqual(c[0].dados.nome, 'Outro nome');
});

test('as datas acompanham o calendário', async () => {
  const b = abrir('2027-03-10T12:00:00');
  const { data: t } = await b.from('registros').select('*').eq('modulo', 'tarefas');
  assert.ok(t.some(r => r.dados.prazo === '2027-03-10'));
  const { data: o } = await b.from('registros').select('*').eq('modulo', 'ouvidoria');
  assert.ok(o.some(r => r.competencia === '2027-03'));
  assert.ok(o.every(r => r.dados.data <= '2027-03-10'), 'nada no futuro');
});

test('sem perfil escolhido não há sessão', async () => {
  const b = abrir(undefined, null);
  assert.equal((await b.auth.getSession()).data.session, null);
  assert.equal((await b.rpc('meu_papel')).data, null);
});
