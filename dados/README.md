# Dados

A análise usa o **Brazilian E-Commerce Public Dataset by Olist**, base pública com cerca de 100 mil pedidos feitos entre 2016 e 2018 em marketplaces brasileiros. Os dados são reais e anonimizados.

- Fonte oficial: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
- Licença: CC BY-NC-SA 4.0 (uso não comercial, com atribuição à Olist)

## Como baixar

1. Baixe o arquivo `.zip` na página do Kaggle (é preciso uma conta gratuita).
2. Extraia os arquivos `.csv` dentro de `dados/brutos/`.

A pasta `dados/brutos/` deve ficar assim:

```
dados/brutos/
├── olist_customers_dataset.csv
├── olist_order_items_dataset.csv
├── olist_order_payments_dataset.csv
├── olist_order_reviews_dataset.csv
├── olist_orders_dataset.csv
├── olist_products_dataset.csv
└── olist_sellers_dataset.csv
```

Os arquivos brutos não ficam no repositório. As tabelas já tratadas para o Power BI estão em `powerbi/dados/`.
