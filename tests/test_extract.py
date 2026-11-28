import pandas as pd
import pytest

from extract import extract_data

CABECALHO = "id_venda,data,cliente,produto,quantidade,preco_unitario,estado\n"


def escrever_csv(caminho, conteudo: str) -> None:
    caminho.write_text(conteudo, encoding="utf-8")


def test_le_csv_com_acentos(tmp_path):

    arquivo = tmp_path / "vendas.csv"
    escrever_csv(arquivo, CABECALHO + "1,2026-01-03,João,Notebook,1,3500.0,SP\n")

    df = extract_data(arquivo)

    assert len(df) == 1
    assert df["cliente"].iloc[0] == "João"


def test_arquivo_inexistente_gera_erro(tmp_path):

    with pytest.raises(FileNotFoundError, match="não encontrado"):
        extract_data(tmp_path / "nao_existe.csv")


def test_coluna_ausente_gera_erro(tmp_path):

    arquivo = tmp_path / "vendas.csv"
    escrever_csv(arquivo, "id_venda,data\n1,2026-01-03\n")

    with pytest.raises(ValueError, match="Colunas ausentes"):
        extract_data(arquivo)


def test_csv_vazio_gera_erro(tmp_path):

    arquivo = tmp_path / "vendas.csv"
    escrever_csv(arquivo, "")

    with pytest.raises(ValueError, match="vazio"):
        extract_data(arquivo)


def test_leitura_do_csv_do_projeto():

    df = extract_data()

    assert len(df) == 15
    assert "João" in set(df["cliente"])
