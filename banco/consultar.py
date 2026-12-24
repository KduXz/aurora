"""Carrega a base fictícia em um SQLite local e mostra o resultado das consultas.

Uso: python3 banco/gerar.py && python3 banco/consultar.py [nome da consulta]
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

PASTA = Path(__file__).parent


def carregar(caminho=":memory:"):
    db = sqlite3.connect(caminho)
    db.executescript((PASTA / "esquema.sql").read_text(encoding="utf-8"))
    for arquivo in sorted((PASTA / "dados").glob("reg-*.json")):
        linhas = json.loads(arquivo.read_text(encoding="utf-8"))
        db.executemany(
            "INSERT INTO registros (id, modulo, competencia, dados, criado_por, criado_em) VALUES (?, ?, ?, ?, ?, ?)",
            [(i, m, c, json.dumps(d, ensure_ascii=False), por, em) for i, m, c, d, por, em in linhas],
        )
    db.commit()
    return db


def consultas():
    texto = (PASTA / "consultas.sql").read_text(encoding="utf-8")
    partes = re.split(r"^-- nome: (\w+)$", texto, flags=re.M)[1:]
    return dict(zip(partes[::2], partes[1::2]))


if __name__ == "__main__":
    db, pedida = carregar(), sys.argv[1] if len(sys.argv) > 1 else None
    todas = consultas()
    if pedida and pedida not in todas:
        sys.exit("Consultas disponíveis: " + ", ".join(todas))
    for nome, sql in todas.items():
        if pedida and nome != pedida:
            continue
        cursor = db.execute(sql)
        print(f"\n{nome}")
        print(" | ".join(c[0] for c in cursor.description))
        for linha in cursor:
            print(" | ".join("" if v is None else str(v) for v in linha))
