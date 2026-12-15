import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")


def converter_bool(valor: str) -> bool:
    return valor.strip().lower() in ("true", "1", "sim")


BOT_NAME = os.getenv("BOT_NAME", "ContaFacilBot")
RA = os.getenv("RA", "")

MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
TIMEOUT_SEGUNDOS = float(os.getenv("TIMEOUT_SEGUNDOS", "10"))

MODO_PRODUCAO = converter_bool(
    os.getenv("MODO_PRODUCAO", "false")
)

LIMITE_ALCADA = float(os.getenv("LIMITE_ALCADA", "10000"))
LIMITE_MARKETING = float(os.getenv("LIMITE_MARKETING", "5000"))

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")

PORTAL_USUARIO = os.getenv("PORTAL_USUARIO", "")
PORTAL_SENHA = os.getenv("PORTAL_SENHA", "")
ERP_TOKEN = os.getenv("ERP_TOKEN", "")

SMTP_HOST = os.getenv("SMTP_HOST", "localhost")
SMTP_PORT = int(os.getenv("SMTP_PORT", "1025"))
SMTP_TLS = converter_bool(os.getenv("SMTP_TLS", "false"))

SMTP_USUARIO = os.getenv("SMTP_USUARIO", "")
SMTP_SENHA = os.getenv("SMTP_SENHA", "")

EMAIL_REMETENTE = os.getenv("EMAIL_REMETENTE", "")
EMAIL_DESTINATARIO = os.getenv("EMAIL_DESTINATARIO", "")

DADOS = BASE_DIR.parent / "dados"
SAIDA = BASE_DIR / "saida"
ESTADO = BASE_DIR / "estado"

SAIDA.mkdir(exist_ok=True)
ESTADO.mkdir(exist_ok=True)


def executar() -> None:
    for nome, valor in globals().copy().items():
        if nome.isupper():
            tipo = type(valor)

            if "SENHA" in nome or "TOKEN" in nome:
                valor = "****"

            print(f"{nome}: {valor} - {tipo}")