import pandas as pd
import pytest
from openpyxl import load_workbook

from load import load_data


def dataframe_exemplo() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "id_venda": [1, 2],
            "data": pd.to_datetime(["2026-01-03", "2026-01-04"]),
            "cliente": ["Ana", "João"],
            "produto": ["Notebook", "Mouse"],
            "quantidade": [1, 2],
            "preco_unitario": [3500.0, 80.0],
            "estado": ["SP", "RJ"],
        }
    )


def test_salva_planilha_e_cria_diretorio(tmp_path):

    arquivo = tmp_path / "saida" / "dados_limpos.xlsx"

    caminho = load_data(dataframe_exemplo(), caminho=arquivo)

    assert caminho == arquivo
    assert arquivo.is_file()


def test_conteudo_da_planilha(tmp_path):

    arquivo = load_data(dataframe_exemplo(), caminho=tmp_path / "vendas.xlsx")

    lido = pd.read_excel(arquivo)

    assert list(lido.columns) == [
        "id_venda",
        "data",
        "cliente",
        "produto",
        "quantidade",
        "preco_unitario",
        "estado",
    ]
    assert len(lido) == 2
    assert lido["cliente"].iloc[1] == "João"


def test_formatacao_da_planilha(tmp_path):

    arquivo = load_data(dataframe_exemplo(), caminho=tmp_path / "vendas.xlsx")

    ws = load_workbook(arquivo).active

    assert ws.freeze_panes == "A2"
    assert ws.auto_filter.ref == "A1:G3"
    assert ws["B2"].number_format == "DD/MM/YYYY"
    assert ws["F2"].number_format == '"R$" #,##0.00'
    assert ws["A1"].font.bold


def test_dataframe_vazio_gera_erro(tmp_path):

    with pytest.raises(ValueError, match="vazio"):
        load_data(pd.DataFrame(), caminho=tmp_path / "vendas.xlsx")
