-- Pergunta: o atraso na entrega derruba a avaliação do cliente?
SELECT
    CASE
        WHEN NOT p.atrasado       THEN '1. No prazo'
        WHEN p.dias_atraso <= 3   THEN '2. Até 3 dias de atraso'
        WHEN p.dias_atraso <= 7   THEN '3. De 4 a 7 dias'
        ELSE                           '4. Mais de 7 dias'
    END                                                         AS faixa_atraso,
    count(*)                                                    AS pedidos,
    round(100.0 * count(*) / sum(count(*)) OVER (), 1)          AS participacao_pct,
    round(avg(a.nota), 2)                                       AS nota_media,
    round(100.0 * avg(CASE WHEN a.nota <= 2 THEN 1 ELSE 0 END), 1) AS notas_baixas_pct
FROM pedidos_entregues p
JOIN avaliacoes a USING (pedido_id)
WHERE p.atrasado IS NOT NULL
GROUP BY faixa_atraso
ORDER BY faixa_atraso;
