-- Pergunta: a receita depende de poucos vendedores? Quanto da receita está com vendedores mal avaliados?
-- Considera vendedores com pelo menos 50 pedidos, para que a nota média seja estável.
WITH por_vendedor AS (
    SELECT
        i.vendedor_id,
        count(DISTINCT i.pedido_id)                                  AS pedidos,
        sum(i.preco)                                                 AS receita,
        avg(a.nota)                                                  AS nota_media,
        avg(CASE WHEN p.atrasado THEN 1 ELSE 0 END)                  AS atrasados
    FROM itens i
    JOIN pedidos_entregues p USING (pedido_id)
    LEFT JOIN avaliacoes a USING (pedido_id)
    GROUP BY i.vendedor_id
),
total AS (
    SELECT sum(receita) AS receita_total FROM por_vendedor
)
SELECT
    CASE
        WHEN pedidos < 50     THEN '0. Menos de 50 pedidos'
        WHEN nota_media < 3.5 THEN '1. Nota abaixo de 3,5'
        WHEN nota_media < 4.0 THEN '2. Nota de 3,5 a 4,0'
        WHEN nota_media < 4.5 THEN '3. Nota de 4,0 a 4,5'
        ELSE                       '4. Nota 4,5 ou mais'
    END                                                              AS faixa,
    count(*)                                                         AS vendedores,
    round(sum(receita), 2)                                           AS receita,
    round(100.0 * sum(receita) / any_value(t.receita_total), 1)      AS receita_pct,
    round(100.0 * avg(atrasados), 1)                                 AS atrasados_pct
FROM por_vendedor, total t
GROUP BY faixa
ORDER BY faixa;
