-- Pergunta: em quais estados o frete e o atraso pesam mais para o cliente?
SELECT
    estado,
    count(*)                                            AS pedidos,
    round(sum(receita), 2)                              AS receita,
    round(sum(receita) / count(*), 2)                   AS ticket_medio,
    round(100.0 * sum(frete) / sum(receita), 1)         AS frete_sobre_receita_pct,
    round(median(dias_entrega), 0)                      AS dias_entrega_mediana,
    round(100.0 * avg(CASE WHEN atrasado THEN 1 ELSE 0 END), 1) AS atrasados_pct
FROM pedidos_entregues
GROUP BY estado
ORDER BY receita DESC;
