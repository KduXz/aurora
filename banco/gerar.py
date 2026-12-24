"""Gera a base fictícia da Aurora Equipamentos. Nada aqui vem de dados reais: nomes, contratos, telefones e textos são sorteados destas listas."""

import random, json, calendar, datetime as dt, os, unicodedata, re

sorteio = random.Random(20261224)
HOJE = dt.date(2026, 12, 24)


def sem_acento(s):
    return re.sub(
        r"[^a-z0-9]+", ".", unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()
    ).strip(".")


PESSOAS = [  # nome, cargo, setor, diretoria, unidade, gestor
    ("Lívia Fontes", "Diretora de operações", "Diretoria", "Operações", "Matriz", None),
    ("Otávio Brandt", "Diretor comercial", "Diretoria", "Comercial", "Matriz", None),
    ("Noemi Duarte", "Diretora administrativa", "Diretoria", "Administrativo", "Matriz", None),
    ("Renata Coimbra", "Coordenadora de qualidade", "Qualidade", "Operações", "Matriz", "Lívia Fontes"),
    ("Heitor Prado", "Analista de qualidade", "Qualidade", "Operações", "Matriz", "Renata Coimbra"),
    ("Bianca Salles", "Analista de qualidade", "Qualidade", "Operações", "Matriz", "Renata Coimbra"),
    ("Tiago Amorim", "Assistente de qualidade", "Qualidade", "Operações", "Matriz", "Renata Coimbra"),
    ("Marina Lacerda", "Assistente de qualidade", "Qualidade", "Operações", "Norte", "Renata Coimbra"),
    ("Caio Varela", "Coordenador de suporte", "Suporte técnico", "Operações", "Matriz", "Lívia Fontes"),
    ("Iara Montes", "Técnica de campo", "Suporte técnico", "Operações", "Norte", "Caio Varela"),
    ("Davi Rocha Lins", "Técnico de campo", "Suporte técnico", "Operações", "Litoral", "Caio Varela"),
    ("Elisa Tavares", "Atendente de suporte", "Suporte técnico", "Operações", "Matriz", "Caio Varela"),
    ("Murilo Assis", "Atendente de suporte", "Suporte técnico", "Operações", "Matriz", "Caio Varela"),
    ("Sônia Barreto", "Coordenadora de logística", "Entregas", "Operações", "Matriz", "Lívia Fontes"),
    ("Jonas Peixoto", "Programador de entregas", "Entregas", "Operações", "Matriz", "Sônia Barreto"),
    ("Lara Nogueira", "Programadora de entregas", "Entregas", "Operações", "Serra", "Sônia Barreto"),
    ("Fábio Quintela", "Atendente de devoluções", "Devoluções", "Operações", "Matriz", "Sônia Barreto"),
    ("Cecília Ramos", "Atendente de devoluções", "Devoluções", "Operações", "Litoral", "Sônia Barreto"),
    ("Gustavo Meira", "Coordenador de reservas", "Reservas", "Comercial", "Matriz", "Otávio Brandt"),
    ("Aline Portela", "Atendente de reservas", "Reservas", "Comercial", "Matriz", "Gustavo Meira"),
    ("Breno Siqueira", "Atendente de reservas", "Reservas", "Comercial", "Norte", "Gustavo Meira"),
    ("Clara Vidal", "Atendente de reservas", "Reservas", "Comercial", "Litoral", "Gustavo Meira"),
    ("Danilo Freire", "Atendente de reservas", "Reservas", "Comercial", "Serra", "Gustavo Meira"),
    ("Paula Rezende", "Coordenadora de seminovos", "Seminovos", "Comercial", "Matriz", "Otávio Brandt"),
    ("Igor Bastos", "Consultor de vendas", "Seminovos", "Comercial", "Matriz", "Paula Rezende"),
    ("Vera Simões", "Consultora de vendas", "Seminovos", "Comercial", "Norte", "Paula Rezende"),
    ("Samuel Cortez", "Consultor de vendas", "Seminovos", "Comercial", "Litoral", "Paula Rezende"),
    ("Tereza Pacheco", "Consultora de vendas", "Seminovos", "Comercial", "Serra", "Paula Rezende"),
    ("Hugo Valente", "Coordenador financeiro", "Faturamento", "Administrativo", "Matriz", "Noemi Duarte"),
    ("Joana Medina", "Analista de faturamento", "Faturamento", "Administrativo", "Matriz", "Hugo Valente"),
    ("Leandro Fagundes", "Analista de faturamento", "Faturamento", "Administrativo", "Matriz", "Hugo Valente"),
    ("Nádia Campos", "Analista de cobrança", "Cobrança", "Administrativo", "Matriz", "Hugo Valente"),
    ("Raul Espíndola", "Analista de cobrança", "Cobrança", "Administrativo", "Matriz", "Hugo Valente"),
    ("Sabrina Couto", "Analista de contratos", "Contratos", "Administrativo", "Matriz", "Noemi Duarte"),
    ("Ulisses Prates", "Analista de contratos", "Contratos", "Administrativo", "Matriz", "Noemi Duarte"),
    ("Yara Magalhães", "Analista de pessoas", "Pessoas", "Administrativo", "Matriz", "Noemi Duarte"),
    ("Wagner Teles", "Analista de sistemas", "Tecnologia", "Administrativo", "Matriz", "Noemi Duarte"),
]
email = lambda n: sem_acento(n.split()[0] + " " + n.split()[-1]) + "@aurora.example"
identificador = lambda n: "p-" + sem_acento(n).replace(".", "-")
pessoas = []
ramal = 700
for i, (n, c, s, d, u, g) in enumerate(PESSOAS):
    ramal += sorteio.choice([1, 2, 3])
    o = {
        "nome": n,
        "cargo": c,
        "dep": s,
        "setor": s,
        "diretoria": d,
        "unidade": u,
        "ramal": str(ramal),
        "email": email(n),
        "nivel": "Diretoria" if c.startswith("Diret") else "Coordenação" if c.startswith("Coord") else "Equipe",
        "areas": [{"dir": d, "set": s}],
        "admissao": f"{sorteio.randint(2017,2025)}-{sorteio.randint(1,12):02d}-{sorteio.randint(1,28):02d}",
    }
    if g:
        o["gestor"] = identificador(g)
    pessoas.append({"id": identificador(n), "dados": o})
