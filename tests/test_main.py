import io

import pytest

from gerador_cards.erros import EntradaVazia
from main import ler_user_story


def test_entrada_vazia_gera_erro(monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO("   \n\n"))

    with pytest.raises(EntradaVazia):
        ler_user_story()


def test_le_user_story_com_varias_linhas(monkeypatch):
    monkeypatch.setattr("sys.stdin", io.StringIO("Como cliente,\nquero pegar um livro.\n"))

    assert ler_user_story() == "Como cliente,\nquero pegar um livro."