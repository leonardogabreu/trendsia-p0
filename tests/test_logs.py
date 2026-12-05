"""Os registros (logs) ajudam a entender a execução, mas nunca mostram a chave nem o texto da User Story."""
import io
import logging
from unittest.mock import Mock

import requests

from main import main

USER_STORY = "Sou cliente, meu CPF é 123.456.789-00 e quero pegar um livro emprestado."


def test_execucao_completa_simulada_sem_vazar_dados(monkeypatch, caplog, capsys):
    monkeypatch.setenv("LLM_BASE_URL", "https://exemplo:9001")
    monkeypatch.setenv("LLM_MODEL", "modelo-teste")
    monkeypatch.setenv("LLM_API_KEY", "chave-secreta")
    monkeypatch.setattr("sys.stdin", io.StringIO(USER_STORY))

    resposta = Mock(status_code=200)
    resposta.iter_lines.return_value = [
        '{"response": "Título: Empréstimo\\nDescrição: Registrar o empréstimo.", "done": true}'.encode()
    ]
    monkeypatch.setattr(requests, "post", Mock(return_value=resposta))
    caplog.set_level(logging.INFO)

    main()

    assert "Card 1" in capsys.readouterr().out
    assert "Configuração carregada" in caplog.text
    assert "chave=definida" in caplog.text
    assert "1 card(s) interpretado(s)" in caplog.text
    assert "chave-secreta" not in caplog.text
    assert "123.456.789-00" not in caplog.text