for nome, r in [("Recepção Matriz", "700"), ("Plantão técnico", "799"), ("Sala de treinamento", "780")]:
    pessoas.append(
        {
            "id": "r-" + sem_acento(nome).replace(".", "-"),
            "dados": {
                "nome": nome,
                "ramal": r,
                "so_ramal": True,
                "unidade": "Matriz",
                "setor": "Ramal de setor",
                "dep": "Ramal de setor",
                "diretoria": "Operações",
            },
        }
    )
EQUIPE_DO_SETOR = {}
[EQUIPE_DO_SETOR.setdefault(s, []).append(n) for n, c, s, *_ in PESSOAS]
ATENDENTES = [
    n
    for s in ("Suporte técnico", "Entregas", "Devoluções", "Reservas", "Faturamento", "Cobrança", "Contratos")
    for n in EQUIPE_DO_SETOR[s]
    if not any(p[0] == n and p[1].startswith("Coord") for p in PESSOAS)
]
SETOR_DE = {n: s for n, c, s, *_ in PESSOAS}
QUALIDADE = ["Heitor Prado", "Bianca Salles", "Tiago Amorim", "Marina Lacerda"]
CONSULTORES = ["Igor Bastos", "Vera Simões", "Samuel Cortez", "Tereza Pacheco"]
UNIDADES = ["Matriz", "Norte", "Litoral", "Serra"]
EMPRESAS = [
    "Construtora Horizonte Azul",
    "Reformas Piçarra",
    "Eventos Lume",
    "Agro Campo Verde",
    "Metalúrgica Tarumã",
    "Escola Girassol",
    "Hotel Baía Clara",
    "Oficina Dois Irmãos",
    "Feira das Flores",
    "Cooperativa Araucária",
    "Estúdio Maré",
    "Padaria Trigo Bom",
    "Condomínio Vila Aroeira",
    "Festival da Serra",
    "Pousada Mirante",
    "Engenharia Pilar",
    "Transportes Rota Leve",
    "Ateliê Cerâmica Viva",
    "Clube Lagoa Mansa",
    "Mercado São Braz",
    "Clínica Bem Cuidar",
    "Marcenaria Ipê",
    "Viveiro Folha Nova",
    "Parque Aquático Splash",
    "Serralheria Faísca",
    "Cinema ao Ar Livre",
    "Gráfica Papel e Tinta",
    "Haras Vento Sul",
    "Vinícola Pedra Alta",
    "Associação Bairro Novo",
]
CLIENTES = [
    "Ana Beltrão",
    "Bruno Caldas",
    "Célia Dantas",
    "Diego Furtado",
    "Estela Góes",
    "Felipe Holanda",
    "Gabriela Jardim",
    "Hélio Kobayashi",
    "Inês Leal",
    "Júlio Mourão",
    "Kátia Neves",
    "Luan Ortiz",
    "Mirela Paz",
    "Nelson Queiroga",
    "Olívia Rios",
    "Pedro Sardinha",
    "Rita Tolentino",
    "Sérgio Uchoa",
    "Talita Viana",
    "Vicente Xavier",
]
fone = lambda: f"(00) 90000-{sorteio.randint(0,9999):04d}"
contrato = lambda: f"AQ-{sorteio.randint(1000,4999)}"
registros = []
contador = [0]


def registrar(m, comp, d, em=None, por=None):
    contador[0] += 1
    registros.append(
        [
            contador[0],
            m,
            comp,
            d,
            por or email(sorteio.choice(QUALIDADE)),
            (em or comp + "-15") + ("T12:00:00Z" if "T" not in (em or "") else ":00Z"),
        ]
    )


MESES = []
y, m = 2025, 12
while (y, m) <= (2026, 12):
    MESES.append((y, m))
    m += 1
    y, m = (y + 1, 1) if m > 12 else (y, m)


def dias(y, m, sab=True):
    return [
        dt.date(y, m, d)
        for d in range(1, calendar.monthrange(y, m)[1] + 1)
        if dt.date(y, m, d).weekday() < (6 if sab else 5)
    ]


