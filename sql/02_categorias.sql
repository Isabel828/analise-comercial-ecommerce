-- Pergunta: quais categorias concentram a receita e como elas são avaliadas?
WITH por_categoria AS (
    SELECT
        i.categoria,
        count(DISTINCT i.pedido_id) AS pedidos,
        round(sum(i.preco), 2)      AS receita,
        round(avg(a.nota), 2)       AS nota_media
    FROM itens i
    JOIN pedidos_entregues p USING (pedido_id)
    LEFT JOIN avaliacoes a USING (pedido_id)
    GROUP BY i.categoria
)
SELECT
    row_number() OVER (ORDER BY receita DESC)                                   AS posicao,
    categoria,
    pedidos,
    receita,
    round(100.0 * receita / sum(receita) OVER (), 1)                           AS participacao_pct,
    round(100.0 * sum(receita) OVER (ORDER BY receita DESC) / sum(receita) OVER (), 1) AS acumulado_pct,
    nota_media
FROM por_categoria
ORDER BY receita DESC;
