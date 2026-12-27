-- Pergunta: como a receita evoluiu mês a mês e o crescimento veio de mais pedidos ou de pedidos maiores?
WITH mensal AS (
    SELECT
        mes,
        count(*)                          AS pedidos,
        round(sum(receita), 2)            AS receita,
        round(sum(receita) / count(*), 2) AS ticket_medio
    FROM pedidos_entregues
    GROUP BY mes
)
SELECT
    mes,
    pedidos,
    receita,
    ticket_medio,
    round(100.0 * (receita - lag(receita) OVER (ORDER BY mes)) / lag(receita) OVER (ORDER BY mes), 1) AS crescimento_pct
FROM mensal
ORDER BY mes;
