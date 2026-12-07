# Gerador de cards a partir de User Stories (TrendsAI P0)

**Vídeo de demonstração:** [YouTube (não listado)](https://www.youtube.com/watch?v=0m9NTCAnobc) · **Relatório:** [RELATORIO_EXECUCAO.md](RELATORIO_EXECUCAO.md)

Programa de terminal em Python que **recebe uma User Story**, envia para um **LLM** e mostra os **cards de tarefa** (título e descrição) para um quadro Kanban.

O LLM usado é o **Ollama institucional da Softex** (modelo `qwen3.5:9b-q4_K_M`). Ele só é acessível de dentro da rede interna da plataforma Devel. Por isso, o programa roda num container Docker enviado para a plataforma.

## Problema e motivação

Quem organiza o trabalho de um time (Product Owner, líder técnico) recebe pedidos escritos em linguagem natural, as User Stories, e precisa quebrá-los em tarefas menores para um quadro Kanban. Fazer isso à mão toma tempo e depende de experiência.

Foi pensando nisso, com base em experiências pessoais de confusão e perda de tempo com cards, que resolvi criar esta aplicação. Ela recebe a User Story e devolve uma sugestão de cards (título e descrição), usando apenas as informações do texto. O resultado esperado é um ponto de partida para o quadro, que o time revisa e ajusta.

**Por que um LLM:** entender texto livre e dividi-lo em tarefas com sentido não cabe em regras fixas (palavras-chave, regex). Um modelo de linguagem lida com textos escritos de formas diferentes e também reconhece quando a entrada não é uma User Story.

## Estrutura

```
main.py               Ponto de entrada: configura os logs, carrega a configuração, lê a entrada, mostra os cards ou a mensagem de erro
gerador_cards/
  config.py           Lê e valida as variáveis de ambiente (endereço, modelo, chave, parâmetros de geração)
  llm_client.py       Prepara o pedido e chama o LLM (streaming); converte erros técnicos em erros do projeto
  resposta.py         Transforma o texto do LLM numa lista de cards
  erros.py            Exceções do projeto, cada uma com uma mensagem para o usuário
tests/                Testes automatizados, sem chamada real ao LLM
exemplos_prompt/      Entradas de exemplo
docs/uso-de-ia.md     Registro do uso de IA no projeto
Dockerfile            Imagem usada na plataforma Devel
.env.example          Modelo das variáveis de ambiente, sem credenciais
requirements.txt      Dependências do programa
requirements-dev.txt  Dependências do programa + ferramentas de teste
```

## Requisitos e versões

| Item | Versão |
|---|---|
| Python | 3.14 (testado com 3.14.4 localmente e 3.14.10 na imagem `python:3.14-slim`) |
| `requests` | 2.34.2 (chamada HTTP ao LLM) |
| `pytest` | 9.2.0 (só para os testes) |
| Docker | Necessário para rodar com o LLM na plataforma Devel |

As versões exatas de todas as dependências estão fixadas em `requirements.txt` e `requirements-dev.txt`.

## Instalação

```bash
git clone https://github.com/leonardogabreu/trendsia-p0.git
cd trendsia-p0
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

`requirements.txt` tem as dependências do programa; `requirements-dev.txt` acrescenta o `pytest`, usado só nos testes.

## Configuração

O programa é configurado por variáveis de ambiente. O modelo está em `.env.example`.

| Variável | Obrigatória | Descrição |
|---|---|---|
| `LLM_BASE_URL` | Sim | Endereço do servidor Ollama. Na plataforma: `https://llm-internal.softex:9001` |
| `LLM_MODEL` | Sim | Nome do modelo. Na plataforma: `qwen3.5:9b-q4_K_M` |
| `LLM_API_KEY` | Não | Chave de acesso, enviada no cabeçalho `Authorization: Bearer`. O Ollama institucional não exige chave |
| `LLM_TEMPERATURA` | Não | De 0 a 2 (padrão `0.2`). Mais baixa deixa as respostas mais previsíveis |
| `LLM_MAX_TOKENS` | Não | Limite de tokens da resposta, de 1 a 8192 (padrão `1024`) |
| `LLM_TIMEOUT` | Não | Tempo máximo de espera pela resposta, em segundos, de 1 a 600 (padrão `180`) |
| `LOG_LEVEL` | Não | Nível dos registros: `DEBUG`, `INFO`, `WARNING` ou `ERROR` (padrão `INFO`) |
| `ARQUIVO_ENTRADA` | Não | Só no container: arquivo usado como entrada. Padrão: `exemplos_prompt/correta.txt` |

Os parâmetros de geração (`LLM_TEMPERATURA`, `LLM_MAX_TOKENS`) e o timeout podem ser alterados sem mexer no código. Um valor fora do formato ou do intervalo encerra o programa com uma mensagem explicando qual variável está errada.

### Como definir as variáveis

- **Na plataforma Devel:** na caixa "Variáveis de ambiente" do portal, uma por linha (`NOME=valor`).
- **No terminal, com o arquivo `.env`:** copie o modelo, ajuste os valores e carregue o arquivo no terminal:
  ```bash
  cp .env.example .env
  set -a; source .env; set +a
  ```
  O `source` executa as linhas do `.env` no terminal, criando as variáveis; o `set -a` faz com que elas sejam passadas para os programas iniciados ali (como o `python`). Os comandos não mostram nada quando dão certo. Para conferir, use `env | grep LLM_`. As variáveis valem só naquele terminal.
- **No terminal, uma por vez:** `export LLM_MODEL=qwen3.5:9b-q4_K_M` vale até fechar o terminal; `LLM_TIMEOUT=60 python main.py < exemplos_prompt/correta.txt` vale só para aquele comando.

O `.env` está no `.gitignore` e nunca deve ir para o repositório.

## Execução

Há três formas de rodar, dependendo de onde está o LLM.

### 1. Na plataforma Devel (LLM institucional)

O LLM institucional só é acessível de dentro da plataforma, por isso o programa vai para lá como uma imagem Docker.

**No seu computador**, gere a imagem e o arquivo para envio. O nome da imagem é o seu e-mail de cadastro na plataforma sem `@` e sem `.` (por exemplo, `fulano@gmail.com` vira `fulanogmailcom`):

```bash
docker build -t exemploemailgmailcom:latest .
docker save --output exemploemailgmailcom.tar exemploemailgmailcom:latest
```

**No portal da plataforma:**

1. Envie o arquivo `.tar` gerado.
2. Informe a porta `8080` (exigida pelo portal, mas não usada pelo programa).
3. Na caixa "Variáveis de ambiente", digite uma por linha:
   ```
   LLM_BASE_URL=https://llm-internal.softex:9001
   LLM_MODEL=qwen3.5:9b-q4_K_M
   ARQUIVO_ENTRADA=exemplos_prompt/correta.txt
   ```
4. Clique em Iniciar e veja o resultado em **Logs**. O container espera 150 segundos antes de rodar, porque o LLM leva de 1 a 2 minutos para ficar disponível depois que o container inicia.

Para testar outro exemplo, troque o `ARQUIVO_ENTRADA` (por exemplo, `exemplos_prompt/vazia.txt`).

### 2. No seu computador, com um Ollama próprio

Sem acesso à plataforma, é possível usar um servidor Ollama instalado no próprio computador ([ollama.com](https://ollama.com)). Depois de instalar, baixe um modelo e aponte as variáveis para o Ollama local, que escuta em `http://localhost:11434`:

```bash
ollama pull <modelo>
export LLM_BASE_URL=http://localhost:11434
export LLM_MODEL=<modelo>
python main.py < exemplos_prompt/correta.txt
```

O modelo ocupa alguns GB de memória. O projeto foi testado só com o `qwen3.5:9b-q4_K_M`, da plataforma; com outros modelos, a qualidade dos cards pode variar.

### 3. No seu computador, sem LLM

Sem nenhum LLM acessível, dá para rodar os testes (seção "Testes") e ver o tratamento de erros:

```bash
python main.py < exemplos_prompt/correta.txt
```

Com as variáveis do `.env.example`, o resultado esperado é `Erro: Não foi possível conectar ao servidor do LLM...`, porque o endereço institucional não existe fora da plataforma.

Também é possível digitar a User Story: rode `python main.py`, digite o texto e aperte Ctrl+D numa linha vazia.

### Outros provedores (Gemini, Claude, OpenAI)

Não são suportados. Cada provedor tem a própria API (endereço, formato do pedido e forma de enviar a chave), e o cliente deste projeto fala a API do Ollama. Trocar só o `LLM_BASE_URL` e o `LLM_MODEL` não funciona com eles.

## Exemplos de entrada e saída

Saídas reais, obtidas na plataforma Devel. As respostas do LLM podem variar entre execuções.

### User Story correta (`exemplos_prompt/correta.txt`)
```
2026-12-05 13:23:01,103 INFO gerador_cards.config: Configuração carregada: url=https://llm-internal.softex:9001, modelo=qwen3.5:9b-q4_K_M, temperatura=0.2, max_tokens=1024, timeout=180s, chave=não definida
Digite a User Story. Para terminar, aperte Ctrl+D numa linha vazia:

2026-12-05 13:23:01,103 INFO __main__: User Story recebida (393 caracteres)
2026-12-05 13:23:01,104 INFO gerador_cards.llm_client: Enviando pedido ao LLM: https://llm-internal.softex:9001/api/generate
2026-12-05 13:23:01,112 WARNING py.warnings: /usr/local/lib/python3.14/site-packages/urllib3/connectionpool.py:1129: InsecureRequestWarning: Unverified HTTPS request is being made to host 'llm-internal.softex'. Adding certificate verification is strongly advised. See: https://urllib3.readthedocs.io/en/latest/advanced-usage.html#tls-warnings
  warnings.warn(

2026-12-05 13:24:41,183 INFO gerador_cards.llm_client: LLM respondeu com status HTTP 200
2026-12-05 13:24:45,115 INFO gerador_cards.llm_client: Resposta recebida em 104.0 s (540 caracteres)
2026-12-05 13:24:45,115 INFO gerador_cards.resposta: 4 card(s) interpretado(s)

4 card(s) gerado(s):

Card 1
  Título: Registrar dados do cliente
  Descrição: Cada cliente deve registrar seus dados pessoais (CPF, nome completo, email, endereço) antes de realizar o empréstimo.

Card 2
  Título: Consultar volumes disponíveis
  Descrição: O sistema deve consultar o número de volumes não reservados no estoque.

Card 3
  Título: Realizar empréstimo
  Descrição: Caso haja cópias disponíveis, o sistema deve fazer o empréstimo.

Card 4
  Título: Armazenar registro do empréstimo
  Descrição: Cada empréstimo deve ser armazenado no banco de dados da biblioteca.

```

### Texto que não é User Story (`exemplos_prompt/errado.txt`)
```
2026-12-05 13:27:51,068 INFO gerador_cards.config: Configuração carregada: url=https://llm-internal.softex:9001, modelo=qwen3.5:9b-q4_K_M, temperatura=0.2, max_tokens=1024, timeout=180s, chave=não definida
Digite a User Story. Para terminar, aperte Ctrl+D numa linha vazia:

2026-12-05 13:27:51,068 INFO __main__: User Story recebida (962 caracteres)
2026-12-05 13:27:51,068 INFO gerador_cards.llm_client: Enviando pedido ao LLM: https://llm-internal.softex:9001/api/generate
2026-12-05 13:27:51,077 WARNING py.warnings: /usr/local/lib/python3.14/site-packages/urllib3/connectionpool.py:1129: InsecureRequestWarning: Unverified HTTPS request is being made to host 'llm-internal.softex'. Adding certificate verification is strongly advised. See: https://urllib3.readthedocs.io/en/latest/advanced-usage.html#tls-warnings
  warnings.warn(

2026-12-05 13:27:51,710 INFO gerador_cards.llm_client: LLM respondeu com status HTTP 200
2026-12-05 13:27:51,891 INFO gerador_cards.llm_client: Resposta recebida em 0.8 s (16 caracteres)
2026-12-05 13:27:51,892 ERROR __main__: Execução encerrada com erro: EntradaInvalida
Erro: O texto informado não parece ser uma User Story. Descreva o que o usuário quer fazer no sistema e por quê.
```

### User Story incompleta (`exemplos_prompt/incompleto.txt`)
```
2026-12-05 13:33:06,867 INFO gerador_cards.config: Configuração carregada: url=https://llm-internal.softex:9001, modelo=qwen3.5:9b-q4_K_M, temperatura=0.2, max_tokens=1024, timeout=180s, chave=não definida
Digite a User Story. Para terminar, aperte Ctrl+D numa linha vazia:

2026-12-05 13:33:06,867 INFO __main__: User Story recebida (97 caracteres)
2026-12-05 13:33:06,867 INFO gerador_cards.llm_client: Enviando pedido ao LLM: https://llm-internal.softex:9001/api/generate
2026-12-05 13:33:06,876 WARNING py.warnings: /usr/local/lib/python3.14/site-packages/urllib3/connectionpool.py:1129: InsecureRequestWarning: Unverified HTTPS request is being made to host 'llm-internal.softex'. Adding certificate verification is strongly advised. See: https://urllib3.readthedocs.io/en/latest/advanced-usage.html#tls-warnings
  warnings.warn(

2026-12-05 13:33:10,066 INFO gerador_cards.llm_client: LLM respondeu com status HTTP 200
2026-12-05 13:33:10,242 INFO gerador_cards.llm_client: Resposta recebida em 3.4 s (16 caracteres)
2026-12-05 13:33:10,243 ERROR __main__: Execução encerrada com erro: EntradaInvalida
Erro: O texto informado não parece ser uma User Story. Descreva o que o usuário quer fazer no sistema e por quê.
```

### Entrada vazia (`exemplos_prompt/vazia.txt`)
```
2026-12-05 13:39:49,306 INFO gerador_cards.config: Configuração carregada: url=https://llm-internal.softex:9001, modelo=qwen3.5:9b-q4_K_M, temperatura=0.2, max_tokens=1024, timeout=180s, chave=não definida
Digite a User Story. Para terminar, aperte Ctrl+D numa linha vazia:

2026-12-05 13:39:49,306 ERROR __main__: Execução encerrada com erro: EntradaVazia
Erro: Nenhuma User Story foi informada.
```

## Tratamento de erros

Toda situação prevista termina com uma mensagem `Erro: ...` e código de saída 1, sem traceback.

| Situação | Como é detectada |
|---|---|
| Entrada vazia | Texto vazio depois de tirar os espaços |
| Configuração ausente ou inválida | `LLM_BASE_URL` ou `LLM_MODEL` ausente, URL sem `http(s)://`, parâmetro numérico inválido, ou HTTP 404 |
| Credencial ausente | HTTP 401/403 sem `LLM_API_KEY` definida |
| Credencial inválida | HTTP 401/403 com `LLM_API_KEY` definida (a chave nunca aparece na mensagem) |
| LLM indisponível | HTTP 502/503 |
| Timeout | Sem resposta em `LLM_TIMEOUT` segundos (padrão 180), ou HTTP 504 |
| Falha de comunicação | Erro de conexão ou outro erro HTTP |
| Resposta vazia ou em formato inesperado | Texto vazio, JSON inválido, erro informado pelo Ollama, ou nenhum card encontrado |
| Entrada que não é User Story | O LLM responde com o marcador `NAO_E_USER_STORY` |

## Registros (logs)

Durante a execução, o programa registra o que está fazendo na saída de erro (`stderr`), separada dos cards (`stdout`). Na plataforma, os registros aparecem em **Logs**.

Exemplo:

```
2026-12-05 08:09:04,926 INFO gerador_cards.config: Configuração carregada: url=https://llm-internal.softex:9001, modelo=qwen3.5:9b-q4_K_M, temperatura=0.2, max_tokens=1024, timeout=180s, chave=não definida
2026-12-05 08:09:04,927 INFO __main__: User Story recebida (393 caracteres)
2026-12-05 08:09:04,927 INFO gerador_cards.llm_client: Enviando pedido ao LLM: https://llm-internal.softex:9001/api/generate
```

| É registrado | Nunca é registrado |
|---|---|
| Endereço, modelo e parâmetros | A chave (aparece só "definida" ou "não definida") |
| Tamanho da User Story | O texto da User Story, que pode ter dados pessoais |
| Status HTTP, tempo e tamanho da resposta | O texto da resposta |
| Quantidade de cards e tipo do erro | — |

O teste `tests/test_logs.py` roda uma execução completa simulada, com uma chave e um CPF na entrada, e confere que nenhum dos dois aparece nos registros.

## Testes

```bash
python -m pytest -v
```

**Testes simulados (automatizados, pasta `tests/`, 37 testes):** nenhum faz chamada real ao LLM. Quando o teste precisa de uma resposta do servidor, o `requests.post` é trocado por um objeto falso (`unittest.mock.Mock`).

| Arquivo | O que verifica |
|---|---|
| `test_config.py` | Carregamento e validação das variáveis, valores padrão, e que a chave não aparece ao imprimir a configuração |
| `test_main.py` | Leitura da entrada e bloqueio de entrada vazia |
| `test_llm_client.py` | Preparação do pedido (corpo, parâmetros, cabeçalho da chave) e conversão de cada falha simulada (401/403, 404, 5xx, timeout, conexão, resposta inválida) no erro do projeto |
| `test_resposta.py` | Interpretação dos cards, resposta vazia, fora do formato e texto que não é User Story |
| `test_logs.py` | Execução completa simulada, sem vazar chave nem dados pessoais nos registros |

Credencial ausente e credencial inválida são demonstradas **só** por testes simulados, porque o Ollama institucional não exige autenticação.

**Testes reais (manuais, na plataforma Devel):** as execuções da seção "Exemplos de entrada e saída", com o LLM de verdade.

## Evidências de validação

| Cenário | Onde é demonstrado |
|---|---|
| Entrada válida | Exemplo real com `correta.txt`; `test_logs.py` (simulado) |
| Entrada vazia | Exemplo real com `vazia.txt`; `test_main.py` |
| Credencial ausente | `test_llm_client.py::test_credencial_ausente` |
| Credencial inválida | `test_llm_client.py::test_credencial_invalida_sem_expor_a_chave` |
| Falha de comunicação | `test_llm_client.py::test_falha_de_conexao` e testes de status HTTP |
| Teste sem chamada real | Todos os testes da pasta `tests/` |
| Ambiente limpo | [docs/validacao-ambiente-limpo.md](docs/validacao-ambiente-limpo.md) |
| Proteção de segredo | `.env` no `.gitignore` e nunca versionado; a chave não aparece em mensagens nem registros |

## Limitações conhecidas

- O certificado HTTPS do servidor é autoassinado, e a verificação está desligada (`verify=False`). É temporário e inseguro; o aviso `InsecureRequestWarning` aparece nos registros por isso.
- A espera pelo LLM é um `sleep 150` fixo no `CMD`, em vez de uma verificação de disponibilidade.
- As respostas do LLM podem variar entre execuções, e às vezes há cards parecidos entre si.
- Textos vagos demais (como `incompleto.txt`) são tratados como "não é User Story", em vez de gerar uma orientação específica.
- Só funciona com servidores que oferecem a API do Ollama (veja "Outros provedores").

## Uso de IA

Veja [docs/uso-de-ia.md](docs/uso-de-ia.md).