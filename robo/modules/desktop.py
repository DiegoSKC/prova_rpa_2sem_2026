import csv
import logging
import pyautogui
import config


def executar() -> None:

    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0.5

    # Localiza a janela do ERP
    janelas = pyautogui.getWindowsWithTitle(
        "ERP Legado - Contas a Pagar"
    )

    if not janelas:
        logging.error("ERP desktop nao encontrado.")
        raise RuntimeError("Abra o ERP primeiro.")

    janela = janelas[0]

    # Leitura dos pagamentos aprovados
    caminho = config.SAIDA / "lote_resultado.csv"

    with open(caminho, encoding="utf-8") as arquivo:

        leitor = csv.DictReader(arquivo)

        aprovados = [
            linha for linha in leitor
            if linha["status"] == "APROVADO"
        ]

    # Cria a pasta de evidencias
    evidencias = config.SAIDA / "evidencias"
    evidencias.mkdir(exist_ok=True)

    # Ativa a janela
    if janela.isMinimized:
        janela.restore()

    janela.activate()

    # Captura a tela inicial
    pyautogui.screenshot().save(
        evidencias / "desktop_antes.png"
    )

    enviados = 0

    # Percorre os pagamentos aprovados
    for pagamento in aprovados:

        if not janela.isActive:
            raise RuntimeError("ERP perdeu o foco.")

        # ID do pagamento
        pyautogui.write(
            pagamento["id_pagamento"],
            interval=0.05
        )

        pyautogui.press("tab")

        # CNPJ
        pyautogui.write(
            pagamento["cnpj"],
            interval=0.05
        )

        pyautogui.press("tab")

        # Valor
        valor = pagamento["valor"].replace(".", ",")

        pyautogui.write(valor, interval=0.05)

        pyautogui.press("tab")

        # Vencimento
        pyautogui.write(
            pagamento["vencimento"],
            interval=0.05
        )

        # Salva o pagamento
        pyautogui.press("enter")

        enviados += 1

        logging.info(
            "Pagamento enviado ao ERP: %s",
            pagamento["id_pagamento"]
        )

    # Captura a tela final
    pyautogui.screenshot().save(
        evidencias / "desktop_depois.png"
    )

    print(f"Total de pagamentos enviados: {enviados}")