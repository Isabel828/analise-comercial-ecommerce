-- Pergunta: como o cliente paga e o parcelamento acompanha pedidos maiores?
WITH por_pedido AS (
    SELECT
        pg.pedido_id,
        arg_max(pg.forma, pg.valor) AS forma_principal,
        max(pg.parcelas)            AS parcelas
    FROM pagamentos pg
    GROUP BY pg.pedido_id
)
SELECT
    CASE
        WHEN pp.forma_principal <> 'credit_card' THEN
            CASE pp.forma_principal
                WHEN 'boleto'     THEN 'Boleto'
                WHEN 'voucher'    THEN 'Voucher'
                WHEN 'debit_card' THEN 'Cartão de débito'
                ELSE pp.forma_principal
            END
        WHEN pp.parcelas <= 1 THEN 'Crédito à vista'
        WHEN pp.parcelas <= 5 THEN 'Crédito 2 a 5x'
        ELSE 'Crédito 6x ou mais'
    END                                                AS forma,
    count(*)                                           AS pedidos,
    round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS pedidos_pct,
    round(avg(p.receita), 2)                           AS ticket_medio
FROM pedidos_entregues p
JOIN por_pedido pp USING (pedido_id)
GROUP BY 1
ORDER BY ticket_medio DESC;
