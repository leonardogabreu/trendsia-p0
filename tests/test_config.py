import pytest

from gerador_cards.config import carregar_configuracao
from gerador_cards.erros import ConfiguracaoInvalida


def test_carrega_configuracao_valida(monkeypatch):
    monkeypatch.setenv("LLM_BASE_URL", "https://exemplo:9001/")
    monkeypatch.setenv("LLM_MODEL", "modelo-teste")
    monkeypatch.delenv("LLM_API_KEY", raising=False)

    config = carregar_configuracao()

    assert config.base_url == "https://exemplo:9001"
    assert config.modelo == "modelo-teste"
    assert config.api_key is None


def test_url_ausente_gera_erro(monkeypatch):
    monkeypatch.delenv("LLM_BASE_URL", raising=False)
    monkeypatch.setenv("LLM_MODEL", "modelo-teste")

    with pytest.raises(ConfiguracaoInvalida):
        carregar_configuracao()


def test_url_sem_http_gera_erro(monkeypatch):
    monkeypatch.setenv("LLM_BASE_URL", "exemplo:9001")
    monkeypatch.setenv("LLM_MODEL", "modelo-teste")

    with pytest.raises(ConfiguracaoInvalida):
        carregar_configuracao()


def test_modelo_ausente_gera_erro(monkeypatch):
    monkeypatch.setenv("LLM_BASE_URL", "https://exemplo:9001")
    monkeypatch.delenv("LLM_MODEL", raising=False)

    with pytest.raises(ConfiguracaoInvalida):
        carregar_configuracao()


def test_chave_nao_aparece_ao_imprimir_configuracao(monkeypatch):
    monkeypatch.setenv("LLM_BASE_URL", "https://exemplo:9001")
    monkeypatch.setenv("LLM_MODEL", "modelo-teste")
    monkeypatch.setenv("LLM_API_KEY", "chave-secreta")

    config = carregar_configuracao()

    assert config.api_key == "chave-secreta"
    assert "chave-secreta" not in str(config)