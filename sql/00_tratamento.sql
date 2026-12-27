-- Tratamento: cria tabelas limpas a partir dos CSVs brutos.
-- Período analisado: jan/2017 a ago/2018 (meses completos).
-- 2016 tem poucos pedidos e set-out/2018 estão incompletos na base.

CREATE OR REPLACE TABLE pedidos AS
SELECT
    o.order_id                                   AS pedido_id,
    c.customer_unique_id                         AS cliente_id,
    c.customer_state                             AS estado,
    c.customer_city                              AS cidade,
    o.order_status                               AS status,
    o.order_purchase_timestamp                   AS data_compra,
    CAST(date_trunc('month', o.order_purchase_timestamp) AS DATE) AS mes,
    o.order_delivered_customer_date              AS data_entrega,
    o.order_estimated_delivery_date              AS data_prevista,
    date_diff('day', o.order_purchase_timestamp, o.order_delivered_customer_date) AS dias_entrega,
    CASE
        WHEN o.order_delivered_customer_date IS NULL THEN NULL
        ELSE CAST(o.order_delivered_customer_date AS DATE) > CAST(o.order_estimated_delivery_date AS DATE)
    END                                          AS atrasado,
    CASE
        WHEN o.order_delivered_customer_date IS NULL THEN NULL
        ELSE greatest(date_diff('day', CAST(o.order_estimated_delivery_date AS DATE),
                                       CAST(o.order_delivered_customer_date AS DATE)), 0)
    END                                          AS dias_atraso
FROM bruto_orders o
JOIN bruto_customers c USING (customer_id)
WHERE o.order_purchase_timestamp >= TIMESTAMP '2017-01-01'
  AND o.order_purchase_timestamp <  TIMESTAMP '2018-09-01';

CREATE OR REPLACE TABLE itens AS
SELECT
    i.order_id                                   AS pedido_id,
    i.order_item_id                              AS item,
    i.product_id                                 AS produto_id,
    i.seller_id                                  AS vendedor_id,
    coalesce(replace(p.product_category_name, '_', ' '), 'sem categoria') AS categoria,
    i.price                                      AS preco,
    i.freight_value                              AS frete
FROM bruto_order_items i
LEFT JOIN bruto_products p USING (product_id)
WHERE i.order_id IN (SELECT pedido_id FROM pedidos);

-- Alguns pedidos têm mais de uma avaliação: fica a mais recente.
CREATE OR REPLACE TABLE avaliacoes AS
SELECT pedido_id, nota
FROM (
    SELECT
        order_id AS pedido_id,
        review_score AS nota,
        row_number() OVER (PARTITION BY order_id ORDER BY review_answer_timestamp DESC) AS ordem
    FROM bruto_order_reviews
)
WHERE ordem = 1
  AND pedido_id IN (SELECT pedido_id FROM pedidos);

CREATE OR REPLACE TABLE pagamentos AS
SELECT
    order_id             AS pedido_id,
    payment_type         AS forma,
    payment_installments AS parcelas,
    payment_value        AS valor
FROM bruto_order_payments
WHERE order_id IN (SELECT pedido_id FROM pedidos);

-- Receita considera só pedidos entregues: cancelados e indisponíveis não geraram venda.
CREATE OR REPLACE VIEW pedidos_entregues AS
SELECT
    p.*,
    t.receita,
    t.frete,
    t.qtd_itens
FROM pedidos p
JOIN (
    SELECT pedido_id, sum(preco) AS receita, sum(frete) AS frete, count(*) AS qtd_itens
    FROM itens
    GROUP BY pedido_id
) t USING (pedido_id)
WHERE p.status = 'delivered';
