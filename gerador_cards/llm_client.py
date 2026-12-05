import json
import logging
import time

import requests

from gerador_cards.resposta import MARCADOR_NAO_E_USER_STORY

from gerador_cards.config import TIMEOUT_PADRAO

from gerador_cards.erros import (
    ConfiguracaoInvalida,
    CredencialAusente,
    CredencialInvalida,
    FalhaDeComunicacao,
    LLMIndisponivel,
    RespostaInvalida,
    TempoEsgotado,
)

logger = logging.getLogger(__name__)

PROMPT = """Receba a User Story abaixo e a divida em cards, cada um com seu título e descrição, para um quadro Kanban.

Regras:
- Use somente informações presentes na User Story.
- Não invente prazos, horas ou responsáveis.
- Se o texto não for uma User Story (não descreve algo que um usuário quer fazer em um sistema), responda apenas: {marcador}
- Para cada card, use exatamente este formato:

Card N
Título: ...
Descrição: ...

Aqui está a User Story:
{user_story}"""


def montar_requisicao(user_story, config):
    """Prepara a URL, os cabeçalhos e o corpo do pedido ao Ollama."""
    url = config.base_url + "/api/generate"

    cabecalhos = {}
    if config.api_key:
        cabecalhos["Authorization"] = f"Bearer {config.api_key}"

    corpo = {
        "model": config.modelo,
        "prompt": PROMPT.format(user_story=user_story, marcador=MARCADOR_NAO_E_USER_STORY),
        "stream": True,
        "think": False,
        "options": {
            "temperature": config.temperatura,
            "num_predict": config.max_tokens,
        },
    }
    return url, cabecalhos, corpo


def chamar_modelo(url, cabecalhos, corpo, timeout=TIMEOUT_PADRAO):
    """Envia o pedido e devolve o texto gerado. Converte erros técnicos em erros do projeto."""
    logger.info("Enviando pedido ao LLM: %s", url)
    inicio = time.monotonic()
    try:
        resposta = requests.post(
            url,
            json=corpo,
            headers=cabecalhos,
            timeout=timeout,
            verify=False,  # TEMPORÁRIO: certificado autoassinado
            stream=True,
        )
        logger.info("LLM respondeu com status HTTP %d", resposta.status_code)
        _verificar_status(resposta, enviou_chave="Authorization" in cabecalhos)
        texto = _ler_streaming(resposta)
        logger.info(
            "Resposta recebida em %.1f s (%d caracteres)", time.monotonic() - inicio, len(texto)
        )
        return texto
    except requests.exceptions.Timeout as erro:
        raise TempoEsgotado(
            f"O LLM não respondeu em {timeout} segundos. Tente novamente mais tarde."
        ) from erro
    except requests.exceptions.ConnectionError as erro:
        raise FalhaDeComunicacao(
            "Não foi possível conectar ao servidor do LLM. Confira a LLM_BASE_URL e a sua rede."
        ) from erro
    except requests.exceptions.RequestException as erro:
        raise FalhaDeComunicacao(f"Falha na comunicação com o LLM: {erro}") from erro


def _verificar_status(resposta, enviou_chave):
    status = resposta.status_code

    if status in (401, 403):
        if enviou_chave:
            raise CredencialInvalida("O serviço do LLM recusou a credencial. Confira a LLM_API_KEY.")
        raise CredencialAusente("O serviço do LLM exige uma credencial. Defina a LLM_API_KEY no .env.")
    if status == 404:
        raise ConfiguracaoInvalida(
            "O servidor não encontrou o endereço ou o modelo pedido. Confira a LLM_BASE_URL e o LLM_MODEL."
        )
    if status in (502, 503):
        raise LLMIndisponivel(
            f"O LLM está indisponível no momento (HTTP {status}). Ele pode estar iniciando; tente de novo em alguns minutos."
        )
    if status == 504:
        raise TempoEsgotado("O servidor do LLM demorou demais para responder (HTTP 504).")
    if status >= 400:
        raise FalhaDeComunicacao(f"O servidor do LLM respondeu com erro (HTTP {status}).")


def _ler_streaming(resposta):
    texto = ""
    for linha in resposta.iter_lines():
        if not linha:
            continue
        try:
            pedaco = json.loads(linha)
        except json.JSONDecodeError as erro:
            raise RespostaInvalida("O LLM enviou uma resposta em formato inesperado.") from erro

        if "error" in pedaco:
            raise RespostaInvalida(f"O LLM informou um erro: {pedaco['error']}")

        texto += pedaco.get("response", "")
        if pedaco.get("done"):
            break
    return texto