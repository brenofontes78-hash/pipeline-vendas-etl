import logging
from openpyxl import load_workbook
from openpyxl.styles import Alignment


def load_data(dados):

    try:

        arquivo = "data/processed/dados_limpos.xlsx"

        dados.to_excel(arquivo, index=False)

        wb = load_workbook(arquivo)
        ws = wb.active

        # Ajuste de largura das colunas
        ws.column_dimensions["A"].width = 15
        ws.column_dimensions["B"].width = 25
        ws.column_dimensions["C"].width = 15
        ws.column_dimensions["D"].width = 15
        ws.column_dimensions["E"].width = 18
        ws.column_dimensions["F"].width = 20  # <--- Largura aumentada para o Preço Unitário

        # Define o alinhamento centralizado (horizontal e vertical)
        alinhamento_centro = Alignment(horizontal="center", vertical="center")

        # Percorre TODAS as linhas e colunas da planilha centralizando tudo
        for row in ws.iter_rows():
            for cell in row:
                cell.alignment = alinhamento_centro

        wb.save(arquivo)

        logging.info(
            f"Carregamento concluído. Linhas inseridas: {len(dados)}"
        )

    except Exception as e:
        logging.error(f"Erro no carregamento: {e}")
        raise