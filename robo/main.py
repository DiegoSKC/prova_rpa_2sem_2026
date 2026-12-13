import sys
import logging

import config

from modules import lote
from modules.utils import configurar_logs


COMANDOS = {
    "config": config.executar,
    "lote": lote.executar
}


def executar_comando(comando: str) -> int:

    if comando not in COMANDOS:

        print("Comando invalido!")

        return 1

    try:

        COMANDOS[comando]()

        return 0

    except Exception as erro:

        logging.error("Erro na execucao: %s", erro)

        return 1


def menu() -> None:

    while True:

        print("\n===== RPA CONTAFACIL =====")

        print("1 - Configuracao")
        print("2 - Processar lotes")
        print("0 - Sair")

        opcao = input("Escolha uma opcao: ")

        if opcao == "1":

            executar_comando("config")

        elif opcao == "2":

            executar_comando("lote")

        elif opcao == "0":

            print("Encerrando robo...")

            break

        else:

            print("Opcao invalida!")


def main() -> int:

    configurar_logs()

    if len(sys.argv) > 1:

        return executar_comando(sys.argv[1])

    menu()

    return 0


if __name__ == "__main__":

    sys.exit(main())