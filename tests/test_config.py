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


def test_parametros_de_geracao_usam_o_padrao(monkeypatch):
    monkeypatch.setenv("LLM_BASE_URL", "https://exemplo:9001")
    monkeypatch.setenv("LLM_MODEL", "modelo-teste")
    for nome in ("LLM_TEMPERATURA", "LLM_MAX_TOKENS", "LLM_TIMEOUT"):
        monkeypatch.delenv(nome, raising=False)

    config = carregar_configuracao()

    assert config.temperatura == 0.2
    assert config.max_tokens == 1024
    assert config.timeout == 180


def test_le_parametros_de_geracao(monkeypatch):
    monkeypatch.setenv("LLM_BASE_URL", "https://exemplo:9001")
    monkeypatch.setenv("LLM_MODEL", "modelo-teste")
    monkeypatch.setenv("LLM_TEMPERATURA", "0.7")
    monkeypatch.setenv("LLM_MAX_TOKENS", "500")
    monkeypatch.setenv("LLM_TIMEOUT", "60")

    config = carregar_configuracao()

    assert config.temperatura == 0.7
    assert config.max_tokens == 500
    assert config.timeout == 60


@pytest.mark.parametrize(
    "nome, valor",
    [
        ("LLM_TEMPERATURA", "quente"),
        ("LLM_TEMPERATURA", "3"),
        ("LLM_MAX_TOKENS", "1.5"),
        ("LLM_MAX_TOKENS", "0"),
        ("LLM_TIMEOUT", "-10"),
    ],
)
def test_parametro_de_geracao_invalido_gera_erro(monkeypatch, nome, valor):
    monkeypatch.setenv("LLM_BASE_URL", "https://exemplo:9001")
    monkeypatch.setenv("LLM_MODEL", "modelo-teste")
    monkeypatch.setenv(nome, valor)

    with pytest.raises(ConfiguracaoInvalida):
        carregar_configuracao()