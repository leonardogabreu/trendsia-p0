import logging
import os
from dataclasses import dataclass, field

from gerador_cards.erros import ConfiguracaoInvalida

logger = logging.getLogger(__name__)

TEMPERATURA_PADRAO = 0.2
MAX_TOKENS_PADRAO = 1024
TIMEOUT_PADRAO = 180


@dataclass
class Configuracao:
    base_url: str
    modelo: str
    api_key: str | None = field(default=None, repr=False)
    temperatura: float = TEMPERATURA_PADRAO
    max_tokens: int = MAX_TOKENS_PADRAO
    timeout: int = TIMEOUT_PADRAO


def carregar_configuracao():
    base_url = os.environ.get("LLM_BASE_URL", "").strip()
    modelo = os.environ.get("LLM_MODEL", "").strip()
    api_key = os.environ.get("LLM_API_KEY", "").strip() or None

    if not base_url:
        raise ConfiguracaoInvalida("A variável LLM_BASE_URL não foi definida. Veja o .env.example.")
    if not base_url.startswith(("http://", "https://")):
        raise ConfiguracaoInvalida(
            f"LLM_BASE_URL precisa começar com http:// ou https:// (valor atual: {base_url})."
        )
    if not modelo:
        raise ConfiguracaoInvalida("A variável LLM_MODEL não foi definida. Veja o .env.example.")

    config = Configuracao(
    base_url=base_url.rstrip("/"),
    modelo=modelo,
    api_key=api_key,
    temperatura=_ler_numero("LLM_TEMPERATURA", TEMPERATURA_PADRAO, float, 0, 2),
    max_tokens=_ler_numero("LLM_MAX_TOKENS", MAX_TOKENS_PADRAO, int, 1, 8192),
    timeout=_ler_numero("LLM_TIMEOUT", TIMEOUT_PADRAO, int, 1, 600),
    )
    logger.info(
        "Configuração carregada: url=%s, modelo=%s, temperatura=%s, max_tokens=%s, timeout=%ss, chave=%s",
        config.base_url,
        config.modelo,
        config.temperatura,
        config.max_tokens,
        config.timeout,
        "definida" if config.api_key else "não definida",
    )
    return config


def _ler_numero(nome, padrao, tipo, minimo, maximo):
    """Lê uma variável numérica opcional. Sem valor, usa o padrão; com valor inválido, lança erro."""
    valor = os.environ.get(nome, "").strip()
    if not valor:
        return padrao

    try:
        numero = tipo(valor)
    except ValueError:
        raise ConfiguracaoInvalida(f"{nome} precisa ser um número (valor atual: {valor}).") from None

    if not minimo <= numero <= maximo:
        raise ConfiguracaoInvalida(
            f"{nome} precisa estar entre {minimo} e {maximo} (valor atual: {valor})."
        )
    return numero