"""Carrega os CSVs da Olist no DuckDB e aplica o tratamento de sql/00_tratamento.sql."""

from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parent.parent
PASTA_SQL = RAIZ / "sql"
PASTA_BRUTOS = RAIZ / "dados" / "brutos"

TABELAS = {
    "bruto_orders": "olist_orders_dataset.csv",
    "bruto_order_items": "olist_order_items_dataset.csv",
    "bruto_order_payments": "olist_order_payments_dataset.csv",
    "bruto_order_reviews": "olist_order_reviews_dataset.csv",
    "bruto_customers": "olist_customers_dataset.csv",
    "bruto_products": "olist_products_dataset.csv",
    "bruto_sellers": "olist_sellers_dataset.csv",
}


def ler_sql(nome: str) -> str:
    return (PASTA_SQL / nome).read_text(encoding="utf-8")


def conectar(pasta_brutos: Path = PASTA_BRUTOS) -> duckdb.DuckDBPyConnection:
    """Abre um banco em memória com as tabelas brutas e as tabelas tratadas."""
    faltando = [arquivo for arquivo in TABELAS.values() if not (pasta_brutos / arquivo).exists()]
    if faltando:
        raise FileNotFoundError(
            f"Arquivos não encontrados em {pasta_brutos}: {', '.join(faltando)}. "
            "Veja dados/README.md para baixar a base."
        )
    con = duckdb.connect()
    for tabela, arquivo in TABELAS.items():
        caminho = (pasta_brutos / arquivo).as_posix()
        con.execute(f"CREATE TABLE {tabela} AS SELECT * FROM read_csv_auto('{caminho}', header = true)")
    con.execute(ler_sql("00_tratamento.sql"))
    return con


def consultar(con: duckdb.DuckDBPyConnection, nome_sql: str):
    """Executa um arquivo da pasta sql/ e devolve um DataFrame."""
    return con.execute(ler_sql(nome_sql)).df()
