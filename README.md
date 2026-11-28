# Pipeline ETL de Vendas — CSV para Excel

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![Pandas 3.0](https://img.shields.io/badge/pandas-3.0-150458.svg)](https://pandas.pydata.org/)
[![OpenPyXL](https://img.shields.io/badge/openpyxl-3.1-217346.svg)](https://openpyxl.readthedocs.io/)

Pipeline ETL em Python que lê um CSV de vendas, limpa e padroniza os dados com Pandas e gera uma planilha Excel pronta para análise.

O arquivo de origem tem 15 linhas com problemas de qualidade: preço ausente, preço inválido, quantidade negativa, data vazia, cliente em branco e um `id_venda` repetido. Após o tratamento, 11 linhas válidas são gravadas em `data/processed/dados_limpos.xlsx`.

## Sumário

- [Arquitetura](#arquitetura)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Modelo de dados](#modelo-de-dados)
- [Regras de tratamento](#regras-de-tratamento)
- [Resultados](#resultados)
- [Stack](#stack)
- [Como executar](#como-executar)
- [Saída](#saída)
- [Testes](#testes)
- [Autor](#autor)

## Arquitetura

```mermaid
flowchart LR
    A[data/raw/vendas.csv] --> B[Extract<br/>extract.py]
    B --> C[Transform<br/>transform.py]
    C --> D[Load<br/>load.py]
    D --> E[data/processed/<br/>dados_limpos.xlsx]
```

Cada etapa fica em um módulo próprio dentro de `scripts/`. Os logs são gravados em `logs/pipeline.log` e no terminal. Uma falha é registrada com traceback e interrompe o processo com código de saída diferente de zero.

## Estrutura do projeto

```text
pipeline_vendas/
├── data/
│   ├── raw/
│   │   └── vendas.csv
│   └── processed/
│       └── dados_limpos.xlsx
├── logs/
├── scripts/
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   └── main.py
├── tests/
│   ├── conftest.py
│   ├── test_extract.py
│   ├── test_transform.py
│   ├── test_load.py
│   └── test_main.py
├── .gitignore
├── executar_pipeline.bat
├── pytest.ini
├── requirements.txt
└── requirements-dev.txt
```

## Modelo de dados

| Coluna | Tipo | Descrição |
|---|---|---|
| `id_venda` | inteiro | Identificador da venda |
| `data` | data | Data da venda |
| `cliente` | texto | Nome do cliente |
| `produto` | texto | Produto vendido |
| `quantidade` | inteiro | Unidades vendidas |
| `preco_unitario` | decimal | Preço unitário em reais |
| `estado` | texto | Sigla do estado |

A planilha é gravada na aba `vendas`, com cabeçalho em negrito, painel congelado na primeira linha, filtro automático, datas no formato `DD/MM/YYYY` e preços no formato `R$ #,##0.00`.

## Regras de tratamento

- **Codificação:** o CSV é lido em UTF-8.
- **Cliente:** espaços são removidos; campo vazio vira `desconhecido`.
- **Produto:** campo vazio vira `sem produto`.
- **Estado:** campo vazio vira `nao informado`.
- **Preço:** aceita `3500.0`, `R$ 1.234,56`, `1,234.56`, `80,00` e `R$ 950`. Valores vazios ou não numéricos são descartados com log.
- **Quantidade:** precisa ser inteira e maior ou igual a 1. Negativas e fracionárias são descartadas com log.
- **Data:** aceita ISO (`2026-01-03`) e brasileira (`04/01/2026`, com dia primeiro). Datas inválidas ou vazias são descartadas com log.
- **Duplicatas:** linhas idênticas e `id_venda` repetido são removidos, mantendo a primeira ocorrência válida.

## Resultados

Resultado da execução com o CSV do projeto:

| Etapa | Linhas |
|---|---:|
| Entrada | 15 |
| Sem preço válido | 2 |
| Quantidade inválida | 1 |
| Data ausente | 1 |
| Saída | 11 |

## Stack

| Tecnologia | Utilização |
|---|---|
| Python | Desenvolvimento do pipeline |
| Pandas | Leitura, limpeza e transformação |
| OpenPyXL | Geração e formatação da planilha |
| Logging | Registro das etapas e descartes |
| pytest | Testes automatizados |
| Windows Task Scheduler | Agendamento opcional do `.bat` |

As versões estão fixadas em `requirements.txt` e `requirements-dev.txt`.

## Como executar

Pré-requisitos: Python 3.11 ou superior.

Instale as dependências:

```bash
pip install -r requirements.txt
```

Execute o pipeline:

```bash
python scripts/main.py
```

No Windows, `executar_pipeline.bat` executa o mesmo comando a partir da pasta do projeto. O `.bat` pode ser agendado no Windows Task Scheduler.

A planilha é gerada em `data/processed/dados_limpos.xlsx`. O diretório é criado automaticamente quando não existe.

## Saída

Exemplo de execução:

```text
INFO - Iniciando pipeline de vendas.
INFO - Extração concluída: 15 linha(s) de vendas.csv.
WARNING - 2 linha(s) sem preço válido descartada(s).
WARNING - 1 linha(s) com quantidade inválida descartada(s).
WARNING - 1 linha(s) com data inválida descartada(s).
INFO - Transformação concluída: 15 linha(s) de entrada, 11 linha(s) válida(s).
INFO - Carregamento concluído: 11 linha(s) em data/processed/dados_limpos.xlsx.
INFO - Pipeline concluído em 0.07s.
```

## Testes

```bash
pip install -r requirements-dev.txt
python -m pytest
```

A suíte cobre a leitura do CSV, a validação de colunas, as regras de preço, quantidade e data, a deduplicação, os preenchimentos padrão, a geração e formatação da planilha e a propagação de falhas no `main`.

```text
30 passed
```

## Autor

Breno Fontes
