import logging
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ARQUIVO_SAIDA = PROJECT_ROOT / "data" / "processed" / "dados_limpos.xlsx"

FORMATOS = {
    "data": "DD/MM/YYYY",
    "preco_unitario": '"R$" #,##0.00',
}


def _formatar_planilha(arquivo: Path) -> None:

    wb = load_workbook(arquivo)
    ws = wb.active

    cabecalho = [celula.value for celula in ws[1]]

    for indice, nome in enumerate(cabecalho, start=1):
        letra = get_column_letter(indice)

        largura = max(
            len(str(ws.cell(row=linha, column=indice).value or ""))
            for linha in range(1, ws.max_row + 1)
        )
        ws.column_dimensions[letra].width = min(largura + 2, 40)

        if nome in FORMATOS:
            for linha in range(2, ws.max_row + 1):
                ws.cell(row=linha, column=indice).number_format = FORMATOS[nome]

    alinhamento = Alignment(horizontal="center", vertical="center")

    for linha in ws.iter_rows():
        for celula in linha:
            celula.alignment = alinhamento

    for celula in ws[1]:
        celula.font = Font(bold=True)

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    wb.save(arquivo)


def load_data(dados: pd.DataFrame, caminho=None) -> Path:

    if dados is None or dados.empty:
        raise ValueError("DataFrame vazio: nada para salvar.")

    arquivo = Path(caminho) if caminho is not None else ARQUIVO_SAIDA
    arquivo.parent.mkdir(parents=True, exist_ok=True)

    try:
        dados.to_excel(arquivo, index=False, sheet_name="vendas")
        _formatar_planilha(arquivo)

        logger.info("Carregamento concluído: %s linha(s) em %s.", len(dados), arquivo)

    except Exception:
        logger.exception("Falha ao gerar a planilha.")
        raise

    return arquivo
