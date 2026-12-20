-- ============================================================
-- consultas.sql — SQL intermediário (JOINs, agregações, CTEs,
-- funções de janela). Dialeto: SQLite (executa via executar_sql.py).
-- Os mesmos conceitos valem em Databricks/Spark SQL, SQL Server
-- e PostgreSQL, com ajustes de sintaxe de data.
-- Dados 100% fictícios, projeto de estudo.
-- ============================================================

-- Consulta 1: custo e volume por mês (agregação + JOIN)
SELECT
    f.ano_mes,
    COUNT(*)                    AS total_atendimentos,
    ROUND(SUM(f.valor), 2)      AS custo_total,
    ROUND(AVG(f.valor), 2)      AS custo_medio
FROM fato_atendimentos f
GROUP BY f.ano_mes
ORDER BY f.ano_mes;

-- Consulta 2: variação mês a mês com LAG (função de janela)
WITH mensal AS (
    SELECT ano_mes, SUM(valor) AS custo_total, COUNT(*) AS atendimentos
    FROM fato_atendimentos
    GROUP BY ano_mes
)
SELECT
    ano_mes,
    ROUND(custo_total, 2) AS custo_total,
    atendimentos,
    ROUND(LAG(custo_total) OVER (ORDER BY ano_mes), 2) AS custo_mes_anterior,
    ROUND(100.0 * (custo_total - LAG(custo_total) OVER (ORDER BY ano_mes))
          / LAG(custo_total) OVER (ORDER BY ano_mes), 2) AS variacao_pct
FROM mensal
ORDER BY ano_mes;

-- Consulta 3: top procedimentos por custo, com RANK (JOIN + janela)
SELECT
    p.nome_procedimento,
    COUNT(*)               AS quantidade,
    ROUND(SUM(f.valor), 2) AS custo_total,
    RANK() OVER (ORDER BY SUM(f.valor) DESC) AS posicao
FROM fato_atendimentos f
JOIN dim_procedimentos p ON p.id_procedimento = f.id_procedimento
GROUP BY p.nome_procedimento
ORDER BY custo_total DESC;

-- Consulta 4: custo por beneficiário e sinistralidade fictícia por plano
-- (receita fictícia = mensalidade x 12 meses x beneficiários do plano)
WITH custo_plano AS (
    SELECT b.plano,
           COUNT(DISTINCT b.id_beneficiario) AS beneficiarios,
           SUM(f.valor) AS custo_total
    FROM fato_atendimentos f
    JOIN dim_beneficiarios b ON b.id_beneficiario = f.id_beneficiario
    GROUP BY b.plano
),
receita_plano AS (
    SELECT plano, COUNT(*) AS beneficiarios, SUM(mensalidade) * 12 AS receita_anual
    FROM dim_beneficiarios
    GROUP BY plano
)
SELECT
    c.plano,
    c.beneficiarios,
    ROUND(c.custo_total, 2)                          AS custo_total,
    ROUND(c.custo_total / c.beneficiarios, 2)        AS custo_por_beneficiario_ano,
    ROUND(r.receita_anual, 2)                        AS receita_ficticia_anual,
    ROUND(100.0 * c.custo_total / r.receita_anual, 2) AS sinistralidade_ficticia_pct
FROM custo_plano c
JOIN receita_plano r ON r.plano = c.plano
ORDER BY sinistralidade_ficticia_pct DESC;

-- Consulta 5: participação acumulada por especialidade
-- (SUM OVER PARTITION/ORDER — curva ABC de prestadores)
WITH por_especialidade AS (
    SELECT pr.especialidade, SUM(f.valor) AS custo_total
    FROM fato_atendimentos f
    JOIN dim_prestadores pr ON pr.id_prestador = f.id_prestador
    GROUP BY pr.especialidade
)
SELECT
    especialidade,
    ROUND(custo_total, 2) AS custo_total,
    ROUND(100.0 * custo_total / SUM(custo_total) OVER (), 2) AS participacao_pct,
    ROUND(100.0 * SUM(custo_total) OVER (ORDER BY custo_total DESC)
          / SUM(custo_total) OVER (), 2) AS participacao_acumulada_pct
FROM por_especialidade
ORDER BY custo_total DESC;

-- Consulta 6: beneficiários com maior custo, numerados com ROW_NUMBER
-- dentro de cada plano (PARTITION BY)
WITH custo_beneficiario AS (
    SELECT b.id_beneficiario, b.plano, b.faixa_etaria,
           COUNT(*) AS atendimentos, SUM(f.valor) AS custo_total
    FROM fato_atendimentos f
    JOIN dim_beneficiarios b ON b.id_beneficiario = f.id_beneficiario
    GROUP BY b.id_beneficiario, b.plano, b.faixa_etaria
),
ranqueado AS (
    SELECT *,
           ROW_NUMBER() OVER (PARTITION BY plano ORDER BY custo_total DESC) AS posicao_no_plano
    FROM custo_beneficiario
)
SELECT id_beneficiario, plano, faixa_etaria, atendimentos,
       ROUND(custo_total, 2) AS custo_total, posicao_no_plano
FROM ranqueado
WHERE posicao_no_plano <= 5
ORDER BY plano, posicao_no_plano;

-- Consulta 7: custo médio por cidade do prestador x tipo de prestador
SELECT
    pr.cidade,
    pr.tipo,
    COUNT(*)               AS atendimentos,
    ROUND(SUM(f.valor), 2) AS custo_total,
    ROUND(AVG(f.valor), 2) AS custo_medio
FROM fato_atendimentos f
JOIN dim_prestadores pr ON pr.id_prestador = f.id_prestador
GROUP BY pr.cidade, pr.tipo
ORDER BY custo_total DESC;
