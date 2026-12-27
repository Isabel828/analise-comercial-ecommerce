-- Pergunta: o atraso é constante ou aparece em meses de pico? O prazo prometido é realista?
SELECT
    mes,
    count(*)                                                                                   AS pedidos,
    round(100.0 * avg(CASE WHEN atrasado THEN 1 ELSE 0 END), 1)                                AS atrasados_pct,
    round(median(date_diff('day', CAST(data_compra AS DATE), CAST(data_prevista AS DATE))), 0) AS prazo_prometido_mediana,
    round(median(dias_entrega), 0)                                                             AS prazo_real_mediana
FROM pedidos_entregues
WHERE atrasado IS NOT NULL
GROUP BY mes
ORDER BY mes;
