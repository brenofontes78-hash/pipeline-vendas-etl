import logging
import re

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

COLUNAS_TEXTO = ("cliente", "produto", "estado")

VALORES_AUSENTES = {"", "nan", "none", "n/a", "-"}

PADRAO_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}")


def corrigir_preco(valor) -> float:

    if pd.isna(valor):
        return np.nan

    texto = str(valor).replace("R$", "").replace("\xa0", " ").strip()

    if not texto or texto.lower() in VALORES_AUSENTES:
        return np.nan

    if "," in texto and "." in texto:
        if texto.rfind(",") > texto.rfind("."):
            texto = texto.replace(".", "").replace(",", ".")
        else:
            texto = texto.replace(",", "")
    elif "," in texto:
        texto = texto.replace(",", ".")

    try:
        return float(texto)
    except ValueError:
        return np.nan


def _converter_data(valor) -> pd.Timestamp:

    if pd.isna(valor):
        return pd.NaT

    texto = str(valor).strip()

    if PADRAO_ISO.match(texto):
        return pd.to_datetime(texto, errors="coerce", format="ISO8601")

    return pd.to_datetime(texto, errors="coerce", dayfirst=True)


def transform_data(data: pd.DataFrame) -> pd.DataFrame:

    if data.empty:
        raise ValueError("DataFrame vazio: nada para transformar.")

    linhas_iniciais = len(data)

    df = data.copy()

    for coluna in COLUNAS_TEXTO:
        serie = df[coluna].astype("string").str.strip()
        df[coluna] = serie.mask(serie.str.lower().isin(VALORES_AUSENTES))

    df["cliente"] = df["cliente"].fillna("desconhecido")
    df["produto"] = df["produto"].fillna("sem produto")
    df["estado"] = df["estado"].fillna("nao informado")

    df["preco_unitario"] = df["preco_unitario"].map(corrigir_preco)
    df["quantidade"] = pd.to_numeric(df["quantidade"], errors="coerce")
    df["data"] = df["data"].map(_converter_data)

    sem_preco = int(((df["preco_unitario"] <= 0) | df["preco_unitario"].isna()).sum())
    df = df[df["preco_unitario"] > 0]

    quantidade_invalida = (df["quantidade"] < 1) | (df["quantidade"] % 1 != 0)
    invalidas = int(quantidade_invalida.sum())
    df = df[~quantidade_invalida]

    df["quantidade"] = df["quantidade"].astype(int)

    sem_data = int(df["data"].isna().sum())
    df = df.dropna(subset=["data"])

    duplicadas = int(df.duplicated().sum())
    df = df.drop_duplicates()

    ids_repetidos = int(df.duplicated(subset=["id_venda"]).sum())
    df = df.drop_duplicates(subset=["id_venda"], keep="first")

    df = df.reset_index(drop=True)

    if sem_preco:
        logger.warning("%s linha(s) sem preço válido descartada(s).", sem_preco)
    if invalidas:
        logger.warning("%s linha(s) com quantidade inválida descartada(s).", invalidas)
    if sem_data:
        logger.warning("%s linha(s) com data inválida descartada(s).", sem_data)
    if duplicadas:
        logger.info("%s linha(s) duplicada(s) removida(s).", duplicadas)
    if ids_repetidos:
        logger.info("%s id(s) de venda repetido(s) removido(s).", ids_repetidos)

    logger.info(
        "Transformação concluída: %s linha(s) de entrada, %s linha(s) válida(s).",
        linhas_iniciais,
        len(df),
    )

    return df
