// Refaz em JavaScript a conta de cada consulta e compara com o que o SQL devolveu.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { DatabaseSync } from 'node:sqlite';

const banco = new URL('../banco/', import.meta.url);
const ler = nome => readFile(new URL(nome, banco), 'utf8');
const MODULOS = ['nps_vendas', 'ligacoes', 'atendimentos', 'nps_operacao', 'backlog', 'retencao'];
const base = {};
const db = new DatabaseSync(':memory:');
db.exec(await ler('esquema.sql'));
const gravar = db.prepare('INSERT INTO registros (id, modulo, competencia, dados, criado_por, criado_em) VALUES (?, ?, ?, ?, ?, ?)');
for (const m of MODULOS) {
  base[m] = JSON.parse(await ler(`dados/reg-${m}.json`)).map(([id, modulo, mes, dados, por, em]) => {
    gravar.run(id, modulo, mes, JSON.stringify(dados), por, em);
    return { mes, ...dados };
  });
}
const partes = (await ler('consultas.sql')).split(/^-- nome: (\w+)$/m).slice(1);
const SQL = Object.fromEntries(partes.filter((_, i) => i % 2 === 0).map((nome, i) => [nome, partes[i * 2 + 1]]));
const rodar = nome => db.prepare(SQL[nome]).all().map(l => ({ ...l }));
const perto = (a, b, onde) => assert.ok(Math.abs(a - b) <= 0.1001, `${onde}: ${a} e ${b}`);
const agrupar = (lista, chave) => Map.groupBy(lista, chave);

test('nps_por_mes', () => {
  const meses = agrupar(base.nps_vendas.filter(r => r.nota != null), r => r.mes);
  const linhas = rodar('nps_por_mes');
  assert.equal(linhas.length, meses.size);
  let anterior = null;
  for (const l of linhas) {
    const notas = meses.get(l.competencia).map(r => r.nota);
    const nps = 100 * (notas.filter(n => n >= 9).length - notas.filter(n => n <= 6).length) / notas.length;
    assert.equal(l.respostas, notas.length);
    perto(l.nps, nps, l.competencia);
    if (anterior === null) assert.equal(l.variacao, null); else perto(l.variacao, nps - anterior, l.competencia);
    anterior = nps;
  }
});

test('abandono_por_fila', () => {
  const filas = agrupar(base.ligacoes, r => r.fila);
  const linhas = rodar('abandono_por_fila');
  assert.equal(linhas.length, filas.size);
  for (const l of linhas) {
    const soma = c => filas.get(l.fila).reduce((t, r) => t + r[c], 0);
    assert.equal(l.atendidas, soma('atendidas'));
    assert.equal(l.perdidas, soma('desistentes'));
    perto(l.abandono, 100 * l.perdidas / (l.atendidas + l.perdidas), l.fila);
  }
});

test('espera_por_mes usa a mediana e mostra a média ao lado', () => {
  const meses = agrupar(base.atendimentos.filter(r => r.tme != null), r => r.mes);
  for (const l of rodar('espera_por_mes')) {
    const t = meses.get(l.competencia).map(r => r.tme).sort((a, b) => a - b), n = t.length;
    const mediana = (t[Math.floor((n - 1) / 2)] + t[Math.floor(n / 2)]) / 2;
    assert.equal(l.atendimentos, n);
    perto(l.mediana_min, mediana / 60, l.competencia);
    perto(l.media_min, t.reduce((a, b) => a + b, 0) / n / 60, l.competencia);
  }
});

test('volume_e_satisfacao não multiplica linhas no JOIN', () => {
  const volume = agrupar(base.atendimentos, r => r.atendente), opiniao = agrupar(base.nps_operacao, r => r.atendente);
  for (const l of rodar('volume_e_satisfacao')) {
    const o = opiniao.get(l.atendente);
    assert.equal(l.atendimentos, volume.get(l.atendente).length);
    assert.equal(l.avaliacoes, o.length);
    perto(l.positivas, 100 * o.filter(r => r.fase === 'Avaliação Positiva').length / o.length, l.atendente);
  }
});

test('fila_parada_por_faixa cobre todos os casos do último mês', () => {
  const mes = base.backlog.map(r => r.mes).sort().at(-1);
  const linhas = rodar('fila_parada_por_faixa');
  assert.equal(linhas.reduce((t, l) => t + l.casos, 0), base.backlog.filter(r => r.mes === mes).length);
  assert.ok(Math.abs(linhas.reduce((t, l) => t + l.parte, 0) - 100) < 0.2);
});

test('motivos_de_saida traz no máximo três por mês, em ordem', () => {
  const linhas = rodar('motivos_de_saida');
  for (const [mes, L] of agrupar(linhas, l => l.competencia)) {
    assert.ok(L.length <= 3);
    const casos = base.retencao.filter(r => r.mes === mes);
    for (const l of L) assert.equal(l.casos, casos.filter(r => r.motivo === l.motivo).length);
    assert.deepEqual(L.map(l => l.casos), L.map(l => l.casos).sort((a, b) => b - a));
  }
});
