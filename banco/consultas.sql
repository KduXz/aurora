-- Consultas de análise sobre a base fictícia (SQLite).
-- Para rodar: python3 banco/gerar.py && python3 banco/consultar.py
-- Cada bloco começa com "-- nome:" e é conferido em testes/consultas.test.js.

-- nome: nps_por_mes
-- NPS = % de promotores (9 e 10) menos % de detratores (0 a 6), com a variação contra o mês anterior.
WITH respostas AS (
  SELECT competencia, json_extract(dados, '$.nota') AS nota
  FROM registros
  WHERE modulo = 'nps_vendas' AND json_extract(dados, '$.nota') IS NOT NULL
), mes AS (
  SELECT competencia,
         COUNT(*) AS respostas,
         100.0 * (SUM(nota >= 9) - SUM(nota <= 6)) / COUNT(*) AS nps
  FROM respostas
  GROUP BY competencia
)
SELECT competencia, respostas,
       ROUND(nps, 1) AS nps,
       ROUND(nps - LAG(nps) OVER (ORDER BY competencia), 1) AS variacao
FROM mes
ORDER BY competencia;

-- nome: abandono_por_fila
-- Ligações perdidas sobre as recebidas. Soma antes de dividir: média de percentuais daria outro número.
SELECT json_extract(dados, '$.fila') AS fila,
       SUM(json_extract(dados, '$.atendidas')) AS atendidas,
       SUM(json_extract(dados, '$.desistentes')) AS perdidas,
       ROUND(100.0 * SUM(json_extract(dados, '$.desistentes'))
             / (SUM(json_extract(dados, '$.atendidas')) + SUM(json_extract(dados, '$.desistentes'))), 1) AS abandono
FROM registros
WHERE modulo = 'ligacoes'
GROUP BY fila
ORDER BY abandono DESC, fila;

-- nome: espera_por_mes
-- Mediana ao lado da média. Poucas esperas de mais de 24 h puxam a média para cima, por isso a tela usa a mediana.
-- O SQLite não tem função de mediana: numera as linhas do mês e tira a média da(s) do meio.
WITH ordem AS (
  SELECT competencia, json_extract(dados, '$.tme') AS espera,
         ROW_NUMBER() OVER (PARTITION BY competencia ORDER BY json_extract(dados, '$.tme')) AS posicao,
         COUNT(*) OVER (PARTITION BY competencia) AS total
  FROM registros
  WHERE modulo = 'atendimentos' AND json_extract(dados, '$.tme') IS NOT NULL
)
SELECT competencia, MAX(total) AS atendimentos,
       ROUND(AVG(CASE WHEN posicao IN ((total + 1) / 2, (total + 2) / 2) THEN espera END) / 60, 1) AS mediana_min,
       ROUND(AVG(espera) / 60, 1) AS media_min
FROM ordem
GROUP BY competencia
ORDER BY competencia;

-- nome: volume_e_satisfacao
-- Junta duas origens pelo atendente: quantos casos ele atendeu e o que os clientes responderam.
-- As duas partes são agregadas antes do JOIN, para uma linha não multiplicar a outra.
WITH volume AS (
  SELECT json_extract(dados, '$.atendente') AS atendente, COUNT(*) AS atendimentos
  FROM registros WHERE modulo = 'atendimentos' GROUP BY atendente
), opiniao AS (
  SELECT json_extract(dados, '$.atendente') AS atendente,
         COUNT(*) AS avaliacoes,
         100.0 * SUM(json_extract(dados, '$.fase') = 'Avaliação Positiva') / COUNT(*) AS positivas
  FROM registros WHERE modulo = 'nps_operacao' GROUP BY atendente
)
SELECT v.atendente, v.atendimentos, o.avaliacoes, ROUND(o.positivas, 1) AS positivas
FROM volume v
JOIN opiniao o ON o.atendente = v.atendente
WHERE o.avaliacoes >= 30
ORDER BY positivas DESC, v.atendente;

-- nome: fila_parada_por_faixa
-- Quanto tempo os casos do último mês ficaram parados. CASE cria as faixas; a janela calcula a parte de cada uma.
WITH ultimo AS (SELECT MAX(competencia) AS mes FROM registros WHERE modulo = 'backlog')
SELECT CASE WHEN json_extract(dados, '$.espera_seg') < 14400 THEN '1. até 4 h'
            WHEN json_extract(dados, '$.espera_seg') < 86400 THEN '2. de 4 h a 1 dia'
            ELSE '3. mais de 1 dia' END AS faixa,
       COUNT(*) AS casos,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS parte
FROM registros, ultimo
WHERE modulo = 'backlog' AND competencia = ultimo.mes
GROUP BY faixa
ORDER BY faixa;

-- nome: motivos_de_saida
-- Os três motivos de cancelamento mais citados em cada mês, com desempate definido.
WITH contagem AS (
  SELECT competencia, json_extract(dados, '$.motivo') AS motivo, COUNT(*) AS casos
  FROM registros WHERE modulo = 'retencao' GROUP BY competencia, motivo
), ordem AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY competencia ORDER BY casos DESC, motivo) AS posicao
  FROM contagem WHERE motivo IS NOT NULL
)
SELECT competencia, posicao, motivo, casos
FROM ordem WHERE posicao <= 3
ORDER BY competencia, posicao;
