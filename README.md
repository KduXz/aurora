# Aurora

Plataforma de qualidade e processos: indicadores, fluxos, tarefas, escala, ramais e planilhas em um lugar só.

[![Testes](https://github.com/KduXz/aurora/actions/workflows/testes.yml/badge.svg)](https://github.com/KduXz/aurora/actions/workflows/testes.yml)

![Comitê de resultados com os indicadores do mês, a meta e a comparação com o mês anterior](capturas/comite.png)

**[Abrir a demonstração](https://aurora-demonstracao.pages.dev)** · entre como equipe ou como diretoria convidada, sem senha.

> A empresa, as pessoas, os processos e todos os números são fictícios. O que você mudar fica só no seu navegador.

## O problema

Uma equipe de qualidade costuma viver entre planilhas de controle, exportações de sistema, apresentações do mês e procedimentos em PDF. Cada número precisa ser montado de novo, e ninguém sabe de onde ele veio.

## O que a plataforma faz

| | |
|---|---|
| **Indicadores** | NPS, tempo de espera, ligações, retenção e reputação, calculados a partir do registro, com meta e comparação |
| **Comitê** | O mesmo dado vira painel ou apresentação, com plano de ação |
| **Fluxos** | O procedimento vira uma pergunta por vez, com mapa e consulta |
| **Rotina** | Quadro de tarefas por bloco do dia, com repetição e responsáveis |
| **Planilhas ligadas** | A planilha abre no navegador com os registros; editar em um lado atualiza o outro |
| **Portal** | Ramais, escala de folgas, conversas e comunicados com ciência |

![Etapa de um fluxo com orientação, alternativas e o caminho percorrido](capturas/fluxo.png)

<details>
<summary>Mais telas</summary>

![Início](capturas/inicio.png)
![Mapa do fluxo](capturas/mapa.png)
![Quadro de tarefas](capturas/tarefas.png)
![Escala](capturas/escala.png)
![Comitê no modo escuro](capturas/comite_escuro.png)

</details>

## Como funciona

```mermaid
flowchart LR
  G[Gerador da base fictícia] --> B[(Banco D1)]
  B --> A[Serviço somente leitura]
  A --> N[Camada de dados no navegador]
  N --> T[Telas]
  T -- mudanças do visitante --> N
```

- O gerador sorteia 13 meses de registros, sempre os mesmos.
- O serviço entrega esses registros e recusa qualquer gravação.
- A camada de dados guarda as mudanças do visitante na memória da aba e desloca as datas, para a demonstração estar sempre no mês atual.

## Tecnologias

| Camada | Usa |
|---|---|
| **Banco** | SQL em Cloudflare D1 (SQLite) |
| **Serviço** | JavaScript em Cloudflare Workers, API HTTP com JSON |
| **Telas** | HTML, CSS e JavaScript, sem framework |
| **Dados e testes** | Python para gerar a base; `node:test` e GitHub Actions para conferir |

## Consultas em SQL

Seis perguntas do dia a dia respondidas em [`banco/consultas.sql`](banco/consultas.sql), com `JOIN`, CTE e funções de janela. O modelo, as decisões e as medições estão em [`docs/banco.md`](docs/banco.md).

```
python3 banco/gerar.py
python3 banco/consultar.py nps_por_mes
```

## O que há neste repositório

| Pasta | Conteúdo |
|---|---|
| `banco/` | Esquema, gerador da base fictícia e consultas de análise |
| `docs/` | Documentação do banco: modelo, decisões, medições e limites |
| `api/` | Serviço que lê o banco e protege as respostas |
| `navegador/` | Consultas, histórico, conversa em tempo real e deslocamento das datas |
| `fluxos/` | Dois processos de exemplo |
| `testes/` | Conferência automática de tudo acima |

O código das telas não está aqui. Mostro em uma conversa, junto com as decisões por trás dele.

## Testes

```
python3 banco/gerar.py
npm test
```

Precisa de Python 3 e Node 22.13 ou mais novo. Não instala nada.

Os testes comparam o que sai do banco com o que foi gerado, tentam gravar por todos os métodos, pedem módulos que não existem, refazem em JavaScript a conta de cada consulta SQL, percorrem cada fluxo até o desfecho e conferem que nenhum e-mail ou telefone poderia ser de alguém.

## Decisões

- **O número vem do registro.** A tela mostra a conta e o que entrou nela. Ajuste manual pede motivo e fica assinado.
- **Banco sem porta de escrita.** Uma demonstração aberta não deve poder ser alterada por quem passa.
- **Perfis com telas diferentes.** A diretoria vê painéis e relatórios, sem registros nem configuração.

## Segurança

- Não há senha, chave nem dado pessoal no projeto.
- A página só conversa com o próprio endereço.
- Encontrou uma falha? Veja [SECURITY.md](SECURITY.md).

## Limites

É uma demonstração: não tem cadastro de usuários, e recarregar a página desfaz as mudanças. O código foi escrito com IA (Claude), a partir da minha experiência com qualidade e processos.
