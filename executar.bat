@echo off
REM Instala as dependencias, gera os resultados, os graficos e as tabelas do Power BI.
REM Antes, coloque os CSVs da Olist em dados\brutos (veja dados\README.md).

if not exist "dados\brutos\olist_orders_dataset.csv" (
    echo Base nao encontrada em dados\brutos. Veja dados\README.md para baixar.
    exit /b 1
)

python -m pip install -r requirements.txt || exit /b 1
python -m src.analise || exit /b 1
python -m src.exportar_powerbi || exit /b 1
python -m pytest -q testes || exit /b 1

echo.
echo Pronto: veja as pastas resultados, graficos e powerbi\dados.
