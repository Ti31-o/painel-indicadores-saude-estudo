# Guia Power BI — reconstruir o painel (para fazer no seu computador)

> **Honestidade:** nenhum arquivo `.pbix` foi criado aqui — não há Power BI neste ambiente.
> Este guia é o passo a passo para você construir o painel no **Power BI Desktop (gratuito)**
> usando os CSVs fictícios da pasta `dados/`. Depois de construir, aí sim vira evidência prática.

## 1. Importar os dados
1. Abra o Power BI Desktop → **Página inicial → Obter dados → Texto/CSV**.
2. Importe os 4 arquivos de `dados/`: `fato_atendimentos.csv`, `dim_beneficiarios.csv`,
   `dim_prestadores.csv`, `dim_procedimentos.csv`.
3. Em `fato_atendimentos`, confira os tipos: `data_atendimento` = Data, `valor` = Número decimal,
   IDs = Número inteiro. Em `dim_beneficiarios`, `mensalidade` = Número decimal.

## 2. Tabela de datas (necessária para inteligência de tempo)
**Modelagem → Nova tabela:**
```dax
dim_calendario = CALENDAR(DATE(2025,1,1), DATE(2025,12,31))
```
Depois adicione colunas calculadas:
```dax
ano = YEAR(dim_calendario[Date])
mes = MONTH(dim_calendario[Date])
ano_mes = FORMAT(dim_calendario[Date], "YYYY-MM")
```
Marque `dim_calendario` como **tabela de datas** (Modelagem → Marcar como tabela de datas).

## 3. Modelo estrela e relacionamentos
Em **Exibição de modelo**, crie relacionamentos (muitos-para-um, direção única dimensão → fato):
- `fato_atendimentos[id_beneficiario]` → `dim_beneficiarios[id_beneficiario]`
- `fato_atendimentos[id_prestador]` → `dim_prestadores[id_prestador]`
- `fato_atendimentos[id_procedimento]` → `dim_procedimentos[id_procedimento]`
- `fato_atendimentos[data_atendimento]` → `dim_calendario[Date]`

Isso é o **modelo estrela (star schema)**: uma tabela fato no centro (medidas numéricas:
`valor`, `quantidade`) cercada de dimensões que descrevem quem, onde, o quê e quando.

## 4. Medidas DAX (Modelagem → Nova medida, na fato)
```dax
Total Atendimentos = COUNTROWS(fato_atendimentos)

Custo Total = SUM(fato_atendimentos[valor])

Custo Médio = DIVIDE([Custo Total], [Total Atendimentos])

Beneficiários Atendidos = DISTINCTCOUNT(fato_atendimentos[id_beneficiario])

Custo por Beneficiário = DIVIDE([Custo Total], [Beneficiários Atendidos])

Custo Mês Anterior =
CALCULATE([Custo Total], DATEADD(dim_calendario[Date], -1, MONTH))

Variação % Mês Anterior =
DIVIDE([Custo Total] - [Custo Mês Anterior], [Custo Mês Anterior])

Custo Mesmo Mês Ano Anterior =
CALCULATE([Custo Total], SAMEPERIODLASTYEAR(dim_calendario[Date]))

Receita Fictícia Anual =
SUMX(dim_beneficiarios, dim_beneficiarios[mensalidade] * 12)

Sinistralidade Fictícia % =
DIVIDE([Custo Total], [Receita Fictícia Anual])

Ranking Procedimento =
RANKX(ALL(dim_procedimentos[nome_procedimento]), [Custo Total])
```
Formate `Variação %` e `Sinistralidade` como porcentagem; custos como moeda (R$).

## 5. Visuais para montar (1 página)
1. **Cartões** no topo: Total Atendimentos, Custo Total, Custo Médio,
   Custo por Beneficiário, Sinistralidade Fictícia %.
2. **Gráfico de linhas/colunas**: eixo `dim_calendario[ano_mes]`, valor `Custo Total`
   (adicione `Variação % Mês Anterior` como dica de ferramenta).
3. **Gráfico de barras**: `dim_procedimentos[nome_procedimento]` x `Custo Total` (top procedimentos).
4. **Gráfico de barras**: `dim_prestadores[especialidade]` x `Custo Total`.
5. **Matriz**: linhas `dim_beneficiarios[plano]`, valores Total Atendimentos, Custo Total,
   Custo por Beneficiário, Sinistralidade Fictícia %.
6. **Segmentações (slicers)**: plano, cidade, especialidade, ano_mes.

## 6. Conferência
Compare os cartões com `resultados/kpis.md`: 6.000 atendimentos, custo total ≈ R$ 2.892.718,91,
sinistralidade fictícia ≈ 78,9%. Se bater, o modelo está certo.

## Limites honestos
Dados fictícios gerados por script; painel ainda não construído — este guia é o roteiro.
Construir seguindo o guia é o exercício que transforma isso em prática de Power BI.
