# Roteiro do painel no Power BI

Passo a passo para montar o painel a partir dos arquivos desta pasta.

## 1. Importar os dados

1. Abra o Power BI Desktop e vá em **Obter dados > Texto/CSV**.
2. Importe os quatro arquivos de `powerbi/dados/`: `fato_pedidos`, `fato_itens`, `dim_clientes` e `dim_vendedores`.
3. Na janela de importação, confira se o delimitador é **Ponto e vírgula** e a origem é **65001: Unicode (UTF-8)**.
4. Clique em **Transformar dados** e confira os tipos:
   - `data_compra` e `mes` como **Data**;
   - `receita`, `frete` e `preco` como **Número decimal**;
   - `atrasado` como **Verdadeiro/Falso**.

## 2. Criar a tabela de calendário

Em **Modelagem > Nova tabela**:

```dax
dCalendario =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2017, 1, 1 ), DATE ( 2018, 8, 31 ) ),
    "Ano", YEAR ( [Date] ),
    "Mês", FORMAT ( [Date], "mmm/yy" ),
    "Mês Número", YEAR ( [Date] ) * 100 + MONTH ( [Date] )
)
```

Renomeie a coluna `Date` para `Data`, marque a tabela como **tabela de datas** e ordene a coluna `Mês` por `Mês Número`.

## 3. Relacionamentos

| De | Para | Cardinalidade |
|---|---|---|
| `fato_pedidos[data_compra]` | `dCalendario[Data]` | Muitos para um |
| `fato_pedidos[cliente_id]` | `dim_clientes[cliente_id]` | Muitos para um |
| `fato_itens[pedido_id]` | `fato_pedidos[pedido_id]` | Muitos para um |
| `fato_itens[vendedor_id]` | `dim_vendedores[vendedor_id]` | Muitos para um |

## 4. Medidas

Crie as medidas do arquivo `medidas.dax`.

## 5. Páginas do painel

**Página 1: Visão geral**
- Cartões: Receita, Pedidos, Ticket Médio, Pedidos Atrasados %, Nota Média.
- Linha: Receita por `dCalendario[Mês]`.
- Barras horizontais: Receita Itens por `fato_itens[categoria]`, 10 maiores.
- Segmentação: `dCalendario[Ano]` e `fato_pedidos[estado]`.

**Página 2: Entrega e satisfação**
- Colunas: Nota Média por faixa de atraso (crie uma coluna calculada com as faixas abaixo).
- Barras: Pedidos Atrasados % por `fato_pedidos[estado]`.
- Tabela: estado, Pedidos, Ticket Médio, Frete sobre Receita %, Pedidos Atrasados %.

```dax
Faixa de Atraso =
SWITCH (
    TRUE (),
    ISBLANK ( fato_pedidos[atrasado] ), BLANK (),
    fato_pedidos[atrasado] = FALSE (), "1. No prazo",
    fato_pedidos[dias_atraso] <= 3, "2. Até 3 dias",
    fato_pedidos[dias_atraso] <= 7, "3. De 4 a 7 dias",
    "4. Mais de 7 dias"
)
```

**Página 3: Clientes**
- Cartões: Clientes e Clientes com Recompra %.
- Colunas: Clientes por quantidade de pedidos (`dim_clientes[pedidos]`).

## 6. Conferência

Com todos os filtros limpos, os cartões devem mostrar os mesmos números do README:

| Indicador | Valor esperado |
|---|---|
| Receita | R$ 13.181.027,13 |
| Pedidos | 96.211 |
| Ticket Médio | R$ 137,00 |
| Pedidos Atrasados % | 6,8% |
| Clientes com Recompra % | 3,0% |

Se algum número não bater, confira os tipos das colunas e os relacionamentos.

## 7. Prints

Salve um print de cada página em `graficos/powerbi_1.png`, `powerbi_2.png` e `powerbi_3.png` para o README.