horario = lambda a=8, b=17: f"{sorteio.randint(a,b):02d}:{sorteio.randint(0,59):02d}"
ASSUNTOS = [
    "Equipamento não liga",
    "Atraso na entrega",
    "Segunda via de fatura",
    "Reserva de gerador",
    "Troca de equipamento",
    "Dúvida sobre contrato",
    "Renovação de aluguel",
    "Agendar devolução",
    "Orçamento de plataforma",
    "Nota fiscal",
]
OBSERVACOES = [
    "Transferência caiu.",
    "Atendente em outra chamada.",
    "Retorno feito pelo chat no mesmo dia.",
    "Fila cheia no horário.",
    "Cliente desligou antes de falar.",
    "Horário de almoço da equipe.",
    "Retorno agendado para a tarde.",
]
ELOGIOS = [
    "Atendimento rápido e educado.",
    "Resolveram na primeira ligação.",
    "O técnico chegou antes do horário.",
    "Explicaram a fatura com calma.",
    "Entrega no dia combinado.",
    "Equipamento limpo e revisado.",
    "Gostei do aviso pelo chat.",
    "Muito atenciosa.",
    "Resolveu meu problema na hora.",
    "",
    "",
    "",
    "",
    "",
]
NEUTROS = ["Demorou um pouco, mas resolveu.", "Precisei ligar duas vezes.", "Atendimento ok.", "", "", ""]
CRITICAS = [
    "Fiquei esperando mais de uma hora por resposta.",
    "A entrega atrasou e ninguém avisou.",
    "Recebi cobrança de um equipamento já devolvido.",
    "Passei por três atendentes para resolver.",
    "O gerador parou no meio do evento.",
    "Pediram os mesmos documentos de novo.",
    "Não retornaram a ligação.",
    "",
]
for k, (y, m) in enumerate(MESES):
    c = f"{y}-{m:02d}"
    dias_do_mes = dias(y, m)
    g = k / 12  # evolução suave ao longo do ano
    # ligações monitoradas
    base = [contrato() for _ in range(7)]
    for _ in range(sorteio.randint(46, 66) - int(g * 10)):
        a = sorteio.choice(ATENDENTES)
        d = sorteio.choice(dias_do_mes)
        registrar(
            "monitoramento",
            c,
            {
                "data": str(d),
                "hora": horario(),
                "contrato": sorteio.choice(base) if sorteio.random() < 0.45 else contrato(),
                "assunto": sorteio.choice(ASSUNTOS),
                "colaborador": a,
                "departamento": SETOR_DE[a],
                "observacao": sorteio.choice(OBSERVACOES),
            },
            str(d),
        )
    # retenção
    nr = sorteio.randint(26, 36)
    fila = [i < round(nr * (0.36 + 0.16 * g)) for i in range(nr)]
    sorteio.shuffle(fila)
    for ret in fila:
        d = sorteio.choice(dias_do_mes)
        registrar(
            "retencao",
            c,
            {
                "data": str(d),
                "contrato": contrato(),
                "primeiro_contato": str(d),
                "canal": sorteio.choices(["Chat", "Telefone", "E-mail"], [6, 3, 1])[0],
                "operador": sorteio.choice(QUALIDADE),
                "motivo": sorteio.choices(
                    [
                        "Obra concluída",
                        "Preço",
                        "Trocou de fornecedor",
                        "Equipamento inadequado",
                        "Atendimento",
                        "Compra própria",
                    ],
                    [7, 5, 3, 3, 2, 2],
                )[0],
                "tentativa": sorteio.choice(
                    [
                        "Desconto no plano mensal",
                        "Troca de modelo",
                        "Pausa no contrato",
                        "Plano por diária",
                        "Visita técnica",
                    ]
                ),
                "conclusao": (
                    sorteio.choice(["Renovou o contrato", "Aceitou a troca", "Pausou e volta em 30 dias"])
                    if ret
                    else sorteio.choice(["Vai seguir com a devolução", "Alugou em outra locadora"])
                ),
                "contato": fone(),
            },
            str(d),
        )
    # filas de telefone
    for f, v in [
        ("Suporte técnico", 430),
        ("Reservas", 520),
        ("Entregas", 240),
        ("Faturamento", 210),
        ("Cobrança", 170),
        ("Contratos", 120),
        ("Devoluções", 130),
        ("Recepção", 310),
    ]:
        t = int(v * sorteio.uniform(0.86, 1.14))
        ds = max(1, int(t * sorteio.uniform(0.05, 0.17) * (1.25 - 0.45 * g)))
        registrar(
            "ligacoes",
            c,
            {"fila": f, "atendidas": t - ds, "desistentes": ds, "tma": sorteio.randint(150, 420)},
            f"{c}-{dias_do_mes[-1].day:02d}",
        )
    # satisfação do atendimento
    for _ in range(sorteio.randint(170, 215)):
        a = sorteio.choice(ATENDENTES)
        d = sorteio.choice(dias_do_mes)
        s = SETOR_DE[a]
        bom = {"Cobrança": 0.66, "Devoluções": 0.68, "Faturamento": 0.74}.get(s, 0.81) + 0.05 * g
        x = sorteio.random()
        if x < bom:
            f, n, t = (
                "Avaliação Positiva",
                sorteio.choices(["Muito satisfeito", "Satisfeito"], [7, 3])[0],
                sorteio.choice(ELOGIOS),
            )
        elif x < bom + 0.09:
            f, n, t = "Avaliação Neutra", "Neutro", sorteio.choice(NEUTROS)
        else:
            f, n, t = (
                "Avaliação Negativa",
                sorteio.choice(["Insatisfeito", "Muito insatisfeito"]),
                sorteio.choice(CRITICAS),
            )
        o = {"data": f"{d}T{horario()}", "fase": f, "nota": n, "atendente": a, "setor": s}
        if t:
            o["comentario"] = t
        registrar("nps_operacao", c, o, str(d))
    # tempos do chat
    for _ in range(sorteio.randint(330, 390)):
        a = sorteio.choice(ATENDENTES)
        d = sorteio.choice(dias_do_mes)
        s = SETOR_DE[a]
        e = int(sorteio.lognormvariate(6.35 - 0.35 * g + {"Cobrança": 0.5, "Contratos": 0.3}.get(s, 0), 1.0))
        e = e if sorteio.random() > 0.03 else sorteio.randint(90000, 180000)
        registrar(
            "atendimentos",
            c,
            {
                "data": f"{d}T{horario()}",
                "atendente": a,
                "setor": s,
                "tme": e,
                "tma": int(sorteio.lognormvariate(7.6, 0.7)),
                "origem": "Contato",
            },
            str(d),
        )
    # fila parada
    fim = dt.date(y, m, min(24, dias_do_mes[-1].day))
    for _ in range(sorteio.randint(26, 44) - int(8 * g)):
        a = sorteio.choice(ATENDENTES)
        h = sorteio.choices(
            [sorteio.uniform(0.2, 8), sorteio.uniform(8, 24), sorteio.uniform(24, 90)], [7, 3, 1.6 - 0.7 * g]
        )[0]
        q = dt.datetime(fim.year, fim.month, fim.day, 17) - dt.timedelta(hours=h)
        es = int(h * 3600)
        if q.month != m:
            continue
        registrar(
            "backlog",
            c,
            {
                "data": q.strftime("%Y-%m-%dT%H:%M"),
                "responsavel": a,
                "fila": SETOR_DE[a],
                "tempo_espera": f"{int(h)}h {int(h%1*60):02d}min",
                "espera_seg": es,
                "situacao": sorteio.choice(["Pendente", "Em andamento"]),
                "referencia": str(fim),
            },
            str(fim),
        )
    # vendas de seminovos
    nv = sorteio.randint(22, 32)
    pr, de, se = round(nv * (0.6 + 0.08 * g)), round(nv * 0.11), round(nv * 0.12)
    notas = (
        [sorteio.choice([10, 10, 9]) for _ in range(pr)]
        + [sorteio.choice([6, 4, 2]) for _ in range(de)]
        + [None] * se
    )
    notas += [sorteio.choice([8, 7]) for _ in range(nv - len(notas))]
    sorteio.shuffle(notas)
    for n in notas:
        d = sorteio.choice(dias_do_mes)
        co = sorteio.choice(CONSULTORES)
        tp = sorteio.choices(["Comprador", "Fornecedor"], [7, 3])[0]
        o = {
            "tipo": tp,
            "data": str(d),
            "contrato": contrato(),
            "cliente": sorteio.choice(CLIENTES),
            "telefone": fone(),
            "email": f"contato{sorteio.randint(100,999)}@cliente.example",
            "codigo": f"EQ{sorteio.randint(100,999)}",
            "valor": sorteio.randint(18, 240) * 1000,
            "consultor": co,
            "gestor": "Paula Rezende",
            "diretor": "Otávio Brandt",
            "unidade": next(p[4] for p in PESSOAS if p[0] == co),
            "tentativas": sorteio.choice(["1 tentativa", "2 tentativas", "3 tentativas"]),
        }
        if n is not None:
            o.update(
                {
                    "nota": n,
                    "brinde": sorteio.choice(["Sim", "Não"]),
                    "interesse": sorteio.choice(["Sim", "Não"]),
                    "comentario": (
                        sorteio.choice(ELOGIOS[:9])
                        if n >= 9
                        else sorteio.choice(NEUTROS[:3]) if n >= 7 else sorteio.choice(CRITICAS[:6])
                    ),
                }
            )
        if n is not None and n < 7:
            o["resolucao"] = sorteio.choice(["Sim", "Em andamento"])
        registrar("nps_vendas", c, o, str(d))
    for _ in range(sorteio.randint(28, 40)):
        d = sorteio.choice(dias_do_mes)
        x = sorteio.random()
        o = {"envio": f"{d}T{horario(9,11)}", "nome": sorteio.choice(CLIENTES), "telefone": fone()}
        if x < 0.62:
            o["resposta"] = "Sim"
        elif x < 0.8:
            o["resposta"] = "Não"
            o["acao"] = sorteio.choice(["Consultor avisado", "Contato refeito", "Agendada visita"])
        registrar("pre_vendas", c, o, str(d))
    for _ in range(sorteio.randint(3, 6)):
        d = sorteio.choice(dias_do_mes)
        st = sorteio.choices(["Resolvido 🟢", "Não Resolvido 🔴", "Respondida 🔵"], [6 + 3 * g, 2, 2])[0]
        r = d + dt.timedelta(days=sorteio.randint(0, 3))
        o = {
            "id": str(sorteio.randint(90000000, 99999999)),
            "assunto": sorteio.choice(
                ["Atraso na entrega", "Cobrança indevida", "Equipamento com defeito", "Demora no atendimento"]
            ),
            "data_manifestacao": str(d),
            "hora_manifestacao": horario(),
            "respondida": "Sim",
            "data_resposta": str(r),
            "hora_resposta": horario(),
            "status": st,
            "avaliacao": "Sim" if st != "Respondida 🔵" else "Não",
        }
        if o["avaliacao"] == "Sim":
            ok = st.startswith("Resolvido")
            o["nota"] = sorteio.choice([7, 8, 9, 10]) if ok else sorteio.choice([1, 3, 4])
            o["voltaria"] = "Sim" if ok and sorteio.random() < 0.85 else "Não"
        registrar("reclame_aqui", c, o, str(d))
    for _ in range(sorteio.randint(3, 5)):
        d = sorteio.choice(dias_do_mes)
        ab = k == 12 and sorteio.random() < 0.5
        s = sorteio.choice(["Entregas", "Faturamento", "Suporte técnico", "Devoluções"])
        o = {
            "id": f"RC{sorteio.randint(1000,9999)}",
            "data": str(d),
            "cliente": sorteio.choice(EMPRESAS),
            "contrato": contrato(),
            "departamento": s,
            "canal": sorteio.choice(["Reclame Aqui", "E-mail", "Telefone"]),
            "direcao": "Matriz",
            "assunto": sorteio.choice(CRITICAS[:6]),
            "notificacao": "Enviada ao setor",
            "prazo": str(d + dt.timedelta(days=5)),
            "status": "Aberta" if ab else "Fechada",
            "encerramento": (
                "Pendente" if ab else sorteio.choice(["Resolvida", "Resolvida", "Não resolvida", "Sem avaliação"])
            ),
        }
        if not ab:
            o["parecer"] = sorteio.choice(
                [
                    "Valor estornado e cliente avisado.",
                    "Entrega refeita no dia seguinte.",
                    "Equipamento trocado sem custo.",
                    "Orientação enviada por e-mail.",
                ]
            )
        registrar("casos_reclamacao", c, o, str(d))
    for u in UNIDADES:
        for sm in ["Primeira Semana", "Segunda Semana", "Terceira Semana", "Quarta Semana"]:
            for _ in range(sorteio.randint(1, 3)):
                registrar(
                    "google",
                    c,
                    {
                        "periodo": sm,
                        "unidade": u,
                        "nota": sorteio.choices([5, 4, 3, 2, 1], [70 + 10 * g, 16, 5, 3, 4])[0],
                    },
                    f"{c}-{sorteio.choice(dias_do_mes).day:02d}",
                )
    for _ in range(sorteio.randint(4, 8)):
        d = sorteio.choice(dias_do_mes)
        registrar(
            "instagram",
            c,
            {
                "data": str(d),
                "cliente": sorteio.choice(CLIENTES),
                "telefone": fone(),
                "status": (
                    "Finalizada" if k < 12 or sorteio.random() < 0.6 else sorteio.choice(["Pendente", "Respondida"])
                ),
                "departamento": sorteio.choice(["Reservas", "Suporte técnico", "Seminovos", "Entregas"]),
                "observacao": sorteio.choice(
                    [
                        "Perguntou preço por mensagem.",
                        "Elogiou o técnico nos comentários.",
                        "Pediu prazo de entrega.",
                        "Reclamou de demora no retorno.",
                    ]
                ),
            },
            str(d),
        )
    for _ in range(sorteio.randint(3, 7)):
        d = sorteio.choice(dias_do_mes)
        pe = k == 12 and sorteio.random() < 0.5
        o = {
            "data": str(d),
            "hora": horario(),
            "assunto": sorteio.choice(
                [
                    "Discordou da cobrança de diária extra.",
                    "Pediu revisão do laudo técnico.",
                    "Elogio à equipe de entregas.",
                    "Reclamou da postura no atendimento.",
                    "Sugeriu horário estendido na unidade.",
                ]
            ),
            "contrato": contrato(),
            "status": "Pendente 🟡" if pe else "Finalizado 🟢",
        }
        if not pe:
            o["tratativa"] = sorteio.choice(
                [
                    "Cobrança revista e cliente avisado.",
                    "Novo laudo emitido.",
                    "Elogio repassado à equipe.",
                    "Conversa de alinhamento feita com o setor.",
                ]
            )
        registrar("ouvidoria", c, o, str(d))
    for _ in range(sorteio.randint(14, 22)):
        d = sorteio.choice(dias_do_mes)
        v = lambda p: "SIM" if sorteio.random() < p + 0.05 + 0.06 * g else "NÃO"
        registrar(
            "ordens_servico",
            c,
            {
                "ocorrencia": f"OI-{sorteio.randint(10000,99999)}",
                "data_interesse": str(d),
                "cliente": sorteio.choice(CLIENTES),
                "interesse": sorteio.choice(["Locação", "Locação", "Venda"]),
                "valor": sorteio.randint(4, 180) * 100,
                "retorno": v(0.82),
                "satisfacao": v(0.84),
                "indicacao": v(0.8),
                "data_resposta": f"{d}T{horario()}",
                "responsavel": sorteio.choice(EQUIPE_DO_SETOR["Reservas"][1:] + CONSULTORES),
            },
            str(d),
        )
    for q in QUALIDADE:
        l = sorteio.randint(180, 320)
        ch = sorteio.randint(150, 260)
        registrar(
            "premiacao",
            c,
            {
                "atendente": q,
                "ramal": next(p["dados"]["ramal"] for p in pessoas if p["dados"]["nome"] == q),
                "ligacoes": l,
                "atchat": ch,
                "ocorrencias": int((l + ch) * sorteio.uniform(0.46 + 0.06 * g, 0.68)),
                "desistentes": int(l * sorteio.uniform(0.03, 0.12)),
                "retencao_informada": round(sorteio.uniform(0.28, 0.55), 2),
            },
            f"{c}-{dias_do_mes[-1].day:02d}",
        )
        for _ in range(sorteio.randint(9, 14)):
            d = sorteio.choice(dias_do_mes)
            x = sorteio.random()
            registrar(
                "nps_operacao",
                c,
                {
                    "data": f"{d}T{horario()}",
                    "fase": (
                        "Avaliação Positiva" if x < 0.84 else "Avaliação Neutra" if x < 0.92 else "Avaliação Negativa"
                    ),
                    "nota": "Muito satisfeito" if x < 0.84 else "Neutro" if x < 0.92 else "Insatisfeito",
                    "atendente": q,
                    "setor": "Qualidade",
                },
                str(d),
            )
        for _ in range(sorteio.randint(16, 24)):
            d = sorteio.choice(dias_do_mes)
            registrar(
                "atendimentos",
                c,
                {
                    "data": f"{d}T{horario()}",
                    "atendente": q,
                    "setor": "Qualidade",
                    "tme": int(sorteio.lognormvariate(6.2, 0.7)),
                    "tma": int(sorteio.lognormvariate(7.4, 0.6)),
                    "origem": "Contato",
                },
                str(d),
            )
