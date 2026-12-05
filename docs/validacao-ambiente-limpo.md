# Validação em ambiente limpo

- **Data:** 05/12/2026
- **Ambiente:** Ubuntu 26.04, Python 3.14.4, Docker 29.1.3
- **Versão validada:** branch `feat/nivel-avancado`, commit `ec603ee`
- **Método:** clonei o repositório do GitHub numa pasta nova (`~/validacao-p0`), fora da pasta de desenvolvimento, com um ambiente virtual novo, e segui apenas o README.

## Passos e resultados

| Passo do README | Resultado |
|---|---|
| Instalação (`venv` + `pip install -r requirements-dev.txt`) | OK: o repositório foi clonado e as dependências foram instaladas sem erro. |
| Testes (`python -m pytest -v`) | Todos os testes passaram, retornando 37 passed, como esperado. |
| Configuração (`.env` a partir do `.env.example`) | Definido corretamente seguindo o README.md |
| Execução local | Mensagem de falha de comunicação, como esperado, já que o endereço do LLM institucional só existe dentro da plataforma. |
| Imagem Docker (`docker build` + `docker save`) | O .tar foi gerado corretamente, e o enviei pelo portal da plataforma Devel |
| Plataforma: `correta.txt` | Logs corretos, o aviso do certificado (esperado, porque a verificação está desligada) e 4 cards gerados, que estão na seção "Exemplos de entrada e saída" do README. |
| Plataforma: `vazia.txt` | Logs corretos, e em seguida: "Erro: Nenhuma User Story foi informada." |
| Plataforma: `errado.txt` | Logs corretos, uma mensagem de warning, como previsto, porque o certificado SSL está desativado, e em seguida: "Erro: O texto informado não parece ser uma User Story. Descreva o que o usuário quer fazer no sistema e por quê." |

## Problemas encontrados e correções

1. **A seção "Na plataforma Devel" misturava passos do computador e do portal.** O `docker build` e o `docker save` rodam no computador, mas estavam sob o título da plataforma. **Correção:** separei "No seu computador" e "No portal da plataforma", com as variáveis listadas.
2. **Não ficava claro o que o `set -a; source .env; set +a` faz, nem como definir as variáveis sem o portal.** Os comandos não mostram nada, e parecia que não tinham funcionado. **Correção:** criei a subseção "Como definir as variáveis" (portal, `.env`, `export`), com o comando `env | grep LLM_` para conferir.
3. **Não havia como rodar sem acesso à plataforma, nem explicação sobre outros LLMs.** **Correção:** documentei o uso com um Ollama local e expliquei por que Gemini, Claude e OpenAI não funcionam só trocando as variáveis.
4. **Enviei por engano a imagem antiga para o portal.** O `.tar` gerado no clone tem o mesmo nome do `.tar` antigo da pasta de desenvolvimento (de 04/12, antes dos registros), e escolhi o arquivo errado no envio. Percebi porque os Logs não mostravam os registros descritos na seção "Registros (logs)" do README. **Correção:** apaguei o `.tar` antigo, enviei o gerado no clone e repeti as execuções na plataforma.