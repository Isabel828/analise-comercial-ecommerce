# Análise Comercial de E-commerce

**Diagnóstico de vendas, entrega e retenção de um marketplace brasileiro com SQL, Python e Power BI**

`Python 3.12` · `SQL (DuckDB)` · `pandas` · `matplotlib` · `Power BI` · `10 testes automatizados`

Análise de 96 mil pedidos reais da Olist, de janeiro de 2017 a agosto de 2018. As consultas SQL respondem a oito perguntas de negócio, o Python trata os dados e gera os gráficos, e as tabelas saem em modelo estrela para um painel no Power BI. Cada resultado termina em uma recomendação.

<img src="graficos/atraso_avaliacao.png" alt="Nota média dos clientes por faixa de atraso na entrega" width="820">

## Sumário

- [Problema](#problema)
- [Principais resultados](#principais-resultados)
- [Recomendações](#recomendações)
- [Perguntas de negócio](#perguntas-de-negócio)
- [Tecnologias](#tecnologias)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Instalação e execução](#instalação-e-execução)
- [Tratamento dos dados](#tratamento-dos-dados)
- [Painel no Power BI](#painel-no-power-bi)
- [Decisões técnicas](#decisões-técnicas)
- [Testes automatizados](#testes-automatizados)
- [Limitações](#limitações)
- [Licença](#licença)

## Problema

Um marketplace cresce rápido e precisa saber onde agir: de onde vem a receita, o que faz o cliente avaliar mal a compra e se ele volta a comprar. A base tem pedidos, itens, pagamentos, avaliações, clientes, produtos e vendedores em tabelas separadas, e as respostas só aparecem depois de cruzar essas tabelas.

## Principais resultados

| Indicador | Valor |
|---|---|
| Receita de produtos (pedidos entregues) | R$ 13,18 milhões |
| Pedidos entregues | 96.211 |
| Ticket médio | R$ 137,00 |
| Pedidos entregues com atraso | 6,8% |
| Clientes que compraram mais de uma vez | 3,0% |

1. **O crescimento veio de volume, não de pedidos maiores.** De janeiro a agosto, a receita passou de R$ 2,99 milhões em 2017 para R$ 7,22 milhões em 2018 (+141%), enquanto o ticket médio ficou praticamente igual (R$ 136,08 e R$ 136,75). Em 2018 a receita mensal estabilizou entre R$ 0,84 e R$ 0,98 milhão.
2. **O atraso derruba a avaliação.** Pedidos entregues no prazo têm nota média 4,28. Com mais de 7 dias de atraso, a nota cai para 1,69, e 80% desses clientes dão nota 1 ou 2.
3. **O Rio de Janeiro concentra o problema de entrega.** O estado tem 12,8% dos pedidos, mas 23% de todos os pedidos atrasados (1.495 de 6.531). A taxa de atraso no RJ é 12,1%, contra 4,5% em SP.
4. **No Norte e no Nordeste, o frete pesa mais.** No Maranhão, o frete equivale a 26,2% do valor dos produtos e 17,5% dos pedidos chegam atrasados. Em SP, o frete é 13,9%.
5. **Quase ninguém volta a comprar.** 97% dos clientes fizeram um único pedido no período.
6. **Parcelamento acompanha os pedidos maiores.** Pedidos no crédito em 6 vezes ou mais têm ticket médio de R$ 272,51, contra R$ 82,49 no crédito à vista.
7. **O atraso dispara nos meses de pico.** Na média, 6,8% dos pedidos atrasam, mas a taxa chegou a 12,4% em nov/2017 (Black Friday) e a 14,1% e 19,0% em fev e mar/2018. O prazo prometido tem folga (mediana de 23 a 25 dias, contra 10 a 14 dias reais), e mesmo assim não segurou os picos.
8. **Poucos vendedores fazem a maior parte da receita, e alguns puxam a nota para baixo.** Os 424 vendedores com 50 pedidos ou mais (14% dos que venderam) respondem por 68,1% da receita. Entre eles, 20 têm nota média abaixo de 3,5, somam R$ 470 mil em vendas e atrasam 13,2% dos pedidos, contra 5,4% dos vendedores com nota entre 4,0 e 4,5.
9. **A receita é concentrada.** As 10 maiores categorias somam 62,5% da receita. Cama, mesa e banho é a 3ª maior e tem uma das notas mais baixas entre as grandes (3,90).

<img src="graficos/receita_mensal.png" alt="Receita mensal de janeiro de 2017 a agosto de 2018" width="820">

<img src="graficos/atraso_mensal.png" alt="Taxa de atraso por mês de compra" width="820">

<img src="graficos/estados_atraso.png" alt="Taxa de atraso nos 10 estados com maior receita" width="820">

<img src="graficos/categorias.png" alt="10 categorias com maior receita" width="820">

## Recomendações

| Prioridade | Recomendação | Base nos dados |
|---|---|---|
| 1 | Revisar a operação logística do RJ (transportadoras, prazos e rotas) | 23% dos atrasos vêm de um estado com 12,8% dos pedidos |
| 2 | Avisar o cliente antes da data prevista quando o pedido estiver em risco de atraso | A nota cai a cada faixa de atraso; atraso de até 3 dias já leva a nota para 3,28 |
| 3 | Reforçar a logística e alongar o prazo prometido antes de datas de pico, como a Black Friday | Atraso de 12,4% em nov/2017 e de até 19,0% em mar/2018, contra 6,8% na média |
| 4 | Acompanhar de perto os 20 vendedores grandes com nota abaixo de 3,5, com metas de prazo de envio | R$ 470 mil em vendas com atraso de 13,2% |
| 5 | Criar uma ação de segunda compra (cupom ou frete grátis no pedido seguinte) | Só 3% dos clientes voltam; a receita depende quase toda de clientes novos |
| 6 | Avaliar centros de distribuição ou frete subsidiado no Norte e no Nordeste | Frete acima de 24% do valor dos produtos em vários estados da região |
| 7 | Destacar o parcelamento em produtos de maior valor | Ticket médio 3,3 vezes maior no crédito em 6x ou mais |
| 8 | Investigar as avaliações de cama, mesa e banho | Categoria grande com nota abaixo da média |

Essas recomendações partem de relações encontradas nos dados. Antes de aplicar, vale testar cada uma (por exemplo, com um teste A/B do aviso de atraso).

## Perguntas de negócio

Cada pergunta tem uma consulta própria na pasta [`sql/`](sql):

| Arquivo | Pergunta | Recursos de SQL |
|---|---|---|
| [`01_receita_mensal.sql`](sql/01_receita_mensal.sql) | Como a receita evoluiu e o crescimento veio de mais pedidos ou de pedidos maiores? | CTE, `LAG` |
| [`02_categorias.sql`](sql/02_categorias.sql) | Quais categorias concentram a receita e como são avaliadas? | `JOIN`, soma acumulada com janela |
| [`03_atraso_avaliacao.sql`](sql/03_atraso_avaliacao.sql) | O atraso na entrega derruba a avaliação? | `CASE`, participação com janela |
| [`04_estados.sql`](sql/04_estados.sql) | Em quais estados o frete e o atraso pesam mais? | Agregação, mediana |
| [`05_recompra.sql`](sql/05_recompra.sql) | Os clientes voltam a comprar? | CTE, agrupamento em faixas |
| [`06_pagamentos.sql`](sql/06_pagamentos.sql) | Como o cliente paga e o parcelamento acompanha pedidos maiores? | `arg_max`, `CASE` aninhado |
| [`07_atraso_mensal.sql`](sql/07_atraso_mensal.sql) | O atraso é constante ou aparece em meses de pico? O prazo prometido é realista? | Mediana, diferença entre datas |
| [`08_vendedores.sql`](sql/08_vendedores.sql) | A receita depende de poucos vendedores? Quanto dela está com vendedores mal avaliados? | Duas CTEs, faixas com `CASE` |

Os resultados completos estão em [`resultados/`](resultados), em CSV.

## Tecnologias

| Tecnologia | Uso |
|---|---|
| DuckDB | Banco SQL em memória que lê os CSVs direto, sem instalar servidor |
| Python e pandas | Carga, execução das consultas e exportação |
| matplotlib | Gráficos do README |
| Power BI | Painel interativo a partir das tabelas exportadas |
| pytest e GitHub Actions | Testes das consultas a cada envio |

## Estrutura do projeto

```
analise-comercial-ecommerce/
├── sql/
│   ├── 00_tratamento.sql        # Limpeza e tabelas tratadas
│   └── 01 a 08_*.sql            # Uma consulta por pergunta de negócio
├── src/
│   ├── banco.py                 # Carrega os CSVs no DuckDB e aplica o tratamento
│   ├── analise.py               # Executa as consultas e gera resultados e gráficos
│   └── exportar_powerbi.py      # Exporta o modelo estrela para o Power BI
├── powerbi/
│   ├── dados/                   # Tabelas fato e dimensão prontas para importar
│   ├── medidas.dax              # Medidas do painel
│   └── roteiro.md               # Passo a passo do painel
├── resultados/                  # Resultado de cada consulta em CSV
├── graficos/                    # Gráficos do README
├── testes/test_consultas.py     # Testes com uma base pequena montada à mão
└── dados/README.md              # Como baixar a base
```

## Instalação e execução

Requisitos: Python 3.10 ou superior.

1. Clone o repositório

```bash
git clone https://github.com/Isabel828/analise-comercial-ecommerce.git
cd analise-comercial-ecommerce
```

2. Instale as dependências

```bash
pip install -r requirements.txt
```

3. Baixe a base e coloque os CSVs em `dados/brutos/` (veja [`dados/README.md`](dados/README.md))

4. Gere os resultados e os gráficos

```bash
python -m src.analise
```

5. Gere as tabelas do Power BI (opcional, já estão no repositório)

```bash
python -m src.exportar_powerbi
```

No Windows, os passos 2, 4 e 5 e os testes rodam de uma vez com:

```bat
executar.bat
```

## Tratamento dos dados

| Regra | Motivo |
|---|---|
| Período de jan/2017 a ago/2018 | 2016 tem poucos pedidos e set-out/2018 estão incompletos na base |
| Receita só de pedidos entregues | Cancelados e indisponíveis não geraram venda |
| Receita = valor dos produtos, sem frete | O frete é analisado à parte, como custo para o cliente |
| Cliente identificado por `customer_unique_id` | O `customer_id` muda a cada pedido e esconderia a recompra |
| Avaliação mais recente por pedido | Alguns pedidos têm mais de uma avaliação |
| Atraso comparando as datas, sem horário | A data prevista não tem hora; um pedido entregue no próprio dia previsto conta como no prazo |
| Produtos sem categoria viram "sem categoria" | Evita perder a receita desses itens |

## Painel no Power BI

As tabelas tratadas saem em modelo estrela em [`powerbi/dados/`](powerbi/dados):

| Tabela | Tipo | Linhas |
|---|---|---|
| `fato_pedidos` | Fato | 96.211 |
| `fato_itens` | Fato | 109.880 |
| `dim_clientes` | Dimensão | 93.104 |
| `dim_vendedores` | Dimensão | 3.095 |

O [roteiro](powerbi/roteiro.md) mostra como importar, criar o calendário, ligar as tabelas e montar as três páginas: visão geral, entrega e satisfação, e clientes. As medidas DAX estão em [`medidas.dax`](powerbi/medidas.dax). O roteiro também traz uma tabela de conferência com os números esperados nos cartões.

## Decisões técnicas

| Decisão | Motivo |
|---|---|
| DuckDB em vez de MySQL ou PostgreSQL | Lê os CSVs direto e roda em qualquer máquina com `pip install`, sem servidor; a sintaxe é SQL padrão |
| Uma consulta por arquivo `.sql` | Cada pergunta pode ser lida, revisada e reaproveitada sem abrir o código Python |
| Tratamento em SQL, não em pandas | As regras de negócio ficam num lugar só e valem para as análises e para o Power BI |
| Modelo estrela para o Power BI | Fatos e dimensões separados deixam as medidas DAX simples e o painel mais leve |
| Testes com base montada à mão | Com poucos pedidos, o resultado certo de cada consulta pode ser conferido na mão |

## Testes automatizados

```bash
python -m pytest -q testes
```

Os 10 testes montam uma base com 5 pedidos e conferem: filtro de período e status, cálculo dos dias de atraso, escolha da avaliação mais recente, receita mensal e crescimento, categoria sem nome, nota por faixa de atraso, recompra, faixas de pagamento, atraso por mês e faixas de vendedores.

## Limitações

- A base não tem custo dos produtos, então a análise mostra receita, não lucro.
- A relação entre atraso e nota é uma correlação: outros fatores podem influenciar a avaliação.
- Os dados vão até 2018, e o comportamento atual do e-commerce pode ser diferente.
- A recompra é medida em 20 meses; um período maior poderia mostrar uma taxa um pouco mais alta.

## Licença

Código sob a licença MIT. A base de dados é da Olist, sob a licença CC BY-NC-SA 4.0.

## Autora

**Isabel Conceição Sousa** · [LinkedIn](https://www.linkedin.com/in/isabel-sousa-49b588197/) · [GitHub](https://github.com/Isabel828) · [Portfólio](https://isabel828.github.io)
