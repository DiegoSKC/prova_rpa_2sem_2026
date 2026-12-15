import logging
import time
import requests

from bs4 import BeautifulSoup
from urllib.robotparser import RobotFileParser
from urllib.parse import urljoin

import config

from modules.utils import normalizar_valor, salvar_csv


def executar() -> None:

    url = urljoin(config.BASE_URL, "/catalogo/")

    user_agent = f"ContaFacilBot/1.0 (RA {config.RA})"

    headers = {
        "User-Agent": user_agent
    }

    robots = RobotFileParser()

    robots_url = urljoin(config.BASE_URL, "/robots.txt")

    resposta_robots = requests.get(
        robots_url,
        headers=headers,
        timeout=config.TIMEOUT_SEGUNDOS
    )

    resposta_robots.raise_for_status()

    robots.parse(resposta_robots.text.splitlines())

    delay = robots.crawl_delay(user_agent) or 1

    produtos = []
    paginas_visitadas = set()

    time.sleep(delay)

    while url and url not in paginas_visitadas:

        if not robots.can_fetch(user_agent, url):
            raise RuntimeError(f"Acesso proibido: {url}")

        paginas_visitadas.add(url)

        logging.info("Acessando catalogo: %s", url)

        resposta = requests.get(
            url,
            headers=headers,
            timeout=config.TIMEOUT_SEGUNDOS,
            allow_redirects=False
        )

        if resposta.status_code != 200:
            raise RuntimeError(
                f"Erro HTTP: {resposta.status_code}"
            )

        soup = BeautifulSoup(
            resposta.text,
            "html.parser"
        )

        cards = soup.select("article.produto-card")

        for card in cards:

            try:

                sku = card.select_one(
                    ".sku"
                ).get_text(strip=True)

                nome = " ".join(
                    card.select_one(
                        ".produto-nome"
                    ).get_text().split()
                )

                fornecedor = card.select_one(
                    ".fornecedor"
                ).get_text(strip=True)

                promocional = card.select_one(
                    ".preco--promocional"
                )

                regular = card.select_one(
                    ".preco--regular"
                )

                if promocional is not None:

                    preco = normalizar_valor(
                        promocional.get_text(strip=True)
                    )

                    em_promocao = "sim"

                else:

                    preco = normalizar_valor(
                        regular.get_text(strip=True)
                    )

                    em_promocao = "nao"

                produtos.append({
                    "sku": sku,
                    "nome": nome,
                    "fornecedor": fornecedor,
                    "preco": f"{preco:.2f}",
                    "em_promocao": em_promocao
                })

                logging.info(
                    "Produto extraido: %s", sku
                )

            except Exception as erro:

                logging.error(
                    "Erro ao extrair produto: %s", erro
                )

                continue

        proxima = soup.select_one("a.proxima")

        if proxima and proxima.get("href"):

            url = urljoin(url, proxima["href"])

            time.sleep(delay)

        else:

            break

    produtos.sort(
        key=lambda produto: produto["sku"]
    )

    salvar_csv(
        "catalogo.csv",
        [
            "sku",
            "nome",
            "fornecedor",
            "preco",
            "em_promocao"
        ],
        produtos
    )

    logging.info(
        "Catalogo finalizado: %s produtos",
        len(produtos)
    )

    print(f"Total de produtos: {len(produtos)}")