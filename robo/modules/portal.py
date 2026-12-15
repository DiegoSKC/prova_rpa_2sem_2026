import logging

from decimal import Decimal
from urllib.parse import urlencode, urlparse, parse_qs

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

import config

from modules.utils import normalizar_valor, salvar_csv


CENTROS_CUSTO = {
    "Tecnologia": "CC-100",
    "Limpeza": "CC-200",
    "Logistica": "CC-300",
    "Escritorio": "CC-400",
    "Marketing": "CC-500"
}


def login(driver, wait) -> None:

    driver.get(
        f"{config.BASE_URL}/portal/login.html"
    )

    usuario = wait.until(
        EC.visibility_of_element_located(
            (By.ID, "usuario")
        )
    )

    usuario.send_keys(config.PORTAL_USUARIO)

    senha = driver.find_element(By.ID, "senha")

    senha.send_keys(config.PORTAL_SENHA)

    entrar = wait.until(
        EC.element_to_be_clickable(
            (By.ID, "entrar")
        )
    )

    entrar.click()

    wait.until(
        EC.url_contains("faturas.html")
    )

    logging.info("Login realizado com sucesso")


def extrair_pendencias(driver, wait) -> list[dict]:

    pendencias = []

    while True:

        wait.until(
            EC.visibility_of_element_located(
                (By.ID, "conteudo")
            )
        )

        linhas = driver.find_elements(
            By.CSS_SELECTOR,
            "#tabela-faturas tbody tr"
        )

        for linha in linhas:

            try:

                numero = linha.find_element(
                    By.CSS_SELECTOR, ".numero"
                ).text.strip()

                fornecedor = linha.find_element(
                    By.CSS_SELECTOR, ".fornecedor"
                ).text.strip()

                cnpj = linha.find_element(
                    By.CSS_SELECTOR, ".cnpj"
                ).text.strip()

                categoria = linha.find_element(
                    By.CSS_SELECTOR, ".categoria"
                ).text.strip()

                valor = normalizar_valor(
                    linha.find_element(
                        By.CSS_SELECTOR, ".valor"
                    ).text
                )

                vencimento = linha.find_element(
                    By.CSS_SELECTOR, ".vencimento"
                ).text.strip()

                pendencias.append({
                    "numero": numero,
                    "fornecedor": fornecedor,
                    "cnpj": cnpj,
                    "categoria": categoria,
                    "valor": f"{valor:.2f}",
                    "vencimento": vencimento
                })

                logging.info(
                    "Fatura extraida: %s", numero
                )

            except Exception as erro:

                logging.error(
                    "Erro ao extrair fatura: %s", erro
                )

                continue

        proxima = driver.find_element(
            By.XPATH,
            "//button[@id='proxima']"
        )

        if not proxima.is_enabled():

            break

        corpo = driver.find_element(
            By.CSS_SELECTOR,
            "#tabela-faturas tbody"
        )

        proxima.click()

        wait.until(
            EC.staleness_of(corpo)
        )

    salvar_csv(
        "portal_pendencias.csv",
        [
            "numero",
            "fornecedor",
            "cnpj",
            "categoria",
            "valor",
            "vencimento"
        ],
        pendencias
    )

    logging.info(
        "Total de pendencias: %s",
        len(pendencias)
    )

    print(f"Total de pendencias: {len(pendencias)}")

    return pendencias


def aprovar_fatura(driver, wait, fatura: dict) -> dict:

    numero = fatura["numero"]

    valor = Decimal(fatura["valor"])

    limite = Decimal(str(config.LIMITE_ALCADA))

    if valor > limite:

        logging.warning(
            "Fatura aguardando analise humana: %s",
            numero
        )

        return {
            "numero": numero,
            "centro_custo": "",
            "status": "AGUARDANDO_HUMANO",
            "protocolo": ""
        }

    centro = CENTROS_CUSTO[fatura["categoria"]]

    parametros = urlencode({
        "numero": numero
    })

    driver.get(
        f"{config.BASE_URL}/portal/aprovar.html?{parametros}"
    )

    elemento = wait.until(
        EC.element_to_be_clickable(
            (By.ID, "centro-custo")
        )
    )

    Select(elemento).select_by_value(centro)

    wait.until(
        EC.frame_to_be_available_and_switch_to_it(
            (By.ID, "frame-observacao")
        )
    )

    try:

        observacao = wait.until(
            EC.visibility_of_element_located(
                (By.ID, "observacao")
            )
        )

        observacao.clear()

        observacao.send_keys(
            f"Aprovado pelo robo - RA {config.RA}"
        )

    finally:

        driver.switch_to.default_content()

    wait.until(
        EC.element_to_be_clickable(
            (By.ID, "aprovar")
        )
    ).click()

    wait.until(
        EC.alert_is_present()
    ).accept()

    comprovante = wait.until(
        EC.element_to_be_clickable(
            (By.ID, "link-comprovante")
        )
    )

    janela_original = driver.current_window_handle

    janelas_anteriores = driver.window_handles

    comprovante.click()

    wait.until(
        EC.new_window_is_opened(janelas_anteriores)
    )

    nova_janela = next(
        janela for janela in driver.window_handles
        if janela not in janelas_anteriores
    )

    driver.switch_to.window(nova_janela)

    try:

        wait.until(
            EC.url_contains("protocolo=")
        )

        parametros_url = parse_qs(
            urlparse(driver.current_url).query
        )

        protocolo = parametros_url.get(
            "protocolo", [""]
        )[0]

        if not protocolo:

            raise RuntimeError(
                "Protocolo nao encontrado"
            )

    finally:

        driver.close()

        driver.switch_to.window(janela_original)

    logging.info(
        "Fatura aprovada: %s | Protocolo: %s",
        numero,
        protocolo
    )

    return {
        "numero": numero,
        "centro_custo": centro,
        "status": "APROVADA",
        "protocolo": protocolo
    }


def processar_aprovacoes(
    driver,
    wait,
    pendencias: list[dict]
) -> None:

    resultados = []

    falhas = 0

    for fatura in pendencias:

        try:

            resultado = aprovar_fatura(
                driver,
                wait,
                fatura
            )

            resultados.append(resultado)

        except Exception as erro:

            falhas += 1

            logging.error(
                "Erro ao aprovar fatura %s: %s",
                fatura["numero"],
                erro
            )

            continue

    salvar_csv(
        "portal_aprovacoes.csv",
        [
            "numero",
            "centro_custo",
            "status",
            "protocolo"
        ],
        resultados
    )

    aprovadas = sum(
        1 for resultado in resultados
        if resultado["status"] == "APROVADA"
    )

    aguardando = sum(
        1 for resultado in resultados
        if resultado["status"] == "AGUARDANDO_HUMANO"
    )

    print("\n===== RESULTADO DO PORTAL =====")

    print(f"Faturas aprovadas: {aprovadas}")

    print(f"Aguardando humano: {aguardando}")

    print(f"Falhas: {falhas}")

    if falhas:

        raise RuntimeError(
            f"Portal finalizado com {falhas} falhas"
        )


def executar() -> None:

    driver = webdriver.Chrome()

    try:

        wait = WebDriverWait(
            driver,
            config.TIMEOUT_SEGUNDOS
        )

        login(driver, wait)

        pendencias = extrair_pendencias(
            driver,
            wait
        )

        processar_aprovacoes(
            driver,
            wait,
            pendencias
        )

        logging.info(
            "Automacao do portal finalizada"
        )

    finally:

        driver.quit()