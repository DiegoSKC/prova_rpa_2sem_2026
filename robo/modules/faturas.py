import asyncio
import logging
import re
import time

from decimal import Decimal
from datetime import datetime

import pandas as pd
import requests

from pypdf import PdfReader

import config

from modules.utils import (
    normalizar_data,
    somente_digitos,
    formatar_cnpj
)


COLUNAS_FATURAS = [
    "arquivo",
    "numero",
    "documento",
    "razao_social",
    "categoria",
    "emissao",
    "vencimento",
    "moeda",
    "valor_original",
    "cotacao",
    "valor_brl",
    "email_contato"
]


def carregar_fornecedores() -> dict:

    tabela = pd.read_excel(
        config.DADOS / "fornecedores.xlsx",
        dtype=str
    )

    fornecedores = {}

    for _, linha in tabela.iterrows():

        documento = somente_digitos(
            linha["documento"]
        )

        fornecedores[documento] = {
            "razao_social": linha["razao_social"],
            "categoria": linha["categoria"],
            "moeda": linha["moeda"].strip().upper()
        }

    return fornecedores


def buscar_cotacao(moeda: str) -> Decimal:

    par = f"{moeda}-BRL"

    resposta = requests.get(
        f"{config.BASE_URL}/api/cotacao/{par}",
        timeout=config.TIMEOUT_SEGUNDOS
    )

    resposta.raise_for_status()

    dados = resposta.json()

    cotacao = Decimal(
        str(dados[f"{moeda}BRL"]["bid"])
    )

    logging.info(
        "Cotacao %s: %s",
        moeda,
        cotacao
    )

    return cotacao


async def buscar_cotacoes() -> dict:

    inicio = time.perf_counter()

    usd, eur = await asyncio.gather(
        asyncio.to_thread(buscar_cotacao, "USD"),
        asyncio.to_thread(buscar_cotacao, "EUR")
    )

    logging.info(
        "Cotacoes consultadas em %.2f segundos",
        time.perf_counter() - inicio
    )

    return {
        "BRL": Decimal("1"),
        "USD": usd,
        "EUR": eur
    }


def extrair_campo(
    texto: str,
    padrao: str,
    campo: str
) -> str:

    resultado = re.search(
        padrao,
        texto,
        re.IGNORECASE
    )

    if not resultado:

        raise ValueError(
            f"CAMPO_AUSENTE:{campo}"
        )

    return resultado.group(1).strip()


def converter_valor(valor: str) -> Decimal:

    valor = valor.strip()

    if "," in valor and "." in valor:

        if valor.rfind(",") > valor.rfind("."):

            valor = valor.replace(".", "")
            valor = valor.replace(",", ".")

        else:

            valor = valor.replace(",", "")

    elif "," in valor:

        valor = valor.replace(",", ".")

    return Decimal(valor)


def ler_pdf(arquivo) -> str:

    try:

        leitor = PdfReader(arquivo)

        texto = "\n".join(
            pagina.extract_text() or ""
            for pagina in leitor.pages
        )

        return texto

    except Exception as erro:

        logging.warning(
            "PDF ilegivel %s: %s",
            arquivo.name,
            erro
        )

        raise ValueError(
            "ARQUIVO_ILEGIVEL"
        ) from erro


def extrair_fatura(
    arquivo,
    fornecedores: dict,
    cotacoes: dict
) -> dict:

    texto = ler_pdf(arquivo)

    numero = extrair_campo(
        texto,
        r"\b(NF-\d{4}-\d{4})\b",
        "numero"
    )

    documento = extrair_campo(
        texto,
        r"(?:CNPJ|Supplier ID|Tax ID)\s*:?\s*"
        r"([\d./-]+)",
        "documento"
    )

    documento = somente_digitos(documento)

    padrao_data = (
        r"(\d{2}/\d{2}/\d{4}"
        r"|\d{4}-\d{2}-\d{2})"
    )

    emissao = extrair_campo(
        texto,
        r"\b(?:Emissao|Issue date|Date)"
        r"\s*:?\s*" + padrao_data,
        "emissao"
    )

    vencimento = extrair_campo(
        texto,
        r"\b(?:Vencimento|Due date|Due)"
        r"\s*:?\s*" + padrao_data,
        "vencimento"
    )

    valor_texto = extrair_campo(
        texto,
        r"(?:VALOR TOTAL|Total)\s*:\s*"
        r"(?:R\$|USD|EUR|BRL)?\s*"
        r"([\d.,]+)",
        "valor_original"
    )

    email = extrair_campo(
        texto,
        r"([\w.+-]+@[\w.-]+\.[a-zA-Z]{2,})",
        "email_contato"
    )

    if documento not in fornecedores:

        raise ValueError(
            "FORNECEDOR_NAO_CADASTRADO"
        )

    fornecedor = fornecedores[documento]

    moeda = fornecedor["moeda"]

    valor_original = converter_valor(
        valor_texto
    )

    cotacao = cotacoes[moeda]

    valor_brl = round(
        valor_original * cotacao,
        2
    )

    if len(documento) == 14:

        documento = formatar_cnpj(documento)

    return {
        "arquivo": arquivo.name,
        "numero": numero,
        "documento": documento,
        "razao_social": fornecedor["razao_social"],
        "categoria": fornecedor["categoria"],
        "emissao": normalizar_data(emissao),
        "vencimento": normalizar_data(vencimento),
        "moeda": moeda,
        "valor_original": float(valor_original),
        "cotacao": float(cotacao),
        "valor_brl": float(valor_brl),
        "email_contato": email
    }


