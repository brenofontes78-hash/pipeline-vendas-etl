import pandas as pd
import pytest

from transform import corrigir_preco, transform_data


def dataframe_exemplo() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "id_venda": [1, 2, 3, 4, 5],
            "data": [
                "2026-01-03",
                "04/01/2026",
                "2026-01-05",
                "2026-01-06",
                "2026-01-07",
            ],
            "cliente": ["Ana", "", "João", "Carlos", "Marina"],
            "produto": ["Notebook", "Mouse", "Teclado", "Monitor", "Headset"],
            "quantidade": [1, 2, 1, -1, 1],
            "preco_unitario": [3500.0, 80.0, 150.0, 1200.0, 250.0],
            "estado": ["SP", "RJ", "MG", "BA", ""],
        }
    )


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        ("3500.0", 3500.0),
        ("R$ 1.234,56", 1234.56),
        ("1,234.56", 1234.56),
        ("80,00", 80.0),
        ("R$ 950", 950.0),
        ("SC", None),
        ("", None),
        (None, None),
    ],
)
def test_corrigir_preco(entrada, esperado):

    resultado = corrigir_preco(entrada)

    if esperado is None:
        assert pd.isna(resultado)
    else:
        assert resultado == pytest.approx(esperado)


def test_cliente_vazio_vira_desconhecido():

    df = transform_data(dataframe_exemplo())

    assert df.loc[df["id_venda"] == 2, "cliente"].iloc[0] == "desconhecido"


def test_estado_vazio_vira_nao_informado():

    df = transform_data(dataframe_exemplo())

    assert df.loc[df["id_venda"] == 5, "estado"].iloc[0] == "nao informado"


def test_quantidade_negativa_e_descartada():

    df = transform_data(dataframe_exemplo())

    assert 4 not in set(df["id_venda"])


def test_preco_ausente_e_descartado():

    df = dataframe_exemplo()
    df.loc[0, "preco_unitario"] = None

    resultado = transform_data(df)

    assert 1 not in set(resultado["id_venda"])


def test_datas_iso_e_brasileira_sao_convertidas():

    df = transform_data(dataframe_exemplo())

    datas = df.set_index("id_venda")["data"]

    assert datas[1] == pd.Timestamp("2026-01-03")
    assert datas[2] == pd.Timestamp("2026-01-04")
    assert datas[3] == pd.Timestamp("2026-01-05")


def test_data_ambigua_usa_dia_primeiro():

    df = dataframe_exemplo()
    df.loc[0, "data"] = "05/06/2026"

    resultado = transform_data(df)

    assert resultado["data"].iloc[0] == pd.Timestamp("2026-06-05")


def test_data_invalida_e_descartada():

    df = dataframe_exemplo()
    df.loc[0, "data"] = "31/02/2026"

    resultado = transform_data(df)

    assert 1 not in set(resultado["id_venda"])


def test_duplicata_exata_e_removida():

    df = dataframe_exemplo()
    df = pd.concat([df, df.iloc[[0]]], ignore_index=True)

    resultado = transform_data(df)

    assert len(resultado) == 4


def test_id_repetido_mantem_a_primeira_ocorrencia():

    df = dataframe_exemplo()
    repetida = df.iloc[[0]].copy()
    repetida["preco_unitario"] = 3600.0
    df = pd.concat([df, repetida], ignore_index=True)

    resultado = transform_data(df)

    linha = resultado.loc[resultado["id_venda"] == 1]
    assert len(linha) == 1
    assert linha["preco_unitario"].iloc[0] == 3500.0


def test_dataframe_vazio_gera_erro():

    with pytest.raises(ValueError, match="vazio"):
        transform_data(dataframe_exemplo().iloc[0:0])
