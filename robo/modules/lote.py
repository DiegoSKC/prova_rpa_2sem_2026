import csv
import logging
import pandas as pd

from decimal import Decimal, InvalidOperation

import config

from modules.utils import (
    validar_cnpj,
    formatar_cnpj,
    normalizar_valor,
    normalizar_data,
    somente_digitos,
    salvar_csv
)


def decidir_status(
    valor: Decimal,
    cnpj: str,
    categoria: str
) -> str:

    if not valor.is_finite() or valor <= 0:
        return "ERRO_CRITICO"

    if not validar_cnpj(cnpj):
        return "REJEITADO_CADASTRO"

    if valor > Decimal(str(config.LIMITE_ALCADA)):
        return "AUDITORIA"

    if (
        categoria.strip().lower() == "marketing"
        and valor > Decimal(str(config.LIMITE_MARKETING))
    ):
        return "AUDITORIA"

    return "APROVADO"


def carregar_fornecedores() -> dict:

    caminho = config.DADOS / "fornecedores.xlsx"

    df = pd.read_excel(
        caminho,
        dtype=str
    ).fillna("")

    fornecedores = {}

    for _, linha in df.iterrows():

        documento = somente_digitos(
            linha["documento"]
        )

        fornecedores[documento] = linha["categoria"]

    return fornecedores


def processar_lote(caminho, fornecedores: dict) -> list:

    resultados = []

    try:

        with open(
            caminho,
            encoding="utf-8-sig",
            newline=""
        ) as arquivo:

            leitor = csv.DictReader(
                arquivo,
                delimiter=";"
            )

            linhas = list(leitor)

        for indice, linha in enumerate(linhas):

            linha = {
                chave: (valor or "").strip()
                for chave, valor in linha.items()
            }

            cnpj = linha["cnpj_fornecedor"]

            resultado = {
                "lote": caminho.stem,
                "id_pagamento": linha["id_pagamento"],
                "cnpj": "",
                "valor": "",
                "vencimento": "",
                "status": ""
            }

            try:

                valor = normalizar_valor(linha["valor"])

            except (ValueError, InvalidOperation):

                valor = Decimal("NaN")

            categoria = fornecedores.get(
                somente_digitos(cnpj),
                ""
            )

            status = decidir_status(
                valor,
                cnpj,
                categoria
            )

            resultado["status"] = status

            logging.info(
                "Pagamento %s: %s",
                linha["id_pagamento"],
                status
            )

            if status == "ERRO_CRITICO":

                resultados.append(resultado)

                logging.error(
                    "Erro critico no lote %s",
                    caminho.stem
                )

                for restante in linhas[indice + 1:]:

                    resultados.append({
                        "lote": caminho.stem,
                        "id_pagamento": restante[
                            "id_pagamento"
                        ].strip(),
                        "cnpj": "",
                        "valor": "",
                        "vencimento": "",
                        "status": "NAO_PROCESSADO"
                    })

                break

            resultado["valor"] = f"{valor:.2f}"

            try:

                resultado["vencimento"] = normalizar_data(
                    linha["vencimento"]
                )

            except ValueError:

                logging.error(
                    "Data invalida no pagamento %s",
                    linha["id_pagamento"]
                )

            if status == "REJEITADO_CADASTRO":

                resultado["cnpj"] = cnpj

                logging.warning(
                    "Cadastro rejeitado: %s",
                    linha["id_pagamento"]
                )

                resultados.append(resultado)

                continue

            resultado["cnpj"] = formatar_cnpj(cnpj)

            if status == "AUDITORIA":

                logging.warning(
                    "Pagamento enviado para auditoria: %s",
                    linha["id_pagamento"]
                )

                resultados.append(resultado)

                continue

            resultados.append(resultado)

    except Exception as erro:

        logging.error(
            "Erro ao processar %s: %s",
            caminho.name,
            erro
        )

    finally:

        logging.info(
            "Fim da tentativa: %s",
            caminho.name
        )

    return resultados


def executar() -> None:

    fornecedores = carregar_fornecedores()

    resultados = []

    for numero in range(1, 4):

        caminho = (
            config.DADOS
            / "lotes"
            / f"lote_{numero:02d}.csv"
        )

        resultados.extend(
            processar_lote(caminho, fornecedores)
        )

    salvar_csv(
        "lote_resultado.csv",
        [
            "lote",
            "id_pagamento",
            "cnpj",
            "valor",
            "vencimento",
            "status"
        ],
        resultados
    )

    print("Processamento dos lotes finalizado!")

    print(f"Total de registros: {len(resultados)}")