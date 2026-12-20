#!/usr/bin/env python3
"""Carrega os CSVs em SQLite (memória), executa cada consulta de
consultas.sql e salva os resultados em resultados/consulta_N.csv.
Falha com erro se qualquer consulta não executar."""
import csv, sqlite3, sys
from pathlib import Path

BASE = Path(__file__).parent
con = sqlite3.connect(":memory:")

for tabela in ["dim_beneficiarios", "dim_prestadores", "dim_procedimentos", "fato_atendimentos"]:
    with open(BASE / "dados" / f"{tabela}.csv", encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    colunas = list(linhas[0].keys())
    con.execute(f"CREATE TABLE {tabela} ({', '.join(colunas)})")
    con.executemany(
        f"INSERT INTO {tabela} VALUES ({', '.join('?' * len(colunas))})",
        [[l[c] for c in colunas] for l in linhas],
    )
    print(f"{tabela}: {len(linhas)} linhas carregadas")

sql = (BASE / "consultas.sql").read_text(encoding="utf-8")
# remove comentários e separa por ';'
sem_comentarios = "\n".join(l for l in sql.splitlines() if not l.strip().startswith("--"))
consultas = [c.strip() for c in sem_comentarios.split(";") if c.strip()]
print(f"\n{len(consultas)} consultas encontradas")

saida = BASE / "resultados"; saida.mkdir(exist_ok=True)
for i, consulta in enumerate(consultas, 1):
    try:
        cur = con.execute(consulta)
    except sqlite3.Error as e:
        print(f"ERRO na consulta {i}: {e}"); sys.exit(1)
    cabecalho = [d[0] for d in cur.description]
    linhas = cur.fetchall()
    with open(saida / f"consulta_{i}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(cabecalho); w.writerows(linhas)
    print(f"consulta_{i}.csv: {len(linhas)} linhas | colunas: {', '.join(cabecalho)}")

print("\nTodas as consultas executaram sem erro.")
