#!/usr/bin/env python3
import sys

from gerador_cards.config import carregar_configuracao
from gerador_cards.erros import EntradaVazia, ErroP0
from gerador_cards.llm_client import chamar_modelo, montar_requisicao
from gerador_cards.resposta import interpretar_resposta


def ler_user_story():
    print("Digite a User Story. Para terminar, aperte Ctrl+D numa linha vazia:\n")
    user_story = sys.stdin.read().strip()
    if not user_story:
        raise EntradaVazia("Nenhuma User Story foi informada.")
    return user_story


def mostrar_cards(cards):
    print(f"\n{len(cards)} card(s) gerado(s):\n")
    for numero, card in enumerate(cards, start=1):
        print(f"Card {numero}")
        print(f"  Título: {card.titulo}")
        print(f"  Descrição: {card.descricao}")
        print()


def main():
    try:
        config = carregar_configuracao()
        user_story = ler_user_story()
        url, cabecalhos, corpo = montar_requisicao(user_story, config)
        texto = chamar_modelo(url, cabecalhos, corpo, config.timeout)
        cards = interpretar_resposta(texto)
    except ErroP0 as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        sys.exit(1)

    mostrar_cards(cards)


if __name__ == "__main__":
    main()