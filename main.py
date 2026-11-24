#!/usr/bin/env python3
import sys

from gerador_cards.config import carregar_configuracao
from gerador_cards.erros import EntradaVazia, ErroP0
from gerador_cards.llm_client import chamar_modelo, montar_requisicao


def ler_user_story():
    print("Digite a User Story. Para terminar, aperte Ctrl+D numa linha vazia:\n")
    user_story = sys.stdin.read().strip()
    if not user_story:
        raise EntradaVazia("Nenhuma User Story foi informada.")
    return user_story


def main():
    try:
        config = carregar_configuracao()
        user_story = ler_user_story()
        url, cabecalhos, corpo = montar_requisicao(user_story, config)
        texto = chamar_modelo(url, cabecalhos, corpo)
    except ErroP0 as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        sys.exit(1)

    print(texto)


if __name__ == "__main__":
    main()