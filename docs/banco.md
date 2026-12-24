# Banco de dados

Como os dados estão guardados, por que foi feito assim e o que mudaria em um sistema de produção.

## Modelo

| Tabela | Guarda | Chave |
|---|---|---|
| `registros` | Os 18 módulos (ligações, atendimentos, tarefas…), um registro por linha | `(modulo, id)` |
| `documentos` | Pessoas, metas e configurações | `chave` |
| `carga` | Qual versão da base já foi carregada | `item` |

Cada módulo tem campos diferentes, então eles ficam em `dados`, em JSON. As colunas usadas para filtrar e ordenar ficam fora do JSON.

## Decisões

**Chave `(modulo, id)`.** A tela sempre lê um módulo inteiro, em ordem. Com essa chave e `WITHOUT ROWID`, a tabela já fica gravada nessa ordem, e a leitura não precisa de outro índice.

**Página pela chave, não por `OFFSET`.** O serviço pede "os próximos 2.500 depois do último id". Com `OFFSET`, o banco lê e descarta tudo o que veio antes.

| Última página de 203.420 linhas | Plano | Tempo mediano |
|---|---|---|
| `OFFSET` | `USING PRIMARY KEY (modulo=?)` | 19,0 ms |
| `id > ?` | `USING PRIMARY KEY (modulo=? AND id>?)` | 2,2 ms |

Medido em SQLite 3.53, na memória, com o módulo `atendimentos` ampliado 35 vezes. As duas consultas devolvem as mesmas linhas.

**Carga por versão.** A versão é gravada junto com os dados, no mesmo lote. Se algo falhar no meio, nada fica pela metade.

**Parâmetros sempre.** Nenhum valor do visitante entra no texto do SQL, e o módulo pedido passa antes por uma lista fechada.

## Consultas

Em [`banco/consultas.sql`](../banco/consultas.sql). Para ver os resultados:

```
python3 banco/gerar.py
python3 banco/consultar.py
```

| Consulta | Responde | Usa |
|---|---|---|
| `nps_por_mes` | O NPS subiu ou caiu? | CTE, `LAG` |
| `abandono_por_fila` | Onde se perdem mais ligações? | `GROUP BY`, razão de somas |
| `espera_por_mes` | Quanto o cliente espera? | Mediana com `ROW_NUMBER` |
| `volume_e_satisfacao` | Quem atende mais tem nota pior? | `JOIN` de duas partes já agregadas |
| `fila_parada_por_faixa` | O que está parado há mais de um dia? | `CASE`, janela sobre agregado |
| `motivos_de_saida` | Por que os clientes saem? | `ROW_NUMBER` por mês |

A espera mostra por que a conta importa: em novembro, a mediana foi 7,4 minutos e a média, 65,6. Casos acima de 24 horas são 2,4% do total e puxam a média.

A tela conta o mês atual só até hoje. A base vai até o fim do mês, por isso dezembro difere entre as duas.

## Limites, e o que eu faria em produção

O JSON é prático para uma demonstração, mas o banco não confere o que há dentro dele. Em um sistema com gravação, eu usaria PostgreSQL com:

- uma tabela por assunto, com tipos, `NOT NULL` e chaves estrangeiras;
- permissão por linha (*Row Level Security*), para a regra valer mesmo se a tela falhar;
- índices escolhidos a partir de `EXPLAIN ANALYZE`, não por palpite;
- backup automático com teste de restauração.
