# Guia Excel avançado — técnicas aplicadas a este conjunto de dados

> Guia de estudo: as fórmulas abaixo usam os nomes reais das colunas dos CSVs em `dados/`.
> A planilha de prática **`planilha-indicadores-saude.xlsx`** já vem montada neste
> repositório (abas `Resumo`, `fato_atendimentos` e as três dimensões, com tabelas
> estruturadas, validação de dados, formatação condicional e fórmulas
> SOMASES/CONT.SES/MÉDIASES e ÍNDICE+CORRESP) — abra e confira as fórmulas nas células.
> Para reproduzir do zero, abra `fato_atendimentos.csv` no Excel e salve como `.xlsx`.
> Suponha a fato na aba
> `fato_atendimentos`, com colunas: A `id_atendimento`, B `data_atendimento`, C `ano_mes`,
> D `id_beneficiario`, E `id_prestador`, F `id_procedimento`, G `quantidade`, H `valor`
> (6.000 linhas de dados: linhas 2 a 6001). Importe as dimensões em abas próprias
> (`dim_beneficiarios`, `dim_prestadores`, `dim_procedimentos`).

## 1. Tabela (estruturada)
Selecione os dados → **Inserir → Tabela** e nomeie `tb_atendimentos`. Fórmulas passam a usar
nomes de coluna: `=SOMA(tb_atendimentos[valor])` — mais legível e expande sozinha.

## 2. SOMASES / CONT.SES (agregação com critérios)
Custo total de um mês:
```excel
=SOMASES(H:H; C:C; "2025-06")
```
Atendimentos de um prestador num mês:
```excel
=CONT.SES(E:E; 7; C:C; "2025-06")
```
Custo de um procedimento acima de R$ 1.000:
```excel
=SOMASES(H:H; F:F; 8; H:H; ">1000")
```

## 3. ÍNDICE + CORRESP (e XLOOKUP) — trazer nome do procedimento
Na coluna I da fato, nome do procedimento a partir de `id_procedimento` (F):
```excel
=ÍNDICE(dim_procedimentos!$B:$B; CORRESP($F2; dim_procedimentos!$A:$A; 0))
```
No Excel 365, equivalente moderno:
```excel
=XLOOKUP($F2; dim_procedimentos!$A:$A; dim_procedimentos!$B:$B; "não encontrado")
```
PROCV clássico (só busca à direita; prefira ÍNDICE+CORRESP/XLOOKUP):
```excel
=PROCV($F2; dim_procedimentos!$A:$B; 2; FALSO)
```

## 4. Tabela Dinâmica
**Inserir → Tabela Dinâmica** sobre `tb_atendimentos`:
- Linhas: `ano_mes`; Valores: Soma de `valor`, Contagem de `id_atendimento`,
  Média de `valor` → reproduz a Consulta 1 do SQL.
- Com a coluna auxiliar do nome do procedimento: Linhas = nome, Valores = Soma de `valor`,
  ordenar decrescente → top procedimentos (Consulta 3).
- Agrupe `data_atendimento` por mês/trimestre arrastando o campo para Linhas.

## 5. Formatação condicional
- Selecione a coluna de variação mensal da dinâmica/resumo → **Formatação Condicional →
  Escalas de Cor** ou regras "maior que 0 = verde / menor que 0 = vermelho".
- Destaque atendimentos caros: regra de fórmula `=$H2>5000` aplicada a A2:H6001.

## 6. Validação de dados
Numa célula de parâmetro (ex.: mês de análise), **Dados → Validação de Dados → Lista**:
`2025-01,2025-02,...,2025-12`. Depois use a célula nas fórmulas:
```excel
=SOMASES(H:H; C:C; $K$1)
```

## 7. Funções úteis do dia a dia
```excel
=SEERRO(ÍNDICE(...); "—")                 ' trata erro de busca
=CONT.SE(C:C; "2025-06")                  ' contagem simples
=MÉDIASES(H:H; C:C; "2025-06")            ' custo médio do mês
=ÚNICO(D2:D6001)                          ' beneficiários distintos (365)
```

## Limites honestos
Planilha de prática de estudo incluída (`planilha-indicadores-saude.xlsx`), sobre dados
100% fictícios, com os totais conferindo com `resultados/kpis.md`. É exercício de Excel
avançado de quem busca a primeira oportunidade em dados — não é experiência profissional
nem relatório entregue para cliente. O Power BI continua só como guia, sem `.pbix`.
