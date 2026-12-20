#!/usr/bin/env python3
"""
Gera dados FICTÍCIOS de operação de plano de saúde para estudo.
Nenhum dado real de saúde. Seed fixa = resultado reproduzível.
Saída: dados/*.csv (modelo estrela: fato + dimensões)
"""
import csv, random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)
BASE = Path(__file__).parent / "dados"
BASE.mkdir(exist_ok=True)

ESPECIALIDADES = ["Clínica Médica", "Cardiologia", "Ortopedia", "Pediatria",
                  "Ginecologia", "Dermatologia", "Oftalmologia", "Psiquiatria"]
PROCEDIMENTOS = [
    ("Consulta ambulatorial", 120, 350), ("Exame laboratorial", 40, 280),
    ("Raio-X", 90, 320), ("Ultrassonografia", 180, 650),
    ("Ressonância magnética", 700, 1800), ("Fisioterapia (sessão)", 80, 200),
    ("Internação clínica (diária)", 900, 2500), ("Cirurgia eletiva", 3500, 12000),
    ("Atendimento de urgência", 250, 900), ("Terapia ocupacional", 90, 220),
]
CIDADES = ["Rio de Janeiro", "Niterói", "Duque de Caxias", "Nova Iguaçu", "São Gonçalo"]
PLANOS = [("Essencial", 289.90), ("Completo", 459.90), ("Premium", 789.90)]

# Dimensão beneficiários (fictícios)
beneficiarios = []
for i in range(1, 601):
    plano, mensalidade = random.choice(PLANOS)
    beneficiarios.append({
        "id_beneficiario": i,
        "faixa_etaria": random.choice(["0-18", "19-30", "31-45", "46-60", "61+"]),
        "sexo": random.choice(["F", "M"]),
        "cidade": random.choice(CIDADES),
        "plano": plano,
        "mensalidade": mensalidade,
    })

# Dimensão prestadores (fictícios)
prestadores = []
for i in range(1, 41):
    prestadores.append({
        "id_prestador": i,
        "nome_prestador": f"Prestador Fictício {i:02d}",
        "especialidade": random.choice(ESPECIALIDADES),
        "cidade": random.choice(CIDADES),
        "tipo": random.choice(["Hospital", "Clínica", "Laboratório", "Consultório"]),
    })

# Dimensão procedimentos
procedimentos = [{"id_procedimento": i + 1, "nome_procedimento": nome,
                  "valor_minimo": vmin, "valor_maximo": vmax}
                 for i, (nome, vmin, vmax) in enumerate(PROCEDIMENTOS)]

# Fato atendimentos: 12 meses de 2025, ~6000 registros
atendimentos = []
inicio = date(2025, 1, 1)
for i in range(1, 6001):
    dia = inicio + timedelta(days=random.randrange(365))
    # sazonalidade leve: mais atendimentos no inverno (jun-ago)
    proc = random.choices(procedimentos,
                          weights=[30, 25, 8, 8, 4, 7, 3, 2, 8, 5])[0]
    valor = round(random.uniform(proc["valor_minimo"], proc["valor_maximo"]), 2)
    atendimentos.append({
        "id_atendimento": i,
        "data_atendimento": dia.isoformat(),
        "ano_mes": dia.strftime("%Y-%m"),
        "id_beneficiario": random.randint(1, 600),
        "id_prestador": random.randint(1, 40),
        "id_procedimento": proc["id_procedimento"],
        "quantidade": 1,
        "valor": valor,
    })
atendimentos.sort(key=lambda r: r["data_atendimento"])

def salvar(nome, linhas):
    with open(BASE / nome, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()))
        w.writeheader(); w.writerows(linhas)
    print(f"{nome}: {len(linhas)} linhas")

salvar("dim_beneficiarios.csv", beneficiarios)
salvar("dim_prestadores.csv", prestadores)
salvar("dim_procedimentos.csv", procedimentos)
salvar("fato_atendimentos.csv", atendimentos)
print("Dados fictícios gerados em", BASE)
