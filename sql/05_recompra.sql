-- Pergunta: os clientes voltam a comprar?
WITH por_cliente AS (
    SELECT
        cliente_id,
        count(*)     AS pedidos,
        sum(receita) AS receita
    FROM pedidos_entregues
    GROUP BY cliente_id
)
SELECT
    CASE WHEN pedidos = 1 THEN '1 pedido' WHEN pedidos = 2 THEN '2 pedidos' ELSE '3 ou mais' END AS grupo,
    count(*)                                               AS clientes,
    round(100.0 * count(*) / sum(count(*)) OVER (), 1)     AS clientes_pct,
    round(sum(receita), 2)                                 AS receita,
    round(100.0 * sum(receita) / sum(sum(receita)) OVER (), 1) AS receita_pct
FROM por_cliente
GROUP BY grupo
ORDER BY grupo;
