"""Testa as regras de tratamento e as consultas com uma base pequena montada à mão."""

import pandas as pd
import pytest

from src.banco import TABELAS, conectar, consultar

PEDIDOS = [
    # pedido, cliente, status, compra, entrega, prevista
    ("p1", "c1", "delivered", "2017-03-10 10:00:00", "2017-03-15 10:00:00", "2017-03-20 00:00:00"),  # no prazo
    ("p2", "c1", "delivered", "2017-04-02 09:00:00", "2017-04-20 09:00:00", "2017-04-15 00:00:00"),  # 5 dias de atraso
    ("p3", "c2", "delivered", "2017-04-05 12:00:00", "2017-04-09 12:00:00", "2017-04-30 00:00:00"),  # no prazo
    ("p4", "c3", "canceled", "2017-04-06 12:00:00", None, "2017-04-30 00:00:00"),                    # cancelado
    ("p5", "c4", "delivered", "2016-10-01 12:00:00", "2016-10-10 12:00:00", "2016-10-20 00:00:00"),  # fora do período
]

ITENS = [
    ("p1", 1, "prod1", "v1", 100.0, 10.0),
    ("p1", 2, "prod2", "v1", 50.0, 5.0),
    ("p2", 1, "prod1", "v1", 200.0, 20.0),
    ("p3", 1, "prod3", "v2", 50.0, 15.0),
    ("p4", 1, "prod3", "v2", 999.0, 1.0),
    ("p5", 1, "prod3", "v2", 80.0, 8.0),
]

AVALIACOES = [
    ("r1", "p1", 5, "2017-03-16 10:00:00"),
    ("r2", "p2", 4, "2017-04-21 10:00:00"),
    ("r3", "p2", 1, "2017-04-25 10:00:00"),  # mais recente: vale esta
    ("r4", "p3", 5, "2017-04-10 10:00:00"),
]


@pytest.fixture(scope="module")
def con(tmp_path_factory):
    pasta = tmp_path_factory.mktemp("brutos")
    pd.DataFrame(
        [(p, f"id_{c}", s, compra, None, None, entrega, prevista) for p, c, s, compra, entrega, prevista in PEDIDOS],
        columns=["order_id", "customer_id", "order_status", "order_purchase_timestamp", "order_approved_at",
                 "order_delivered_carrier_date", "order_delivered_customer_date", "order_estimated_delivery_date"],
    ).to_csv(pasta / TABELAS["bruto_orders"], index=False)
    pd.DataFrame(
        [(f"id_{c}", c, "01000", "sao paulo", "SP" if c != "c2" else "RJ") for c in ["c1", "c1", "c2", "c3", "c4"]],
        columns=["customer_id", "customer_unique_id", "customer_zip_code_prefix", "customer_city", "customer_state"],
    ).drop_duplicates().to_csv(pasta / TABELAS["bruto_customers"], index=False)
    pd.DataFrame(
        [(p, i, prod, v, "2017-01-01 00:00:00", preco, frete) for p, i, prod, v, preco, frete in ITENS],
        columns=["order_id", "order_item_id", "product_id", "seller_id", "shipping_limit_date", "price", "freight_value"],
    ).to_csv(pasta / TABELAS["bruto_order_items"], index=False)
    pd.DataFrame(
        [("prod1", "beleza_saude"), ("prod2", "beleza_saude"), ("prod3", None)],
        columns=["product_id", "product_category_name"],
    ).to_csv(pasta / TABELAS["bruto_products"], index=False)
    pd.DataFrame(
        [(r, p, n, "", "", resp, resp) for r, p, n, resp in AVALIACOES],
        columns=["review_id", "order_id", "review_score", "review_comment_title", "review_comment_message",
                 "review_creation_date", "review_answer_timestamp"],
    ).to_csv(pasta / TABELAS["bruto_order_reviews"], index=False)
    pd.DataFrame(
        [("p1", 1, "credit_card", 6, 165.0), ("p2", 1, "boleto", 1, 220.0), ("p3", 1, "credit_card", 1, 65.0)],
        columns=["order_id", "payment_sequential", "payment_type", "payment_installments", "payment_value"],
    ).to_csv(pasta / TABELAS["bruto_order_payments"], index=False)
    pd.DataFrame([("v1", "01000", "sao paulo", "SP"), ("v2", "20000", "rio de janeiro", "RJ")],
                 columns=["seller_id", "seller_zip_code_prefix", "seller_city", "seller_state"],
                 ).to_csv(pasta / TABELAS["bruto_sellers"], index=False)
    return conectar(pasta)


def test_periodo_e_status(con):
    entregues = con.execute("SELECT pedido_id FROM pedidos_entregues ORDER BY 1").fetchall()
    assert [p for (p,) in entregues] == ["p1", "p2", "p3"]


def test_atraso_em_dias(con):
    linhas = dict(con.execute("SELECT pedido_id, dias_atraso FROM pedidos_entregues").fetchall())
    assert linhas == {"p1": 0, "p2": 5, "p3": 0}


def test_avaliacao_mais_recente(con):
    assert con.execute("SELECT nota FROM avaliacoes WHERE pedido_id = 'p2'").fetchone()[0] == 1


def test_receita_mensal_e_crescimento(con):
    df = consultar(con, "01_receita_mensal.sql")
    assert df["receita"].tolist() == [150.0, 250.0]
    assert df["ticket_medio"].tolist() == [150.0, 125.0]
    assert df["crescimento_pct"].iloc[1] == pytest.approx(66.7)


def test_categoria_sem_nome(con):
    df = consultar(con, "02_categorias.sql")
    assert df.set_index("categoria")["receita"].to_dict() == {"beleza saude": 350.0, "sem categoria": 50.0}
    assert df["acumulado_pct"].iloc[-1] == 100.0


def test_atraso_e_nota(con):
    df = consultar(con, "03_atraso_avaliacao.sql").set_index("faixa_atraso")
    assert df.loc["1. No prazo", "nota_media"] == 5.0
    assert df.loc["3. De 4 a 7 dias", "notas_baixas_pct"] == 100.0


def test_recompra(con):
    df = consultar(con, "05_recompra.sql").set_index("grupo")
    assert df.loc["1 pedido", "clientes"] == 1
    assert df.loc["2 pedidos", "clientes"] == 1
    assert df.loc["2 pedidos", "receita"] == 350.0


def test_pagamento_parcelado(con):
    df = consultar(con, "06_pagamentos.sql").set_index("forma")
    assert df.loc["Crédito 6x ou mais", "ticket_medio"] == 150.0
    assert df.loc["Boleto", "pedidos"] == 1


def test_atraso_mensal(con):
    df = consultar(con, "07_atraso_mensal.sql")
    assert df["atrasados_pct"].tolist() == [0.0, 50.0]
    assert df["prazo_real_mediana"].tolist() == [5.0, 11.0]


def test_vendedores_pequenos(con):
    df = consultar(con, "08_vendedores.sql")
    assert df["faixa"].tolist() == ["0. Menos de 50 pedidos"]
    assert df["vendedores"].iloc[0] == 2
    assert df["receita_pct"].iloc[0] == 100.0