def identificar_anomalias(
    faturas: list[dict]
) -> list[dict]:

    anomalias = []

    contagem = {}

    for fatura in faturas:

        numero = fatura["numero"]

        contagem[numero] = (
            contagem.get(numero, 0) + 1
        )

    for fatura in faturas:

        arquivo = fatura["arquivo"]

        numero = fatura["numero"]

        if contagem[numero] > 1:

            anomalias.append({
                "arquivo": arquivo,
                "tipo": "NUMERO_DUPLICADO",
                "detalhe": (
                    f"Numero {numero} aparece "
                    f"{contagem[numero]} vezes"
                )
            })

        emissao = datetime.strptime(
            fatura["emissao"],
            "%d/%m/%Y"
        )

        vencimento = datetime.strptime(
            fatura["vencimento"],
            "%d/%m/%Y"
        )

        if vencimento < emissao:

            anomalias.append({
                "arquivo": arquivo,
                "tipo": "VENCIMENTO_ANTES_EMISSAO",
                "detalhe": (
                    "Vencimento anterior a emissao"
                )
            })

        if Decimal(str(fatura["valor_brl"])) > Decimal(
            str(config.LIMITE_ALCADA)
        ):

            anomalias.append({
                "arquivo": arquivo,
                "tipo": "VALOR_ACIMA_ALCADA",
                "detalhe": (
                    f"Valor de R$ "
                    f"{fatura['valor_brl']:.2f} "
                    f"acima do limite de "
                    f"R$ {config.LIMITE_ALCADA:.2f}"
                )
            })

    return anomalias


def gerar_relatorio(
    faturas: list[dict],
    pendencias: list[dict],
    anomalias: list[dict]
) -> None:

    df_faturas = pd.DataFrame(
        faturas,
        columns=COLUNAS_FATURAS
    ).sort_values("numero")

    df_pendencias = pd.DataFrame(
        pendencias,
        columns=["arquivo", "motivo"]
    ).sort_values("arquivo")

    df_anomalias = pd.DataFrame(
        anomalias,
        columns=["arquivo", "tipo", "detalhe"]
    ).sort_values(["arquivo", "tipo"])

    df_resumo = (
        df_faturas
        .groupby("razao_social", as_index=False)
        .agg(
            qtd_faturas=("numero", "count"),
            total_brl=("valor_brl", "sum")
        )
        .sort_values(
            "total_brl",
            ascending=False
        )
    )

    df_resumo["total_brl"] = (
        df_resumo["total_brl"].round(2)
    )

    config.SAIDA.mkdir(
        parents=True,
        exist_ok=True
    )

    caminho = (
        config.SAIDA / "relatorio_faturas.xlsx"
    )

    with pd.ExcelWriter(
        caminho,
        engine="openpyxl"
    ) as writer:

        df_faturas.to_excel(
            writer,
            sheet_name="faturas",
            index=False
        )

        df_pendencias.to_excel(
            writer,
            sheet_name="pendencias",
            index=False
        )

        df_resumo.to_excel(
            writer,
            sheet_name="resumo_fornecedor",
            index=False
        )

        df_anomalias.to_excel(
            writer,
            sheet_name="anomalias",
            index=False
        )

        for aba, colunas in {
            "faturas": ["I", "K"],
            "resumo_fornecedor": ["C"]
        }.items():

            planilha = writer.sheets[aba]

            for coluna in colunas:

                for celula in planilha[coluna][1:]:

                    celula.number_format = "0.00"

    logging.info(
        "Relatorio Excel gerado: %s",
        caminho
    )


def executar() -> None:

    logging.info(
        "Iniciando processamento de faturas"
    )

    fornecedores = carregar_fornecedores()

    cotacoes = asyncio.run(
        buscar_cotacoes()
    )

    faturas = []

    pendencias = []

    arquivos = sorted(
        (config.DADOS / "faturas").glob("*.pdf")
    )

    for arquivo in arquivos:

        try:

            fatura = extrair_fatura(
                arquivo,
                fornecedores,
                cotacoes
            )

            faturas.append(fatura)

            logging.info(
                "Fatura processada: %s",
                fatura["numero"]
            )

        except Exception as erro:

            pendencias.append({
                "arquivo": arquivo.name,
                "motivo": str(erro)
            })

            logging.warning(
                "Pendencia em %s: %s",
                arquivo.name,
                erro
            )

            continue

    anomalias = identificar_anomalias(
        faturas
    )

    gerar_relatorio(
        faturas,
        pendencias,
        anomalias
    )

    print("\n===== RESULTADO DAS FATURAS =====")

    print(f"PDFs encontrados: {len(arquivos)}")
    print(f"Faturas processadas: {len(faturas)}")
    print(f"Pendencias: {len(pendencias)}")
    print(f"Anomalias: {len(anomalias)}")

    print(
        "Relatorio salvo em "
        "saida/relatorio_faturas.xlsx"
    )