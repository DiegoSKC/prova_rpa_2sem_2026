import pytest

from decimal import Decimal
from modules.utils import (
    validar_cnpj,
    normalizar_valor,
    normalizar_data
)


def test_cnpj_valido():
    assert validar_cnpj("11.222.333/0001-81")


def test_cnpj_invalido():
    assert not validar_cnpj("11.111.111/1111-11")


def test_valor_brasileiro():
    assert normalizar_valor(
        "R$ 1.250,00"
    ) == Decimal("1250.00")


def test_valor_invalido():
    with pytest.raises(Exception):
        normalizar_valor("abc")


def test_data_iso():
    assert normalizar_data(
        "2026-12-12"
    ) == "12/12/2026"


def test_data_brasileira():
    assert normalizar_data(
        "12/12/2026"
    ) == "12/12/2026"


def test_data_invalida():
    with pytest.raises(ValueError):
        normalizar_data("32/12/2026")