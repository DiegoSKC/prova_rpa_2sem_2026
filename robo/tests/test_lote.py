from decimal import Decimal

import config

from modules.lote import decidir_status, processar_lote


CNPJ_VALIDO = "11.222.333/0001-81"


def test_pagamento_aprovado(monkeypatch):

    monkeypatch.setattr(config, "LIMITE_ALCADA", 10000)

    resultado = decidir_status(
        Decimal("1000.00"),
        CNPJ_VALIDO,
        "Tecnologia"
    )

    assert resultado == "APROVADO"


def test_acima_da_alcada(monkeypatch):

    monkeypatch.setattr(config, "LIMITE_ALCADA", 10000)

    resultado = decidir_status(
        Decimal("15000.00"),
        CNPJ_VALIDO,
        "Tecnologia"
    )

    assert resultado == "AUDITORIA"


def test_marketing(monkeypatch):

    monkeypatch.setattr(config, "LIMITE_ALCADA", 10000)
    monkeypatch.setattr(config, "LIMITE_MARKETING", 5000)

    resultado = decidir_status(
        Decimal("6000.00"),
        CNPJ_VALIDO,
        "Marketing"
    )

    assert resultado == "AUDITORIA"


def test_cnpj_invalido():

    assert decidir_status(
        Decimal("1000"),
        "123",
        "Tecnologia"
    ) == "REJEITADO_CADASTRO"


def test_valor_negativo():

    assert decidir_status(
        Decimal("-100"),
        CNPJ_VALIDO,
        "Tecnologia"
    ) == "ERRO_CRITICO"


def test_valor_zero():

    assert decidir_status(
        Decimal("0"),
        CNPJ_VALIDO,
        "Tecnologia"
    ) == "ERRO_CRITICO"


def test_valor_nan():

    assert decidir_status(
        Decimal("NaN"),
        CNPJ_VALIDO,
        "Tecnologia"
    ) == "ERRO_CRITICO"


def test_marketing_aprovado(monkeypatch):

    monkeypatch.setattr(config, "LIMITE_ALCADA", 10000)
    monkeypatch.setattr(config, "LIMITE_MARKETING", 5000)

    assert decidir_status(
        Decimal("4000"),
        CNPJ_VALIDO,
        "Marketing"
    ) == "APROVADO"


def test_mudanca_alcada(monkeypatch):

    monkeypatch.setattr(config, "LIMITE_ALCADA", 3000)

    assert decidir_status(
        Decimal("4000"),
        CNPJ_VALIDO,
        "Tecnologia"
    ) == "AUDITORIA"


def test_interrupcao_lote(tmp_path, monkeypatch):

    monkeypatch.setattr(config, "LIMITE_ALCADA", 10000)

    caminho = tmp_path / "lote_teste.csv"

    caminho.write_text(
        "id_pagamento;cnpj_fornecedor;valor;vencimento\n"
        "PG-0001;11.222.333/0001-81;1000;2026-12-20\n"
        "PG-0002;11.222.333/0001-81;-100;2026-12-20\n"
        "PG-0003;11.222.333/0001-81;500;2026-12-20\n",
        encoding="utf-8"
    )

    fornecedores = {
        "11222333000181": "Tecnologia"
    }

    resultados = processar_lote(caminho, fornecedores)

    assert len(resultados) == 3

    assert resultados[0]["status"] == "APROVADO"

    assert resultados[1]["status"] == "ERRO_CRITICO"

    assert resultados[2]["status"] == "NAO_PROCESSADO"