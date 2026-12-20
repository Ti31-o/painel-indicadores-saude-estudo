#!/usr/bin/env python3
"""KPIs com pandas sobre os dados fictícios. Gera resultados/kpis.md
e resultados/kpis_mensais.csv."""
from pathlib import Path
import pandas as pd

BASE = Path(__file__).parent
fato = pd.read_csv(BASE / "dados" / "fato_atendimentos.csv", parse_dates=["data_atendimento"])
benef = pd.read_csv(BASE / "dados" / "dim_beneficiarios.csv")
proc = pd.read_csv(BASE / "dados" / "dim_procedimentos.csv")

df = fato.merge(benef, on="id_beneficiario").merge(proc, on="id_procedimento")

custo_total = df["valor"].sum()
n_benef = benef["id_beneficiario"].nunique()
receita = (benef["mensalidade"] * 12).sum()  # receita fictícia anual
sinistralidade = 100 * custo_total / receita

mensal = (df.groupby("ano_mes")
            .agg(atendimentos=("id_atendimento", "count"), custo_total=("valor", "sum"))
            .reset_index())
mensal["custo_medio"] = mensal["custo_total"] / mensal["atendimentos"]
mensal["variacao_custo_pct"] = mensal["custo_total"].pct_change() * 100
mensal.to_csv(BASE / "resultados" / "kpis_mensais.csv", index=False)

top_proc = (df.groupby("nome_procedimento")
              .agg(quantidade=("id_atendimento", "count"), custo_total=("valor", "sum"))
              .sort_values("custo_total", ascending=False))
top_proc["participacao_pct"] = 100 * top_proc["custo_total"] / custo_total

por_plano = (df.groupby("plano")
               .agg(atendimentos=("id_atendimento", "count"), custo_total=("valor", "sum")))

linhas = [
    "# KPIs — painel de indicadores de saúde (dados fictícios, estudo)",
    "",
    f"- Atendimentos no ano: **{len(df):,}**".replace(",", "."),
    f"- Beneficiários fictícios: **{n_benef}**",
    f"- Custo total: **R$ {custo_total:,.2f}**",
    f"- Custo médio por atendimento: **R$ {df['valor'].mean():,.2f}**",
    f"- Custo por beneficiário/ano: **R$ {custo_total / n_benef:,.2f}**",
    f"- Receita fictícia anual (mensalidades): **R$ {receita:,.2f}**",
    f"- Sinistralidade fictícia: **{sinistralidade:.1f}%**",
    "",
    "## Top procedimentos por custo",
    "",
    "| Procedimento | Quantidade | Custo total (R$) | Participação |",
    "|---|---:|---:|---:|",
]
for nome, r in top_proc.iterrows():
    linhas.append(f"| {nome} | {int(r.quantidade)} | {r.custo_total:,.2f} | {r.participacao_pct:.1f}% |")
linhas += ["", "## Custo por plano", "", "| Plano | Atendimentos | Custo total (R$) |", "|---|---:|---:|"]
for plano, r in por_plano.iterrows():
    linhas.append(f"| {plano} | {int(r.atendimentos)} | {r.custo_total:,.2f} |")
linhas += ["", "Detalhe mensal em `kpis_mensais.csv`. Dados 100% fictícios; projeto de estudo, sem uso profissional."]

(BASE / "resultados" / "kpis.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
print("\n".join(linhas[:10]))
print("\nGerados: resultados/kpis.md e resultados/kpis_mensais.csv")
