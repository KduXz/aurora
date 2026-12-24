/* Camada de dados da demonstração.
   Lê a base fictícia (banco próprio, somente leitura) e guarda as mudanças do visitante apenas na memória desta aba.
   A interface chama os mesmos métodos que usaria com um banco de verdade: from().select().eq()… */
(function () {
  'use strict';
  var PAPEIS = { admin: 'heitor.prado@aurora.example', diretor: 'livia.fontes@aurora.example' };
  var CHAVE = 'aurora.demo.papel';
  var tabelas = {}, registros = {}, carregando = {}, ouvintes = [], arquivos = {};
  var base = null, basePronta = null, proximo = 9000000, meses = 0, dias = 0;

  function copia(o) { return o == null ? o : JSON.parse(JSON.stringify(o)); }
  function dois(n) { return (n < 10 ? '0' : '') + n; }
  function iso(d) { return d.getFullYear() + '-' + dois(d.getMonth() + 1) + '-' + dois(d.getDate()); }
  function agora() { return new Date().toISOString(); }
  function ate(t) { var n = agora(); return t > n ? n : t; }
  function papel() { var p = null; try { p = localStorage.getItem(CHAVE); } catch (e) {} return p || window.__papelDemo || null; }
  function eu() { return PAPEIS[papel()] || PAPEIS.admin; }

  /* busca no banco; se ele estiver fora do ar, usa a cópia estática da mesma base */
  function buscar(caminho, copiaEstatica) {
    function estatico() { return fetch(copiaEstatica).then(function (r) { if (!r.ok) throw new Error('Sem conexão com o servidor.'); return r.json(); }); }
    if (window.AURORA_SEM_BANCO) return estatico();
    return fetch(caminho).then(function (r) {
      if (!r.ok || !/json/.test(r.headers.get('content-type') || '')) throw new Error('banco indisponível');
      return r.json();
    }).catch(estatico);
  }

  /* a base foi gravada em uma data fixa: aqui ela anda junto com o calendário */
  function andaDias(txt) {
    if (!dias) return txt;
    return txt.replace(/\b(\d{4})-(\d{2})-(\d{2})/g, function (m, a, b, c) { return iso(new Date(+a, +b - 1, +c + dias)); });
  }
  function andaMeses(txt) {
    if (!meses) return txt;
    return txt.replace(/\b(\d{4})-(\d{2})(-(\d{2}))?(?!\d)/g, function (m, a, b, c, d) {
      var t = +a * 12 + (+b - 1) + meses, y = Math.floor(t / 12), n = t % 12;
      if (!d) return y + '-' + dois(n + 1);
      return y + '-' + dois(n + 1) + '-' + dois(Math.min(+d, new Date(y, n + 1, 0).getDate()));
    });
  }
  var ROTINA = { tarefas: 1, comunicados: 1 };
  var CAMPO_DATA = { monitoramento: 'data', retencao: 'data', nps_operacao: 'data', atendimentos: 'data', backlog: 'data', nps_vendas: 'data', pre_vendas: 'envio', reclame_aqui: 'data_manifestacao', casos_reclamacao: 'data', instagram: 'data', ouvidoria: 'data', ordens_servico: 'data_interesse' };

  function iniciar() {
    if (basePronta) return basePronta;
    basePronta = buscar('/api/base', 'dados/base.json').then(function (b) {
      var h = new Date(), a = b.ancora.split('-');
      meses = (h.getFullYear() - a[0]) * 12 + (h.getMonth() - (a[1] - 1));
      dias = Math.round((new Date(h.getFullYear(), h.getMonth(), h.getDate()) - new Date(+a[0], a[1] - 1, +a[2])) / 864e5);
      base = b;
      var cfg = JSON.parse(andaMeses(JSON.stringify(b.config)));
      tabelas.configuracoes = Object.keys(cfg).map(function (k) { return { chave: k, valor: cfg[k] }; });
      tabelas.membros = b.membros;
      tabelas.perfis = b.perfis;
      tabelas.pessoas = b.pessoas;
      tabelas.presenca = JSON.parse(andaDias(JSON.stringify(b.presenca)));
      tabelas.ciencia = b.ciencia;
      tabelas.mensagens = JSON.parse(andaDias(JSON.stringify(b.mensagens)));
      tabelas.historico = JSON.parse(andaDias(JSON.stringify(b.historico))).filter(function (h) { return h.em < agora(); });
    });
    return basePronta;
  }

  function carregarModulo(m) {
    if (registros[m]) return Promise.resolve();
    if (carregando[m]) return carregando[m];
    return carregando[m] = iniciar().then(function () {
      if (!base.modulos[m]) { registros[m] = []; return; }
      return buscar('/api/registros?modulo=' + encodeURIComponent(m), 'dados/reg-' + m + '.json').then(function (L) {
        var t = JSON.stringify(L), limite = iso(new Date()), campo = CAMPO_DATA[m];
        t = ROTINA[m] ? andaDias(t) : andaMeses(t);
        registros[m] = JSON.parse(t).map(function (x) {
          if (ROTINA[m]) x[2] = String((x[3].prazo || x[3].data || x[2])).slice(0, 7);
          return { id: x[0], modulo: x[1], competencia: x[2], dados: x[3], criado_por: x[4], criado_em: ate(x[5]), atualizado_por: x[4], atualizado_em: ate(x[5]) };
        }).filter(function (r) { return !campo || String(r.dados[campo] || '').slice(0, 10) <= limite; });
      });
    });
  }

  function anotar(acao, antes, depois) {
    var r = depois || antes;
    (tabelas.historico = tabelas.historico || []).push({ id: proximo++, registro_id: r.id, modulo: r.modulo, competencia: r.competencia, acao: acao, antes: antes ? copia(antes.dados) : null, depois: depois ? copia(depois.dados) : null, por: eu(), em: agora() });
  }
  function avisar(tipo, tabela, linha) {
    ouvintes.forEach(function (o) { if (o.tabela === tabela && (o.evento === '*' || o.evento === tipo)) setTimeout(function () { o.fn({ eventType: tipo, new: copia(linha) }); }, 0); });
  }

  /* resposta automática para mostrar a conversa em tempo real */
  var FALAS = ['Combinado, obrigado pelo aviso.', 'Vi aqui. Respondo com calma daqui a pouco.', 'Perfeito, pode seguir.', 'Boa! Já anotei na rotina.'];
  function responder(m) {
    if (!/^dm:/.test(m.canal)) return;
    var outro = m.canal.slice(3).split('|').filter(function (e) { return e !== eu(); })[0], p = (tabelas.pessoas || []).filter(function (x) { return x.dados.email === outro; })[0];
    if (!p) return;
    setTimeout(function () {
      var r = { id: proximo++, canal: m.canal, autor: outro, nome: p.dados.nome, texto: FALAS[proximo % FALAS.length] + ' (resposta automática da demonstração)', em: agora(), extra: null, editado: null, excluido: null };
      tabelas.mensagens.push(r); avisar('INSERT', 'mensagens', r);
    }, 1600);
  }

  /* ---------- consulta encadeada ---------- */
  var UNICO = { configuracoes: 'chave', membros: 'email', perfis: 'email', pessoas: 'id', presenca: 'email' };
  function valor(l, campo) {
    var p = campo.split(/->>?/), v = l;
    for (var i = 0; i < p.length; i++) { if (v == null) return null; v = v[p[i]]; }
    return v === undefined ? null : v;
  }
  function Consulta(t) { this.t = t === 'registros_convidado' ? 'registros' : t; this.op = 'select'; this.f = []; this.o = []; this.igual = {}; }
  Consulta.prototype = {
    select: function (c, x) { if (x && x.head) this.so_contar = 1; return this; },
    insert: function (v) { this.op = 'insert'; this.v = v; return this; },
    update: function (v) { this.op = 'update'; this.v = v; return this; },
    upsert: function (v) { this.op = 'upsert'; this.v = v; return this; },
    delete: function () { this.op = 'delete'; return this; },
    eq: function (c, v) { this.igual[c] = v; this.f.push(function (l) { return String(valor(l, c)) === String(v); }); return this; },
    neq: function (c, v) { this.f.push(function (l) { return String(valor(l, c)) !== String(v); }); return this; },
    in: function (c, L) { L = L.map(String); this.f.push(function (l) { return L.indexOf(String(valor(l, c))) >= 0; }); return this; },
    is: function (c, v) { this.f.push(function (l) { return valor(l, c) === v; }); return this; },
    gte: function (c, v) { this.f.push(function (l) { return valor(l, c) >= v; }); return this; },
    lte: function (c, v) { this.f.push(function (l) { return valor(l, c) <= v; }); return this; },
    like: function (c, v) { var r = new RegExp('^' + v.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/%/g, '.*').replace(/_/g, '.') + '$'); this.f.push(function (l) { return r.test(String(valor(l, c))); }); return this; },
    order: function (c, x) { this.o.push([c, x && x.ascending === false ? -1 : 1]); return this; },
    limit: function (n) { this.ate = [0, n - 1]; return this; },
    range: function (a, b) { this.ate = [a, b]; return this; },
    single: function () { this.um = 1; return this; },
    maybeSingle: function () { this.um = 2; return this; },
    abortSignal: function () { return this; },
    fonte: function () {
      var me = this;
      if (this.t !== 'registros') return iniciar().then(function () { return tabelas[me.t] = tabelas[me.t] || []; });
      var m = this.igual.modulo || (this.v && !Array.isArray(this.v) && this.v.modulo) || (Array.isArray(this.v) && this.v[0] && this.v[0].modulo);
      return (m ? carregarModulo(m) : iniciar()).then(function () { return m ? registros[m] : [].concat.apply([], Object.keys(registros).map(function (k) { return registros[k]; })); });
    },
    rodar: function () {
      var me = this, reg = this.t === 'registros', passa = function (l) { return me.f.every(function (f) { return f(l); }); };
      return this.fonte().then(function (L) {
        var saida;
        if (me.op === 'insert' || me.op === 'upsert') {
          saida = [].concat(me.v).map(function (v) {
            v = copia(v); var k = UNICO[me.t], ja = k && L.filter(function (l) { return l[k] === v[k]; })[0];
            if (ja) { Object.assign(ja, v); avisar('UPDATE', me.t, ja); return ja; }
            if (v.id == null && !k) v.id = proximo++;
            if (reg) { v.criado_por = v.atualizado_por = eu(); v.criado_em = v.atualizado_em = agora(); anotar('criou', null, v); }
            if (me.t === 'mensagens') { v.em = agora(); v.extra = v.extra || null; v.editado = v.excluido = null; responder(v); }
            (reg ? (registros[v.modulo] = registros[v.modulo] || []) : L).push(v); avisar('INSERT', me.t, v); return v;
          });
        } else if (me.op === 'update') {
          saida = L.filter(passa); saida.forEach(function (l) { var a = copia(l); Object.assign(l, copia(me.v)); if (reg) { l.atualizado_por = eu(); l.atualizado_em = agora(); anotar('editou', a, l); } avisar('UPDATE', me.t, l); });
        } else if (me.op === 'delete') {
          saida = L.filter(passa); saida.forEach(function (l) { var A = reg ? registros[l.modulo] : L, i = A.indexOf(l); if (i >= 0) A.splice(i, 1); if (reg) anotar('excluiu', l, null); });
        } else {
          saida = L.filter(passa);
          if (me.o.length) saida = saida.slice().sort(function (a, b) { for (var i = 0; i < me.o.length; i++) { var c = me.o[i][0], x = valor(a, c), y = valor(b, c); if (x !== y) return (x > y ? 1 : -1) * me.o[i][1]; } return 0; });
        }
        var total = saida.length;
        if (me.ate) saida = saida.slice(me.ate[0], me.ate[1] + 1);
        if (me.so_contar) return { data: null, count: total, error: null };
        if (me.um) return saida.length ? { data: copia(saida[0]), error: null } : { data: null, error: me.um === 1 ? { code: 'PGRST116', message: 'Registro não encontrado' } : null };
        return { data: copia(saida), count: total, error: null };
      }).catch(function (e) { return { data: null, count: 0, error: { message: e.message || String(e) } }; });
    },
    then: function (a, b) { return this.rodar().then(a, b); },
    catch: function (b) { return this.rodar().catch(b); }
  };

  /* ---------- funções do banco ---------- */
  function pessoaEu() { return tabelas.pessoas.filter(function (p) { return p.dados.email === eu(); })[0]; }
  var FUNCOES = {
    meu_papel: function () { return papel() in PAPEIS ? papel() : null; },
    resumo: function () {
      var c = {}, nomes = Object.keys(base.modulos), t = JSON.parse(andaMeses(JSON.stringify(base.resumo)));
      t.forEach(function (r) { if (!registros[r[0]]) c[r[0] + '|' + r[1]] = r[2]; });
      Object.keys(registros).forEach(function (m) { registros[m].forEach(function (r) { var k = m + '|' + r.competencia; c[k] = (c[k] || 0) + 1; }); });
      return Object.keys(c).map(function (k) { var p = k.split('|'); return { modulo: p[0], competencia: p[1], total: c[k] }; });
    },
    nomes_usados: function () { return (base.nomes || []).map(function (x) { return { v: x[0], n: x[1] }; }); },
    importar_registros: function (a) {
      var m = a.p_modulo;
      return carregarModulo(m).then(function () {
        if (a.p_substituir) { var alvo = [].concat(a.p_substituir === true ? a.p_registros.map(function (r) { return r.competencia || r.c; }) : a.p_substituir); registros[m] = registros[m].filter(function (r) { return alvo.indexOf(r.competencia) < 0; }); }
        a.p_registros.forEach(function (r) { registros[m].push({ id: proximo++, modulo: m, competencia: r.competencia || r.c, dados: copia(r.dados || r.d || r), criado_por: eu(), criado_em: agora(), atualizado_por: eu(), atualizado_em: agora() }); });
        return a.p_registros.length;
      });
    },
    alterar_meu_ramal: function (a) { var p = pessoaEu(); if (p) p.dados.ramal = a.p_ramal; return true; },
    corrigir_email: function (a) { ['membros', 'perfis', 'presenca'].forEach(function (t) { tabelas[t].forEach(function (l) { if (l.email === a.p_antigo) l.email = a.p_novo; }); }); return true; },
    liberar_todos: function () { return 0; },
    importar_pessoas: function (a) { (a.p || []).forEach(function (x) { var d = copia(x); tabelas.pessoas.push({ id: d.id || 'p-' + proximo++, dados: d }); }); return (a.p || []).length; }
  };

  /* ---------- acesso, arquivos e tempo real ---------- */
  function sessao() { var p = papel(); return p in PAPEIS ? { user: { id: 'visitante', email: PAPEIS[p] } } : null; }
  var ok = function (d) { return Promise.resolve({ data: d, error: null }); };
  var cliente = {
    from: function (t) { return new Consulta(t); },
    rpc: function (n, a) {
      var p = iniciar().then(function () { return FUNCOES[n] ? FUNCOES[n](a || {}) : null; }).then(function (d) { return { data: d, error: null }; }, function (e) { return { data: null, error: { message: e.message } }; });
      return p;
    },
    auth: {
      getSession: function () { return ok({ session: sessao() }); },
      onAuthStateChange: function () { return { data: { subscription: { unsubscribe: function () {} } } }; },
      signInWithPassword: function () { return ok({ session: sessao() }); },
      signInWithOtp: function () { return ok({}); }, verifyOtp: function () { return ok({ session: sessao() }); }, updateUser: function () { return ok({}); },
      signOut: function () { try { localStorage.removeItem(CHAVE); } catch (e) {} window.__papelDemo = null; return ok({}); }
    },
    storage: { from: function () {
      return {
        upload: function (p, f, o) { arquivos[p] = URL.createObjectURL(f instanceof Blob ? f : new Blob([f], { type: (o || {}).contentType })); return ok({ path: p }); },
        createSignedUrl: function (p) { return arquivos[p] ? ok({ signedUrl: arquivos[p] }) : Promise.resolve({ data: null, error: { message: 'Arquivo não encontrado' } }); },
        createSignedUrls: function (L) { return ok(L.map(function (p) { return { path: p, signedUrl: arquivos[p] || null }; })); },
        remove: function (L) { L.forEach(function (p) { delete arquivos[p]; }); return ok([]); }
      };
    } },
    channel: function () { var c = { on: function (t, o, fn) { ouvintes.push({ tabela: o.table, evento: o.event, fn: fn }); return c; }, subscribe: function () { return c; }, unsubscribe: function () {} }; return c; },
    removeChannel: function () {}
  };
  window.auroraEntrar = function (p) { window.__papelDemo = p; try { localStorage.setItem(CHAVE, p); } catch (e) {} };
  window.banco = { conectar: function () { return cliente; } };
})();
