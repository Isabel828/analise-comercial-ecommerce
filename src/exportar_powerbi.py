"""Exporta as tabelas tratadas em modelo estrela (fato e dimensões) para o Power BI."""

from src.analise import nome_categoria
from src.banco import RAIZ, conectar

PASTA_SAIDA = RAIZ / "powerbi" / "dados"

CONSULTAS = {
    "fato_pedidos": """
        SELECT
            pedido_id, cliente_id, estado, CAST(data_compra AS DATE) AS data_compra, mes,
            round(receita, 2) AS receita, round(frete, 2) AS frete, qtd_itens,
            dias_entrega, atrasado, dias_atraso, a.nota
        FROM pedidos_entregues
        LEFT JOIN avaliacoes a USING (pedido_id)
    """,
    "fato_itens": """
        SELECT i.pedido_id, i.item, i.produto_id, i.vendedor_id, i.categoria,
               round(i.preco, 2) AS preco, round(i.frete, 2) AS frete
        FROM itens i
        WHERE i.pedido_id IN (SELECT pedido_id FROM pedidos_entregues)
    """,
    "dim_clientes": """
        SELECT cliente_id, any_value(estado) AS estado, any_value(cidade) AS cidade,
               count(*) AS pedidos, min(CAST(data_compra AS DATE)) AS primeira_compra
        FROM pedidos_entregues
        GROUP BY cliente_id
    """,
    "dim_vendedores": """
        SELECT seller_id AS vendedor_id, seller_state AS estado, seller_city AS cidade
        FROM bruto_sellers
    """,
}


def main() -> None:
    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)
    con = conectar()
    for nome, sql in CONSULTAS.items():
        df = con.execute(sql).df()
        if "categoria" in df.columns:
            df["categoria"] = df["categoria"].map(nome_categoria)
        df.to_csv(PASTA_SAIDA / f"{nome}.csv", index=False, sep=";", decimal=",", encoding="utf-8-sig")
        print(f"{nome}: {len(df):,} linhas".replace(",", "."))


if __name__ == "__main__":
    main()
