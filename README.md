# Painel de Indicadores de Saúde — projeto de estudo

Projeto de estudo de **Tiago Otoni Araujo**, criado para praticar as competências de uma vaga
de Analista de Engenharia de Dados Júnior: SQL intermediário, Python, modelagem dimensional,
Power BI e Excel avançado. **Todos os dados são fictícios**, gerados por script com seed fixa —
nenhum dado real de saúde, nenhum dado de empresa.

## O que este projeto demonstra
- **Python**: geração de conjunto de dados reproduzível (`gerar_dados.py`, seed 42) e análise
  de KPIs com pandas (`analise_kpis.py`): custo por beneficiário, sinistralidade fictícia,
  top procedimentos, variação mensal.
- **SQL intermediário** (`consultas.sql`, 7 consultas executáveis): JOINs entre fato e
  dimensões, agregações com `GROUP BY`, CTEs e **funções de janela** — `LAG` (variação mês a
  mês), `RANK` (ranking de procedimentos), `ROW_NUMBER` com `PARTITION BY` (top beneficiários
  por plano) e `SUM() OVER ()` (participação acumulada / curva ABC).
- **Modelagem dimensional**: modelo estrela com `fato_atendimentos` + `dim_beneficiarios`,
  `dim_prestadores`, `dim_procedimentos` (e `dim_calendario` no guia de Power BI).
- **Power BI** (`guia-power-bi.md`): roteiro completo — importação, relacionamentos, medidas
  DAX (`CALCULATE`, `DATEADD`, `SAMEPERIODLASTYEAR`, `RANKX`, `DIVIDE`) e visuais.
- **Excel avançado** (`guia-excel.md` + `planilha-indicadores-saude.xlsx`): planilha de
  prática incluída neste repositório, montada sobre os mesmos dados fictícios — aba
  `Resumo` com lista suspensa de mês (validação de dados), SOMASES/CONT.SES/MÉDIASES,
  resumo mensal com variação, custo por procedimento com ÍNDICE+CORRESP sobre a fato,
  tabelas estruturadas (`tb_atendimentos` e dimensões), formatação condicional e
  validação. Os totais conferem com `resultados/kpis.md` (custo fictício do ano
  R$ 2.892.718,91; custo por beneficiário R$ 4.821,20). O guia explica cada técnica,
  incluindo Tabela Dinâmica e XLOOKUP.

## Como executar
```bash
python3 gerar_dados.py    # cria dados/*.csv (6.000 atendimentos fictícios, 12 meses de 2025)
python3 executar_sql.py   # roda as 7 consultas (SQLite) e salva resultados/consulta_*.csv
python3 analise_kpis.py   # gera resultados/kpis.md e resultados/kpis_mensais.csv
```
Requer Python 3 e pandas (só para `analise_kpis.py`).

## Estrutura
```
gerar_dados.py      gera os CSVs fictícios (seed fixa)
consultas.sql       7 consultas SQL intermediárias comentadas
executar_sql.py     executa as consultas e salva os resultados
analise_kpis.py     KPIs com pandas
guia-power-bi.md    passo a passo + DAX para montar o painel
guia-excel.md       técnicas de Excel avançado com fórmulas
planilha-indicadores-saude.xlsx  planilha de prática (Resumo + fato + dimensões)
dados/              CSVs gerados (fato + dimensões)
resultados/         saídas das consultas e dos KPIs
```

## Databricks, VBA e MicroStrategy — como se conectam (notas de estudo)
- **Databricks**: as consultas de `consultas.sql` rodariam quase iguais num notebook
  Databricks (Spark SQL): carregar os CSVs como tabelas Delta e executar o mesmo SQL —
  `LAG`, `RANK`, `ROW_NUMBER` e CTEs existem no Spark SQL. Não tenho conta Databricks;
  aqui a execução foi em SQLite local, que prova a lógica das consultas.
- **MicroStrategy**: ferramenta de BI corporativa; o equivalente aqui é o painel do guia de
  Power BI — métricas (DAX) sobre o mesmo modelo estrela. Conceito transferível: atributos
  (dimensões) + métricas (medidas) sobre a fato. Sem acesso à ferramenta neste estudo.
- **VBA**: automação de planilhas. Exemplo de macro (texto de estudo, **não executado**)
  para atualizar Tabelas Dinâmicas e salvar com data:
  ```vba
  Sub AtualizarRelatorio()
      Dim pt As PivotTable
      For Each pt In ActiveWorkbook.Worksheets("Resumo").PivotTables
          pt.RefreshTable
      Next pt
      ActiveWorkbook.SaveAs "relatorio_" & Format(Date, "yyyymmdd") & ".xlsx"
  End Sub
  ```

## Limites honestos
- Dados **fictícios**; indicadores (inclusive a sinistralidade) são simulados para estudo.
- **Nenhum `.pbix` foi criado** — o Power BI entra como guia passo a passo para construir
  no Power BI Desktop gratuito e conferir contra `resultados/kpis.md`.
- **A planilha `.xlsx` incluída é prática de estudo** sobre dados fictícios — demonstra
  as fórmulas e recursos acima, não é relatório entregue em ambiente profissional.
- Sem conta Databricks/MicroStrategy; esses itens são notas de equivalência conceitual.
- É projeto de estudo de quem busca a primeira oportunidade em dados — não é experiência
  profissional nem trabalho entregue para cliente.