# ---- rotina relativa ao dia de hoje (o site desloca as datas)
dia = lambda n: str(HOJE + dt.timedelta(days=n))


def tarefa(t, b, r, ini, pz, pr, st, rec="Única", des="", chk="", part="", mod=""):
    d = {
        "titulo": t,
        "bucket": b,
        "responsavel": email(r) if r else "",
        "prazo": dia(pz),
        "inicio": dia(ini),
        "prioridade": pr,
        "status": st,
        "recorrencia": rec,
    }
    if des:
        d["descricao"] = des
    if chk:
        d["checklist"] = chk
    if part:
        d["participantes"] = ", ".join(email(x) for x in part)
    if mod:
        d["modulo"] = mod
    registrar("tarefas", dia(pz)[:7], d, dia(ini), email("Renata Coimbra"))


H, B, T_, M_ = "Heitor Prado", "Bianca Salles", "Tiago Amorim", "Marina Lacerda"
tarefa(
    "Conferir ligações perdidas de ontem",
    "Monitoramento",
    H,
    0,
    0,
    "Alta",
    "Em andamento",
    "Diária",
    "Separar por setor e avisar quem precisa retornar.",
    "☑ Baixar a lista da telefonia\n☑ Conferir contratos repetidos\n☐ Avisar os coordenadores",
    mod="monitoramento",
)
tarefa(
    "Responder manifestações do Reclame Aqui",
    "Reputação",
    H,
    -1,
    0,
    "Urgente",
    "A fazer",
    "Diária",
    mod="reclame_aqui",
    chk="☐ Ler o histórico\n☐ Responder no portal\n☐ Registrar o parecer",
)
tarefa(
    "Fechar indicadores do mês",
    "Indicadores",
    H,
    -3,
    3,
    "Alta",
    "A fazer",
    "Mensal",
    "Conferir se todas as bases estão completas antes de fechar.",
    part=[B],
    mod="premiacao",
)
tarefa(
    "Montar o comitê de resultados",
    "Comitê",
    H,
    -2,
    5,
    "Média",
    "A fazer",
    "Mensal",
    "Revisar destaques, plano de ação e metas.",
    "☑ Atualizar bases\n☐ Escrever as prioridades\n☐ Ensaiar a apresentação",
    part=["Renata Coimbra"],
)
tarefa("Lançar avaliações novas do Google", "Reputação", B, -1, 0, "Média", "Em andamento", "Semanal", mod="google")
tarefa("Pesquisa com compradores de seminovos", "Pesquisas", B, -2, 1, "Alta", "A fazer", "Semanal", mod="nps_vendas")
tarefa(
    "Retorno dos casos da ouvidoria",
    "Ouvidoria",
    B,
    -4,
    -1,
    "Alta",
    "A fazer",
    "Única",
    "Dois casos passaram do prazo combinado.",
    mod="ouvidoria",
)
tarefa("Atualizar o quadro de avisos", "Comunicação", T_, -1, 2, "Baixa", "A fazer")
tarefa(
    "Ligar para clientes que pediram devolução",
    "Retenção",
    T_,
    0,
    0,
    "Urgente",
    "Em andamento",
    "Diária",
    mod="retencao",
    chk="☑ Separar os contratos\n☐ Ligar pela manhã\n☐ Registrar a conclusão",
)
tarefa("Enviar pesquisa de pré-vendas", "Pesquisas", M_, 0, 1, "Média", "A fazer", "Semanal", mod="pre_vendas")
tarefa("Conferir fila parada há mais de 24h", "Monitoramento", M_, 0, 0, "Alta", "A fazer", "Diária", mod="backlog")
tarefa(
    "Revisar respostas prontas do chat",
    "Melhorias",
    M_,
    -6,
    6,
    "Baixa",
    "Em andamento",
    chk="☑ Listar as mais usadas\n☑ Marcar as antigas\n☐ Reescrever cinco\n☐ Validar com a coordenação",
)
tarefa(
    "Treinamento de boas-vindas da nova turma", "Melhorias", "Renata Coimbra", 1, 8, "Média", "A fazer", part=[H, M_]
)
tarefa("Desenhar o fluxo de devolução antecipada", "Melhorias", H, -12, -6, "Média", "Concluída")
tarefa("Auditar 20 atendimentos de cobrança", "Monitoramento", B, -9, -3, "Alta", "Concluída")
tarefa("Atualizar metas do próximo trimestre", "Indicadores", "Renata Coimbra", -5, 10, "Média", "A fazer", part=[H])
for i, (t, b, r) in enumerate(
    [
        ("Conferir ligações perdidas", "Monitoramento", H),
        ("Lançar avaliações do Google", "Reputação", B),
        ("Enviar pesquisa de pré-vendas", "Pesquisas", M_),
        ("Ligar para clientes em devolução", "Retenção", T_),
    ]
):
    for w in range(1, 7):
        tarefa(t, b, r, -7 * w - 1, -7 * w, "Média", "Concluída")


