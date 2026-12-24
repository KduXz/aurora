// Imita o banco D1 com o SQLite do próprio Node, para testar o serviço sem internet.
import { DatabaseSync } from 'node:sqlite';

export function criarBanco() {
  const db = new DatabaseSync(':memory:');
  const preparar = (sql, valores = []) => ({
    sql,
    bind: (...v) => preparar(sql, v),
    async first() { return db.prepare(sql).get(...valores) ?? null; },
    async run() { return db.prepare(sql).run(...valores); }
  });
  return {
    prepare: sql => preparar(sql),
    async batch(lista) {
      db.exec('BEGIN');
      try { for (const s of lista) await s.run(); db.exec('COMMIT'); } catch (e) { db.exec('ROLLBACK'); throw e; }
    },
    contar: tabela => db.prepare(`SELECT COUNT(*) AS n FROM ${tabela}`).get().n
  };
}
