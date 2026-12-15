import sys
import logging

import config

from modules import lote, desktop, catalogo, portal
from modules.utils import configurar_logs


def executar_tudo():

    logging.info("Iniciando automacao completa")

    lote.executar()
    catalogo.executar()
    portal.executar()

    logging.info("Automacao completa finalizada")


COMANDOS = {
    "config": config.executar,
    "lote": lote.executar,
    "desktop": desktop.executar,
    "catalogo": catalogo.executar,
    "portal": portal.executar,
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

    while True:

        print("\n===== RPA CONTAFACIL =====")

        print("1 - Configuracoes")
        print("2 - Processar lotes")
        print("3 - ERP Desktop")
        print("4 - Catalogo")
        print("5 - Portal de fornecedores")
        print("6 - Executar tudo")
        print("0 - Sair")

        opcao = input("Escolha uma opcao: ").strip()

        if opcao == "1":

            executar_comando("config")

        elif opcao == "2":

            executar_comando("lote")

        elif opcao == "3":

            executar_comando("desktop")

        elif opcao == "4":

            executar_comando("catalogo")

        elif opcao == "5":

            executar_comando("portal")

        elif opcao == "6":

            executar_comando("tudo")

        elif opcao == "0":

            print("Encerrando robo...")

            return 0

        else:

            print("Opcao invalida!")


def main():

    configurar_logs()

    if len(sys.argv) > 1:

        return executar_comando(sys.argv[1])

    return menu()


if __name__ == "__main__":

    sys.exit(main())