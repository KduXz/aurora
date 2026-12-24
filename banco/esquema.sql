-- Cloudflare D1 (SQLite). O serviço cria estas tabelas sozinho na primeira visita.
CREATE TABLE IF NOT EXISTS registros (
  modulo TEXT NOT NULL,        -- ouvidoria, retencao, tarefas…
  id INTEGER NOT NULL,
  competencia TEXT NOT NULL,   -- mês do registro, no formato 2026-12
  dados TEXT NOT NULL,         -- campos do módulo, em JSON
  criado_por TEXT,
  criado_em TEXT,
  PRIMARY KEY (modulo, id)
) WITHOUT ROWID;

-- pessoas, ramais, metas, conversas e configurações
CREATE TABLE IF NOT EXISTS documentos (chave TEXT PRIMARY KEY, valor TEXT NOT NULL);

-- o que já foi carregado, e em qual versão
CREATE TABLE IF NOT EXISTS carga (item TEXT PRIMARY KEY, versao TEXT NOT NULL);
