import re
import csv
import logging

from datetime import datetime
from decimal import Decimal
from logging.handlers import RotatingFileHandler

from config import SAIDA


def configurar_logs() -> None:
    pasta = SAIDA / "logs"
    pasta.mkdir(exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | %(levelname)s | "
            "%(threadName)s | %(message)s"
        ),
        handlers=[
            RotatingFileHandler(
                pasta / "robo.log",
                maxBytes=1024 * 1024,
                backupCount=3,
                encoding="utf-8"
            ),
            logging.StreamHandler()
        ]
    )


def normalizar_valor(valor: str) -> Decimal:
    valor = valor.replace("R$", "")
    valor = re.sub(r"\s+", "", valor)

    if "," in valor:
        valor = valor.replace(".", "")
        valor = valor.replace(",", ".")

    resultado = Decimal(valor)

    if not resultado.is_finite():
        raise ValueError("Valor inválido")

    return resultado


def normalizar_data(data: str) -> str:
    for formato in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(
                data.strip(), formato
            ).strftime("%d/%m/%Y")

        except ValueError:
            continue

    raise ValueError("Data inválida")


def somente_digitos(texto: str) -> str:
    return re.sub(r"\D", "", texto)


def validar_cnpj(cnpj: str) -> bool:
    cnpj = somente_digitos(cnpj)

    if len(cnpj) != 14:
        return False

    if len(set(cnpj)) == 1:
        return False

    pesos1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    pesos2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]

    def calcular(numeros, pesos):
        soma = sum(
            int(n) * p
            for n, p in zip(numeros, pesos)
        )

        resto = soma % 11

        return 0 if resto < 2 else 11 - resto

    primeiro = calcular(cnpj[:12], pesos1)
    segundo = calcular(cnpj[:13], pesos2)

    return (
        primeiro == int(cnpj[12])
        and segundo == int(cnpj[13])
    )


def formatar_cnpj(cnpj: str) -> str:
    c = somente_digitos(cnpj)

    return (
        f"{c[:2]}.{c[2:5]}.{c[5:8]}"
        f"/{c[8:12]}-{c[12:]}"
    )


def salvar_csv(nome: str, colunas: list, dados: list) -> None:
    with open(
        SAIDA / nome,
        "w",
        encoding="utf-8",
        newline=""
    ) as arquivo:

        writer = csv.DictWriter(
            arquivo,
            fieldnames=colunas
        )

        writer.writeheader()
        writer.writerows(dados)