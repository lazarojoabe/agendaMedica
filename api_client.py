import os
import logging
import requests

logger = logging.getLogger("agenda")

MOCK_API_URL = os.environ.get("MOCK_API_URL", "http://localhost:5001/agendamentos")
REQUEST_TIMEOUT = float(os.environ.get("API_TIMEOUT", "5"))

CAMPOS_OBRIGATORIOS = [
    "paciente",
    "cpf",
    "medico",
    "especialidade",
    "data",
    "horario",
    "convenio",
    "status",
]


class ApiIndisponivelError(Exception):
    pass


class ApiRespostaInvalidaError(Exception):
    pass


def buscar_agendamentos():
    try:
        resp = requests.get(MOCK_API_URL, timeout=REQUEST_TIMEOUT)
    except requests.exceptions.ConnectionError as exc:
        logger.error("api de agendamentos indisponivel: %s", exc)
        raise ApiIndisponivelError("nao foi possivel conectar a API de agendamentos")
    except requests.exceptions.Timeout as exc:
        logger.error("timeout ao consultar a api de agendamentos: %s", exc)
        raise ApiIndisponivelError("a API de agendamentos demorou demais para responder")

    if resp.status_code != 200:
        logger.error("api de agendamentos retornou status %s", resp.status_code)
        raise ApiIndisponivelError("a API de agendamentos retornou um erro")

    try:
        dados = resp.json()
    except ValueError as exc:
        logger.error("resposta da api nao e um json valido: %s", exc)
        raise ApiRespostaInvalidaError("resposta invalida da API de agendamentos")

    if not isinstance(dados, list):
        logger.error("formato de resposta inesperado da api: %s", type(dados))
        raise ApiRespostaInvalidaError("formato de resposta inesperado da API")

    validos = []
    for item in dados:
        faltando = [campo for campo in CAMPOS_OBRIGATORIOS if campo not in item]
        if faltando:
            logger.warning("registro descartado por falta de campos %s: %s", faltando, item)
            continue
        validos.append(item)

    return validos