def comunicado(t, x, cat, n, fix="Não", ci="Não", a="Renata Coimbra"):
    registrar(
        "comunicados",
        dia(n)[:7],
        {"titulo": t, "texto": x, "categoria": cat, "data": dia(n), "fixado": fix, "ciencia": ci, "autor": email(a)},
        dia(n),
        email(a),
    )


comunicado(
    "Novo fluxo de manutenção em campo",
    "A partir de segunda, todo chamado com risco no local segue primeiro para a segurança.\n\nO passo a passo está em Fluxos › Manutenção em campo.",
    "Operação",
    -2,
    "Sim",
    "Sim",
)
comunicado(
    "Comitê de resultados do mês",
    "A apresentação será na próxima terça, às 10h, na sala de treinamento.\n\nCada coordenador traz uma ação do próprio setor.",
    "Qualidade",
    -5,
    ci="Sim",
)
comunicado(
    "Horário de fim de ano",
    "As unidades atendem até as 14h nas vésperas de feriado. O plantão técnico segue pelo ramal 799.",
    "Pessoas",
    -7,
    a="Yara Magalhães",
)
comunicado(
    "Pesquisa de clima: resultado",
    "Obrigado a quem respondeu. Os três temas mais citados viram plano de ação em janeiro.",
    "Pessoas",
    -16,
    a="Yara Magalhães",
)
# ---- escala
gid = identificador("Renata Coimbra")
horarios = {
    identificador(n): h
    for n, h in [(H, "08:00 às 17:00"), (B, "09:00 às 18:00"), (T_, "08:00 às 17:00"), (M_, "10:00 às 19:00")]
}
registros.append(
    [
        contador[0] + 1,
        "escala",
        "2026-12",
        {"tipo": "cfg", "gid": gid, "codigos": [], "horarios": horarios},
        email("Renata Coimbra"),
        "2026-12-01T12:00:00Z",
    ]
)
contador[0] += 1
# ---- histórico
historico = []
for i in range(70):
    q = sorteio.choice(QUALIDADE)
    r = sorteio.choice(
        [x for x in registros[-700:] if x[1] in ("tarefas", "ouvidoria", "retencao", "monitoramento", "google")]
    )
    historico.append(
        {
            "id": i + 1,
            "registro_id": r[0],
            "modulo": r[1],
            "competencia": r[2],
            "acao": sorteio.choice(["criou", "criou", "editou"]),
            "antes": r[3],
            "depois": r[3],
            "por": email(q),
            "em": f"{dia(-sorteio.randint(0,12))}T{sorteio.randint(11,20):02d}:{sorteio.randint(0,59):02d}:00Z",
        }
    )
