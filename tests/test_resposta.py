import pytest

from gerador_cards.erros import EntradaInvalida, RespostaInvalida
from gerador_cards.resposta import Card, interpretar_resposta


def test_interpreta_cards_no_formato_pedido():
    texto = "Card 1\nTítulo: Cadastro\nDescrição: Cadastrar o cliente.\n\nCard 2\nTítulo: Consulta\nDescrição: Consultar o estoque."

    cards = interpretar_resposta(texto)

    assert cards == [
        Card("Cadastro", "Cadastrar o cliente."),
        Card("Consulta", "Consultar o estoque."),
    ]


def test_aceita_markdown_em_negrito():
    texto = "**Título:** Cadastro\n**Descrição:** Cadastrar o cliente."

    cards = interpretar_resposta(texto)

    assert cards == [Card("Cadastro", "Cadastrar o cliente.")]


def test_resposta_vazia_gera_erro():
    with pytest.raises(RespostaInvalida):
        interpretar_resposta("   \n  ")


def test_resposta_fora_do_formato_gera_erro():
    with pytest.raises(RespostaInvalida):
        interpretar_resposta("Aqui estão algumas ideias soltas.")


def test_marcador_indica_que_nao_e_user_story():
    with pytest.raises(EntradaInvalida):
        interpretar_resposta("NAO_E_USER_STORY")