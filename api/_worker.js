/* API da demonstração (Cloudflare Pages + D1).
   - Só responde GET. Não existe rota que grave o que o visitante faz.
   - As consultas usam parâmetros; o módulo pedido é conferido em uma lista fechada.
   - Respostas iguais ficam guardadas na borda, então visitas repetidas não consultam o banco.
   - Na primeira visita, o banco vazio é preenchido com a base fictícia que vai junto com o site. */
const MODULOS = ['monitoramento', 'retencao', 'ligacoes', 'nps_operacao', 'atendimentos', 'backlog', 'nps_vendas', 'pre_vendas', 'reclame_aqui', 'casos_reclamacao', 'google', 'instagram', 'ouvidoria', 'ordens_servico', 'premiacao', 'tarefas', 'comunicados', 'escala'];
const VERSAO = '868fe180';
const SEGURANCA = {
  'content-security-policy': "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; connect-src 'self' data: blob:; worker-src 'self' blob:; frame-src 'self' blob:; media-src 'self' blob:; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'",
  'x-content-type-options': 'nosniff', 'x-frame-options': 'DENY', 'referrer-policy': 'no-referrer',
  'permissions-policy': 'camera=(), geolocation=(), payment=(), usb=()', 'strict-transport-security': 'max-age=31536000; includeSubDomains', 'cross-origin-opener-policy': 'same-origin'
};

function resposta(corpo, status = 200, cache = 'no-store') {
  return new Response(corpo, { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': cache, ...SEGURANCA } });
}

async function preparar(env) {
  await env.DB.batch([
    env.DB.prepare('CREATE TABLE IF NOT EXISTS registros (modulo TEXT NOT NULL, id INTEGER NOT NULL, competencia TEXT NOT NULL, dados TEXT NOT NULL, criado_por TEXT, criado_em TEXT, PRIMARY KEY (modulo, id)) WITHOUT ROWID'),
    env.DB.prepare('CREATE TABLE IF NOT EXISTS documentos (chave TEXT PRIMARY KEY, valor TEXT NOT NULL)'),
    env.DB.prepare('CREATE TABLE IF NOT EXISTS carga (item TEXT PRIMARY KEY, versao TEXT NOT NULL)')
  ]);
}

async function carregado(env, item) {
  try { const l = await env.DB.prepare('SELECT versao FROM carga WHERE item = ?').bind(item).first(); return !!l && l.versao === VERSAO; }
  catch (e) { await preparar(env); return false; }
}

async function arquivo(env, origem, nome) {
  const r = await env.ASSETS.fetch(new Request(new URL('/dados/' + nome + '.json', origem)));
  if (!r.ok) throw new Error('base ausente');
  return r.text();
}

async function semear(env, origem, modulo) {
  const texto = await arquivo(env, origem, 'reg-' + modulo);
  const partes = [];
  if (texto.length < 900000) partes.push(texto);
  else { const L = JSON.parse(texto); for (let i = 0; i < L.length; i += 3000) partes.push(JSON.stringify(L.slice(i, i + 3000))); }
  await env.DB.batch([
    env.DB.prepare('DELETE FROM registros WHERE modulo = ?').bind(modulo),
    ...partes.map(p => env.DB.prepare("INSERT INTO registros (id, modulo, competencia, dados, criado_por, criado_em) SELECT json_extract(value,'$[0]'), json_extract(value,'$[1]'), json_extract(value,'$[2]'), json_extract(value,'$[3]'), json_extract(value,'$[4]'), json_extract(value,'$[5]') FROM json_each(?)").bind(p)),
    env.DB.prepare('INSERT OR REPLACE INTO carga (item, versao) VALUES (?, ?)').bind(modulo, VERSAO)
  ]);
}

async function registros(env, origem, modulo) {
  if (!MODULOS.includes(modulo)) return resposta('{"erro":"módulo desconhecido"}', 400);
  if (!(await carregado(env, modulo))) await semear(env, origem, modulo);
  const partes = []; let ultimo = 0;
  for (let i = 0; i < 20; i++) {
    const l = await env.DB.prepare('SELECT json_group_array(json_array(id, modulo, competencia, json(dados), criado_por, criado_em)) AS j, COUNT(*) AS n, MAX(id) AS u FROM (SELECT * FROM registros WHERE modulo = ? AND id > ? ORDER BY id LIMIT 2500)').bind(modulo, ultimo).first();
    if (!l.n) break;
    partes.push(l.j.slice(1, -1)); ultimo = l.u;
    if (l.n < 2500) break;
  }
  return resposta('[' + partes.join(',') + ']', 200, 'public, max-age=3600');
}

async function base(env, origem) {
  if (!(await carregado(env, 'base'))) {
    const texto = await arquivo(env, origem, 'base');
    await env.DB.batch([
      env.DB.prepare('INSERT OR REPLACE INTO documentos (chave, valor) VALUES (?, ?)').bind('base', texto),
      env.DB.prepare('INSERT OR REPLACE INTO carga (item, versao) VALUES (?, ?)').bind('base', VERSAO)
    ]);
    return resposta(texto);
  }
  const l = await env.DB.prepare('SELECT valor FROM documentos WHERE chave = ?').bind('base').first();
  return resposta(l.valor, 200, 'public, max-age=3600');
}

export default {
  async fetch(pedido, env, contexto) {
    const u = new URL(pedido.url);
    if (pedido.method !== 'GET' && pedido.method !== 'HEAD') return resposta('{"erro":"somente leitura"}', 405);
    if (u.pathname.startsWith('/api/')) {
      if (!env.DB) return resposta('{"erro":"banco não configurado"}', 503);
      try {
        const modulo = u.searchParams.get('modulo') || '';
        const chave = new Request(u.origin + u.pathname + (u.pathname === '/api/registros' ? '?modulo=' + encodeURIComponent(modulo) + '&' : '?') + 'versao=' + VERSAO );
        const guardada = await caches.default.match(chave);
        if (guardada) return guardada;
        let r;
        if (u.pathname === '/api/base') r = await base(env, u.origin);
        else if (u.pathname === '/api/registros') r = await registros(env, u.origin, modulo);
        else return resposta('{"erro":"rota desconhecida"}', 404);
        if (r.status === 200 && /max-age/.test(r.headers.get('cache-control'))) contexto.waitUntil(caches.default.put(chave, r.clone()));
        return r;
      } catch (e) { return resposta('{"erro":"banco indisponível"}', 503); }
    }
    const r = await env.ASSETS.fetch(pedido), h = new Headers(r.headers);
    for (const k in SEGURANCA) h.set(k, SEGURANCA[k]);
    return new Response(r.body, { status: r.status, headers: h });
  }
};
