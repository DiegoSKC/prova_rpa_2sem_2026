import sys
import logging

import config

from modules import lote, desktop, catalogo, portal, faturas
from modules.utils import configurar_logs


def executar_tudo():

    logging.info("Iniciando automacao completa")

    lote.executar()
    catalogo.executar()
    faturas.executar()
    portal.executar()

    logging.info("Automacao completa finalizada")


COMANDOS = {
    "config": config.executar,
    "lote": lote.executar,
    "desktop": desktop.executar,
    "catalogo": catalogo.executar,
    "portal": portal.executar,
    "faturas": faturas.executar,
    "tudo": executar_tudo
}


def executar_comando(comando):

    if comando not in COMANDOS:

        print(f"Comando invalido: {comando}")

        return 1

    try:

        COMANDOS[comando]()

        return 0

    except Exception:

        logging.exception(
            "Erro ao executar comando: %s",
            comando
        )

        return 1


def menu():

    opcoes = {
        "1": "config",
        "2": "lote",
        "3": "desktop",
        "4": "catalogo",
        "5": "portal",
        "6": "faturas",
        "7": "tudo"
    }

    while True:

        print("\n===== RPA CONTAFACIL =====")

        print("1 - Configuracoes")
        print("2 - Processar lotes")
        print("3 - ERP Desktop")
        print("4 - Catalogo")
        print("5 - Portal de fornecedores")
        print("6 - Processar faturas PDF")
        print("7 - Executar tudo")
        print("0 - Sair")

        opcao = input("Escolha uma opcao: ").strip()

        if opcao == "0":

            print("Encerrando robo...")

            return 0

        elif opcao in opcoes:

            executar_comando(opcoes[opcao])

        else:

            print("Opcao invalida!")


def main():

    configurar_logs()

    if len(sys.argv) > 1:

        return executar_comando(sys.argv[1])

    return menu()


if __name__ == "__main__":

    sys.exit(main())