# ---- conversas
mensagens = []


def mensagem(canal, q, t, n, h):
    mensagens.append(
        {
            "id": len(mensagens) + 1,
            "canal": canal,
            "autor": email(q),
            "nome": q,
            "texto": t,
            "em": f"{dia(n)}T{h}:00Z",
            "extra": None,
            "editado": None,
            "excluido": None,
        }
    )


G = "grupo:" + gid
DM = lambda a, b: "dm:" + "|".join(sorted([email(a), email(b)]))
mensagem("geral", "Yara Magalhães", "Bom dia! O horário das vésperas de feriado está nos comunicados.", -3, "11:05")
mensagem("geral", "Caio Varela", "Obrigado, Yara. O plantão técnico já está definido.", -3, "11:18")
mensagem("geral", "Aline Portela", "Chegaram os geradores novos na unidade Norte.", -1, "13:40")
mensagem(G, "Renata Coimbra", "Pessoal, amanhã fechamos as bases do comitê. Falta alguma?", -1, "12:10")
mensagem(G, B, "Google e ouvidoria estão completos.", -1, "12:22")
mensagem(G, T_, "Retenção também. Lancei os últimos contatos hoje cedo.", -1, "12:31")
mensagem(G, H, "Vou montar os destaques ainda hoje.", -1, "12:40")
mensagem(DM(H, B), B, "Consegue olhar a pesquisa de vendas comigo depois do almoço?", -1, "14:02")
mensagem(DM(H, B), H, "Consigo sim, às 14h30.", -1, "14:06")
mensagem(DM(H, "Caio Varela"), "Caio Varela", "O novo fluxo de manutenção ajudou bastante a triagem.", -2, "17:20")
perfis = []
AVATARES = [
    ("long", 1, 1, "none", "none", "col", 2),
    ("short", 5, 1, "beard", "sq", "tie", 1),
    ("bob", 0, 3, "none", "rd", "col", 5),
    ("wavy", 1, 2, "none", "sq", "col", 4),
    ("side", 1, 2, "stub", "none", "col", 4),
    ("pony", 2, 1, "none", "none", "plain", 5),
    ("curlys", 0, 4, "none", "none", "plain", 2),
    ("bun", 0, 3, "none", "rd", "col", 1),
    ("buzz", 0, 4, "goat", "none", "col", 1),
]
for i, (n, *_) in enumerate(PESSOAS[:30]):
    if i < 9:
        h, c, s, f, g, o, kk = AVATARES[i]
    else:
        fem = n.split()[0][-1] == "a" or n.split()[0] in ("Aline",)
        h = sorteio.choice(
            ["long", "bob", "wavy", "curlyl", "bun", "pony", "braids"]
            if fem
            else ["short", "side", "spiky", "buzz", "curlys", "afro"]
        )
        c = sorteio.randint(0, 5)
        s = sorteio.randint(0, 5)
        f = "none" if fem else sorteio.choice(["none", "beard", "stub", "goat", "none"])
        g = sorteio.choice(["none", "none", "sq", "rd"])
        o = sorteio.choice(["col", "plain", "tie"] if not fem else ["col", "plain"])
        kk = sorteio.randint(1, 5)
    perfis.append(
        {
            "email": email(n),
            "nick": None,
            "cfg": {"h": h, "c": c, "s": s, "f": f, "g": g, "o": o, "k": kk},
            "ph": None,
        }
    )
