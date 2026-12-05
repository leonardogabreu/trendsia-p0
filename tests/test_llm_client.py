"""Testes simulados: o requests.post é trocado por um objeto falso, sem chamar o LLM de verdade."""
from unittest.mock import Mock

import pytest
import requests

from gerador_cards.config import Configuracao
from gerador_cards.erros import (
    ConfiguracaoInvalida,
    CredencialAusente,
    CredencialInvalida,
    FalhaDeComunicacao,
    LLMIndisponivel,
    RespostaInvalida,
    TempoEsgotado,
)
from gerador_cards.llm_client import chamar_modelo, montar_requisicao


def resposta_falsa(status=200, linhas=()):
    """Imita a resposta do requests: um status e as linhas do streaming (em bytes)."""
    resposta = Mock()
    resposta.status_code = status
    resposta.iter_lines.return_value = linhas
    return resposta


def simular_post(monkeypatch, retorno=None, erro=None):
    """Troca o requests.post por um falso que devolve `retorno` ou lança `erro`."""
    post_falso = Mock(return_value=retorno, side_effect=erro)
    monkeypatch.setattr(requests, "post", post_falso)
    return post_falso


def pedido(api_key=None):
    config = Configuracao(base_url="https://exemplo:9001", modelo="modelo-teste", api_key=api_key)
    return montar_requisicao("Como cliente, quero pegar um livro emprestado.", config)


def test_monta_requisicao_sem_chave():
    url, cabecalhos, corpo = pedido()

    assert url == "https://exemplo:9001/api/generate"
    assert cabecalhos == {}
    assert corpo["model"] == "modelo-teste"
    assert "pegar um livro emprestado" in corpo["prompt"]


def test_monta_requisicao_com_chave():
    _, cabecalhos, _ = pedido(api_key="chave-secreta")

    assert cabecalhos == {"Authorization": "Bearer chave-secreta"}


def test_junta_os_pedacos_do_streaming(monkeypatch):
    linhas = [
        b'{"response": "Card 1\\n", "done": false}',
        b"",
        b'{"response": "T\xc3\xadtulo: A", "done": true}',
    ]
    simular_post(monkeypatch, retorno=resposta_falsa(linhas=linhas))

    texto = chamar_modelo(*pedido())

    assert texto == "Card 1\nTítulo: A"


def test_credencial_ausente(monkeypatch):
    simular_post(monkeypatch, retorno=resposta_falsa(status=401))

    with pytest.raises(CredencialAusente):
        chamar_modelo(*pedido(api_key=None))


def test_credencial_invalida_sem_expor_a_chave(monkeypatch):
    simular_post(monkeypatch, retorno=resposta_falsa(status=401))

    with pytest.raises(CredencialInvalida) as erro:
        chamar_modelo(*pedido(api_key="chave-secreta"))

    assert "chave-secreta" not in str(erro.value)


@pytest.mark.parametrize(
    "status, erro_esperado",
    [
        (403, CredencialAusente),
        (404, ConfiguracaoInvalida),
        (502, LLMIndisponivel),
        (503, LLMIndisponivel),
        (504, TempoEsgotado),
        (500, FalhaDeComunicacao),
    ],
)
def test_status_http_vira_erro_do_projeto(monkeypatch, status, erro_esperado):
    simular_post(monkeypatch, retorno=resposta_falsa(status=status))

    with pytest.raises(erro_esperado):
        chamar_modelo(*pedido())


def test_timeout(monkeypatch):
    simular_post(monkeypatch, erro=requests.exceptions.Timeout())

    with pytest.raises(TempoEsgotado):
        chamar_modelo(*pedido())


def test_falha_de_conexao(monkeypatch):
    simular_post(monkeypatch, erro=requests.exceptions.ConnectionError())

    with pytest.raises(FalhaDeComunicacao):
        chamar_modelo(*pedido())


def test_linha_que_nao_e_json(monkeypatch):
    simular_post(monkeypatch, retorno=resposta_falsa(linhas=[b"isto nao e json"]))

    with pytest.raises(RespostaInvalida):
        chamar_modelo(*pedido())


def test_ollama_informa_erro(monkeypatch):
    simular_post(monkeypatch, retorno=resposta_falsa(linhas=[b'{"error": "modelo sem memoria"}']))

    with pytest.raises(RespostaInvalida):
        chamar_modelo(*pedido())


def test_envia_parametros_de_geracao():
    config = Configuracao(
        base_url="https://exemplo:9001", modelo="modelo-teste", temperatura=0.7, max_tokens=500
    )

    _, _, corpo = montar_requisicao("Como cliente, quero pegar um livro emprestado.", config)

    assert corpo["options"] == {"temperature": 0.7, "num_predict": 500}


def test_usa_o_timeout_configurado(monkeypatch):
    post_falso = simular_post(
        monkeypatch, retorno=resposta_falsa(linhas=[b'{"response": "ok", "done": true}'])
    )

    chamar_modelo(*pedido(), timeout=30)

    assert post_falso.call_args.kwargs["timeout"] == 30