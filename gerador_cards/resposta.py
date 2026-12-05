import logging
from dataclasses import dataclass

from gerador_cards.erros import EntradaInvalida, RespostaInvalida

logger = logging.getLogger(__name__)

MARCADOR_NAO_E_USER_STORY = "NAO_E_USER_STORY"


@dataclass
class Card:
    titulo: str
    descricao: str


def interpretar_resposta(texto):
    """Transforma o texto do LLM numa lista de cards. Lança erro se a resposta não servir."""
    texto = texto.strip()
    if not texto:
        raise RespostaInvalida("O LLM devolveu uma resposta vazia. Tente novamente.")
    if MARCADOR_NAO_E_USER_STORY in texto:
        raise EntradaInvalida(
            "O texto informado não parece ser uma User Story. "
            "Descreva o que o usuário quer fazer no sistema e por quê."
        )

    cards = []
    titulo = None
    for linha in texto.splitlines():
        linha = linha.replace("*", "").strip()
        if linha.startswith("Título:"):
            titulo = linha.removeprefix("Título:").strip()
        elif linha.startswith("Descrição:") and titulo:
            descricao = linha.removeprefix("Descrição:").strip()
            if descricao:
                cards.append(Card(titulo, descricao))
            titulo = None

    if not cards:
        raise RespostaInvalida(
            "O LLM respondeu, mas fora do formato esperado (Título/Descrição). Tente novamente."
        )
    logger.info("%d card(s) interpretado(s)", len(cards))
    return cards