"""Executa as consultas da pasta sql/, salva os resultados em CSV e gera os gráficos do README."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from src.banco import RAIZ, conectar, consultar

PASTA_RESULTADOS = RAIZ / "resultados"
PASTA_GRAFICOS = RAIZ / "graficos"

CONSULTAS = {
    "receita_mensal": "01_receita_mensal.sql",
    "categorias": "02_categorias.sql",
    "atraso_avaliacao": "03_atraso_avaliacao.sql",
    "estados": "04_estados.sql",
    "recompra": "05_recompra.sql",
    "pagamentos": "06_pagamentos.sql",
    "atraso_mensal": "07_atraso_mensal.sql",
    "vendedores": "08_vendedores.sql",
}

COR = "#1f4e63"
COR_DESTAQUE = "#d9822b"
TEXTO = "#1f272b"
SECUNDARIO = "#6b7780"
GRADE = "#e3e7ea"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.edgecolor": GRADE,
    "axes.labelcolor": SECUNDARIO,
    "xtick.color": SECUNDARIO,
    "ytick.color": SECUNDARIO,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 110,
})


MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]

ACENTOS = {
    "saude": "saúde", "relogios": "relógios", "informatica": "informática", "acessorios": "acessórios",
    "moveis": "móveis", "decoracao": "decoração", "domesticas": "domésticas", "bebes": "bebês",
    "eletronicos": "eletrônicos", "papelaria": "papelaria", "eletroportateis": "eletroportáteis",
    "construcao": "construção", "seguranca": "segurança", "iluminacao": "iluminação",
    "escritorio": "escritório", "musica": "música", "telefonia": "telefonia", "fixa": "fixa",
    "cama mesa banho": "cama, mesa e banho", "esporte lazer": "esporte e lazer",
    "ferramentas jardim": "ferramentas e jardim", "beleza saúde": "beleza e saúde",
    "relógios presentes": "relógios e presentes", "informática acessórios": "informática e acessórios",
    "móveis decoração": "móveis e decoração",
}


def nome_categoria(bruto: str) -> str:
    """Devolve o nome da categoria com acentos, para exibição."""
    nome = " ".join(ACENTOS.get(palavra, palavra) for palavra in bruto.split())
    nome = ACENTOS.get(nome, nome)
    return nome[:1].upper() + nome[1:]


def mes_curto(data) -> str:
    return f"{MESES[data.month - 1]}/{str(data.year)[2:]}"


def moeda(valor: float) -> str:
    texto = f"{valor:,.0f}".replace(",", ".")
    return f"R$ {texto}"


def titulo(ax, principal: str, apoio: str) -> None:
    ax.set_title(principal, loc="left", fontsize=13, fontweight="bold", color=TEXTO, pad=24)
    ax.text(0, 1.02, apoio, transform=ax.transAxes, fontsize=9.5, color=SECUNDARIO)


def grafico_receita_mensal(df) -> None:
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(df["mes"], df["receita"] / 1000, color=COR, linewidth=2)
    ax.scatter(df["mes"], df["receita"] / 1000, color=COR, s=14, zorder=3)
    pico = df.loc[df["receita"].idxmax()]
    ax.scatter([pico["mes"]], [pico["receita"] / 1000], color=COR_DESTAQUE, s=60, zorder=4,
               edgecolor="white", linewidth=2)
    ax.annotate(f"nov/17, Black Friday\n{moeda(pico['receita'])}", (pico["mes"], pico["receita"] / 1000),
                xytext=(-130, -6), textcoords="offset points", fontsize=9, color=TEXTO)
    marcas = df["mes"].iloc[::2]
    ax.set_xticks(marcas)
    ax.set_xticklabels([mes_curto(m) for m in marcas])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f} mil"))
    ax.grid(axis="y", color=GRADE, linewidth=0.8)
    ax.set_ylim(0, 1100)
    titulo(ax, "Receita mensal de pedidos entregues", "jan/2017 a ago/2018 · valor dos produtos, sem frete")
    fig.tight_layout()
    fig.savefig(PASTA_GRAFICOS / "receita_mensal.png")
    plt.close(fig)


def grafico_atraso(df) -> None:
    fig, ax = plt.subplots(figsize=(9, 4.2))
    rotulos = [faixa.split(". ", 1)[1] for faixa in df["faixa_atraso"]]
    cores = [COR] + [COR_DESTAQUE] * (len(df) - 1)
    barras = ax.bar(rotulos, df["nota_media"], color=cores, width=0.55)
    for barra, nota, baixas in zip(barras, df["nota_media"], df["notas_baixas_pct"]):
        ax.text(barra.get_x() + barra.get_width() / 2, nota + 0.34,
                f"{nota:.2f}".replace(".", ","), ha="center", fontsize=11, fontweight="bold", color=TEXTO)
        ax.text(barra.get_x() + barra.get_width() / 2, nota + 0.1,
                f"{baixas:.0f}% deram nota 1 ou 2", ha="center", fontsize=8.5, color=SECUNDARIO)
    ax.set_ylim(0, 5.4)
    ax.set_ylabel("Nota média (1 a 5)")
    ax.grid(axis="y", color=GRADE, linewidth=0.8)
    ax.set_axisbelow(True)
    titulo(ax, "Atraso na entrega derruba a avaliação", "nota média por faixa de atraso em relação à data prevista")
    fig.tight_layout()
    fig.savefig(PASTA_GRAFICOS / "atraso_avaliacao.png")
    plt.close(fig)


def grafico_categorias(df) -> None:
    top = df.head(10).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.barh([nome_categoria(c) for c in top["categoria"]], top["receita"] / 1000, color=COR, height=0.6)
    for y, (receita, part) in enumerate(zip(top["receita"], top["participacao_pct"])):
        ax.text(receita / 1000 + 15, y, f"{part:.1f}%".replace(".", ","), va="center", fontsize=9, color=TEXTO)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"R$ {v / 1000:.1f} mi".replace(".", ",")))
    ax.grid(axis="x", color=GRADE, linewidth=0.8)
    ax.set_axisbelow(True)
    acumulado = df.iloc[9]["acumulado_pct"]
    titulo(ax, "10 categorias com maior receita",
           f"juntas somam {acumulado:.0f}% da receita · rótulo = participação no total")
    fig.tight_layout()
    fig.savefig(PASTA_GRAFICOS / "categorias.png")
    plt.close(fig)


def grafico_estados(df) -> None:
    top = df.head(10).sort_values("atrasados_pct")
    media = df["atrasados_pct"].mul(df["pedidos"]).sum() / df["pedidos"].sum()
    fig, ax = plt.subplots(figsize=(9, 4.6))
    cores = [COR_DESTAQUE if v > media * 1.5 else COR for v in top["atrasados_pct"]]
    ax.barh(top["estado"], top["atrasados_pct"], color=cores, height=0.6)
    for y, (atraso, pedidos) in enumerate(zip(top["atrasados_pct"], top["pedidos"])):
        ax.text(atraso + 0.2, y, f"{atraso:.1f}%".replace(".", ",") + f"  ({pedidos:,} pedidos)".replace(",", "."),
                va="center", fontsize=9, color=TEXTO)
    ax.axvline(media, color=SECUNDARIO, linestyle="--", linewidth=1)
    ax.set_xlim(0, top["atrasados_pct"].max() * 1.45)
    ax.set_xlabel("Pedidos entregues com atraso (%)")
    ax.grid(axis="x", color=GRADE, linewidth=0.8)
    ax.set_axisbelow(True)
    titulo(ax, "Atraso por estado", "10 estados com maior receita · tracejado = média geral de "
          + f"{media:.1f}%".replace(".", ",") + " · em laranja, acima de 1,5 vez a média")
    fig.tight_layout()
    fig.savefig(PASTA_GRAFICOS / "estados_atraso.png")
    plt.close(fig)


def grafico_atraso_mensal(df) -> None:
    fig, ax = plt.subplots(figsize=(9, 4.2))
    media = df["atrasados_pct"].mul(df["pedidos"]).sum() / df["pedidos"].sum()
    cores = [COR_DESTAQUE if v > media * 1.5 else COR for v in df["atrasados_pct"]]
    ax.bar(df["mes"], df["atrasados_pct"], width=20, color=cores)
    for mes, valor in zip(df["mes"], df["atrasados_pct"]):
        if valor > media * 1.5:
            ax.text(mes, valor + 0.4, f"{valor:.1f}%".replace(".", ","), ha="center", fontsize=9,
                    fontweight="bold", color=TEXTO)
    ax.axhline(media, color=SECUNDARIO, linestyle="--", linewidth=1)
    marcas = df["mes"].iloc[::2]
    ax.set_xticks(marcas)
    ax.set_xticklabels([mes_curto(m) for m in marcas])
    ax.set_ylabel("Pedidos entregues com atraso (%)")
    ax.grid(axis="y", color=GRADE, linewidth=0.8)
    ax.set_axisbelow(True)
    titulo(ax, "Atraso por mês de compra", "tracejado = média do período de " + f"{media:.1f}%".replace(".", ",")
           + " · em laranja, acima de 1,5 vez a média")
    fig.tight_layout()
    fig.savefig(PASTA_GRAFICOS / "atraso_mensal.png")
    plt.close(fig)


def main() -> None:
    PASTA_RESULTADOS.mkdir(exist_ok=True)
    PASTA_GRAFICOS.mkdir(exist_ok=True)
    con = conectar()
    resultados = {nome: consultar(con, arquivo) for nome, arquivo in CONSULTAS.items()}
    for nome, df in resultados.items():
        df.to_csv(PASTA_RESULTADOS / f"{nome}.csv", index=False, sep=";", decimal=",", encoding="utf-8-sig")
    grafico_receita_mensal(resultados["receita_mensal"])
    grafico_atraso(resultados["atraso_avaliacao"])
    grafico_categorias(resultados["categorias"])
    grafico_estados(resultados["estados"])
    grafico_atraso_mensal(resultados["atraso_mensal"])
    print(f"Resultados salvos em {PASTA_RESULTADOS} e gráficos em {PASTA_GRAFICOS}")


if __name__ == "__main__":
    main()