membros = [
    {
        "email": email(n),
        "nome": n,
        "papel": (
            "admin"
            if n in (H, "Renata Coimbra")
            else "diretor" if c.startswith("Diret") else "editor" if n in QUALIDADE else "leitor"
        ),
        "ativo": True,
    }
    for n, c, *_ in PESSOAS
]
presencas = [
    {"email": email(n), "status": s, "nota": None, "em": dia(0) + "T12:00:00Z"}
    for n, s in [
        ("Renata Coimbra", "reuniao"),
        (B, "disponivel"),
        (T_, "atendimento"),
        (M_, "disponivel"),
        ("Caio Varela", "disponivel"),
        ("Aline Portela", "atendimento"),
        ("Gustavo Meira", "almoco"),
        ("Joana Medina", "disponivel"),
        ("Hugo Valente", "ausente"),
        ("Elisa Tavares", "atendimento"),
    ]
]
cid = [r[0] for r in registros if r[1] == "comunicados"]
ciencias = [
    {"comunicado": c, "email": email(n)}
    for c in cid[:2]
    for n, *_ in PESSOAS[3:26]
    if sorteio.random() < 0.7 and n != H
]
metas_por_setor = {
    s: {"area": d, "unidade": "Matriz", "meta": mt}
    for s, d, mt in [
        ("Suporte técnico", "Operações", 60),
        ("Entregas", "Operações", 60),
        ("Devoluções", "Operações", 45),
        ("Qualidade", "Operações", 75),
        ("Reservas", "Comercial", 65),
        ("Seminovos", "Comercial", 65),
        ("Faturamento", "Administrativo", 55),
        ("Cobrança", "Administrativo", 50),
        ("Contratos", "Administrativo", 60),
    ]
}
configuracao = {
    "google_base": {
        "unidades": {
            "Matriz": {"nota": 4.3, "avaliacoes": 412, "meta": 4.4},
            "Norte": {"nota": 4.5, "avaliacoes": 187, "meta": 4.6},
            "Litoral": {"nota": 4.1, "avaliacoes": 233, "meta": 4.4},
            "Serra": {"nota": 4.5, "avaliacoes": 96, "meta": 4.7},
        }
    },
    "nps_setores": metas_por_setor,
    "equipes": [{"atendente": n, "setor": s, "area": d} for n, c, s, d, *_ in PESSOAS if s in metas_por_setor],
    "calculadoras": {
        "multa_multiplicador": 2,
        "seguro_percentual": 0.12,
        "seguro_parcelas_sem_juros": 4,
        "seguro_juros": 0.03,
        "seguro_parcelas_max": 8,
    },
    "tarefas_buckets": [
        {"n": "Monitoramento", "h1": "08:00", "h2": "09:30"},
        {"n": "Retenção", "h1": "09:30", "h2": "11:00"},
        {"n": "Reputação", "h1": "11:00", "h2": "12:00"},
        {"n": "Pesquisas", "h1": "13:30", "h2": "15:00"},
        {"n": "Ouvidoria", "h1": "15:00", "h2": "16:00"},
        {"n": "Indicadores", "h1": "16:00", "h2": "17:00"},
        {"n": "Comitê", "h1": "", "h2": ""},
        {"n": "Comunicação", "h1": "", "h2": ""},
        {"n": "Melhorias", "h1": "", "h2": ""},
    ],
    "premiacao": {
        "metas": {"fcr": 0.55, "tme_seg": 900, "nps": 65, "retencao": 0.35, "reclame_aqui": 7.5, "google": 4.4},
        "valor_base": 300,
        "kpis": [
            {"kpi": "Resolução no primeiro contato", "peso": 0.3, "tipo": "Individual"},
            {"kpi": "Tempo médio de espera", "peso": 0.2, "tipo": "Grupo"},
            {"kpi": "NPS do atendimento", "peso": 0.2, "tipo": "Individual"},
            {"kpi": "Retenção de contratos", "peso": 0.2, "tipo": "Grupo"},
            {"kpi": "Reclame Aqui", "peso": 0.05, "tipo": "Empresa"},
            {"kpi": "Google Meu Negócio", "peso": 0.05, "tipo": "Empresa"},
        ],
    },
    "comite": {
        "titulo": "Comitê de Resultados",
        "notas": {
            "2026-11": {
                "plano": "Aviso de entrega: mensagem automática na véspera.\nCobrança: revisar o texto da primeira notificação.\nFila do chat: plantão de resposta entre 12h e 14h."
            },
            "2026-12": {
                "prioridades": "Almoço: manter duas pessoas no chat entre 12h e 14h.\nDevoluções: explicar o acerto antes da retirada.\nEntregas: avisar atrasos acima de 30 minutos.",
                "plano": "Chat: publicar a escala de almoço em dois grupos.\nLaudos: enviar com fotos em até um dia útil.\nPesquisa: ligar para quem deu nota abaixo de 7.",
                "satisfacao": "O NPS subiu com a melhora em Entregas. Cobrança ainda concentra as avaliações negativas.",
            },
        },
    },
    "grupos": {gid: {"nome": "Qualidade e Processos", "foto": ""}},
    "convidados": {},
    "aparencia": {"pal": "petroleo", "palD": "petronoite"},
}
SAIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dados")
os.makedirs(SAIDA, exist_ok=True)
import glob

