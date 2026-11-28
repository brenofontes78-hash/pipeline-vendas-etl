import logging
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ARQUIVO_PADRAO = PROJECT_ROOT / "data" / "raw" / "vendas.csv"

COLUNAS_OBRIGATORIAS = (
    "id_venda",
    "data",
    "cliente",
    "produto",
    "quantidade",
    "preco_unitario",
    "estado",
)


def extract_data(caminho=None, encoding: str = "utf-8") -> pd.DataFrame:

    arquivo = Path(caminho) if caminho is not None else ARQUIVO_PADRAO

    if not arquivo.is_file():
        raise FileNotFoundError(f"CSV não encontrado: {arquivo}")

    try:
        data = pd.read_csv(arquivo, encoding=encoding)
    except pd.errors.EmptyDataError as erro:
        raise ValueError(f"CSV vazio: {arquivo}") from erro

    ausentes = [coluna for coluna in COLUNAS_OBRIGATORIAS if coluna not in data.columns]
    if ausentes:
        raise ValueError(f"Colunas ausentes no CSV: {ausentes}")

    logger.info("Extração concluída: %s linha(s) de %s.", len(data), arquivo.name)

    return data