for f in glob.glob(SAIDA + "/*"):
    os.remove(f)
por_modulo = {}
for r in registros:
    por_modulo.setdefault(r[1], []).append(r)


def gravar(n, o):
    open(f"{SAIDA}/{n}.json", "w", encoding="utf-8").write(json.dumps(o, ensure_ascii=False, separators=(",", ":")))


for m, L in por_modulo.items():
    gravar("reg-" + m, L)
resumo = {}
nomes = {}
for r in registros:
    resumo[(r[1], r[2])] = resumo.get((r[1], r[2]), 0) + 1
    for k in ("atendente", "colaborador", "operador", "responsavel", "consultor", "gestor", "diretor"):
        v = r[3].get(k)
        if v and "@" not in v:
            nomes[v] = nomes.get(v, 0) + 1
gravar(
    "base",
    {
        "ancora": str(HOJE),
        "modulos": {m: len(L) for m, L in por_modulo.items()},
        "resumo": [[a, b, n] for (a, b), n in resumo.items()],
        "nomes": list(nomes.items()),
        "config": configuracao,
        "membros": membros,
        "pessoas": pessoas,
        "perfis": perfis,
        "presenca": presencas,
        "ciencia": ciencias,
        "mensagens": mensagens,
        "historico": historico,
    },
)
if __name__ == "__main__":
    print(contador[0], {m: len(L) for m, L in por_modulo.items()})
    print(sum(os.path.getsize(f) for f in glob.glob(SAIDA + "/*")))
