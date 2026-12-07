# Relatório de execução: P0 TrendsAI

Neste projeto, desenvolvi uma aplicação de terminal em Python que recebe uma User Story, envia ao LLM institucional (Ollama, modelo `qwen3.5:9b-q4_K_M`) e apresenta os cards de tarefa (título e descrição) para um quadro Kanban.

## Evolução por nível

**Básico** (tag `p0-basico`): leitura da User Story pelo terminal (várias linhas), chamada ao Ollama institucional e exibição do texto gerado. Como o LLM só é acessível dentro da plataforma Devel, a aplicação passou a rodar como uma imagem Docker. Nessa etapa resolvi três falhas reais da plataforma (fiz o servidor passar a usar certificado autoassinado, erro porque o LLM ainda estava iniciando quando mandava requisição, e timeout vindo do proxy).

**Intermediário** (tag `p0-intermediario`): código separado por responsabilidade no pacote `gerador_cards/` (configuração, preparação e chamada ao LLM, interpretação da resposta, exceções). Os erros previsíveis viraram mensagens claras, sem traceback. A resposta passou a ser interpretada em cards, com detecção de resposta vazia, fora do formato, e de texto que não é User Story. Também entraram os testes simulados com `pytest` e o README.

**Avançado** (tag `p0-avancado`): parâmetros de geração (temperatura, limite de tokens, timeout) configuráveis por variáveis de ambiente, registros da execução sem dados sensíveis, versões documentadas, 37 testes sem chamada real ao LLM e validação em ambiente limpo.

## Decisões principais

| Decisão | Alternativa considerada | Justificativa |
|---|---|---|
| Usar o LLM institucional (Ollama) rodando a aplicação em Docker na plataforma Devel | API de um provedor externo (Gemini, OpenAI) | Sem custo e sem chave para gerenciar. O ponto negativo é que o LLM só é acessível dentro da plataforma, o que engessa um pouco os testes, já que a plataforma é um pouco mais demorada |
| Receber a resposta em streaming | Uma única resposta ao final (`"stream": false`) | O proxy da plataforma encerra conexões sem resposta após cerca de 30 s (erro 504). Com streaming, os pedaços chegam continuamente e a geração de quase 2 minutos termina |
| Pedir ao LLM um formato de texto com marcadores (`Título:` / `Descrição:`) e interpretá-lo localmente | Pedir JSON com esquema (parâmetro `format` do Ollama) | Formato simples de ler e de testar; o interpretador tolera variações como Markdown em negrito. Se não houver cards, o programa avisa em vez de exibir algo quebrado |
| Exceções próprias do projeto, capturadas num único `try/except` no `main.py` | Tratar e imprimir erros dentro de cada função | Cada falha técnica (status HTTP, timeout, conexão) vira um erro com mensagem para o usuário; o fluxo fica legível e cada caso pode ser testado isoladamente |
| Configuração por variáveis de ambiente | Valores fixos no código ou arquivo de configuração versionado | A mesma imagem roda em ambientes diferentes, a configuração muda pelo portal sem mexer no código e chaves nunca vão para o Git |

## Testes e resultados

| Teste | Entrada ou situação | Resultado esperado | Resultado obtido |
|---|---|---|---|
| Real: entrada válida | `correta.txt` na plataforma | Cards gerados | 4 cards coerentes com a User Story, em 104 s |
| Real: texto que não é User Story | `errado.txt` (uma receita de bolo) | Mensagem de entrada inválida | "O texto informado não parece ser uma User Story..." |
| Real: User Story vaga | `incompleto.txt` | Cards ou orientação | Tratada como "não é User Story" (ver Falhas e limitações para entender melhor) |
| Real: entrada vazia | `vazia.txt` | Envio impedido, com orientação | "Nenhuma User Story foi informada.", sem chamar o LLM |
| Real: falha de comunicação | Execução local, fora da plataforma | Mensagem compreensível | "Não foi possível conectar ao servidor do LLM..." |
| Simulado: credencial ausente | Servidor falso responde 401, sem chave | `CredencialAusente` | Passou |
| Simulado: credencial inválida | Servidor falso responde 401, com chave | `CredencialInvalida`, sem a chave na mensagem | Passou |
| Simulado: LLM indisponível e timeout | Status 502/503/504 e exceção de timeout | Erro correspondente | Passou |
| Simulado: resposta inválida | Linha que não é JSON, `{"error": ...}`, texto sem cards | `RespostaInvalida` | Passou |
| Simulado: configuração inválida | Variável ausente, URL sem `http`, temperatura `"quente"` | `ConfiguracaoInvalida` | Passou |
| Simulado: execução completa sem vazamento | `main()` com chave e CPF na entrada | Cards na tela; chave e CPF fora dos registros | Passou |

Os 37 testes simulados rodam com `python -m pytest -v`, sem chamada real ao LLM.

## Falhas e limitações

**1. Certificado autoassinado (permanece).** Na primeira execução na plataforma, o programa parou com `SSLCertVerificationError`. Identifiquei lendo o traceback nos Logs: o servidor do LLM usa um certificado que o Python não reconhece. Desliguei a verificação (`verify=False`) para continuar. Permanece porque instalar o certificado do servidor na imagem exigiria obtê-lo de dentro da rede da plataforma, e priorizei as exigências dos níveis no prazo disponível. O risco está documentado no README.

**2. LLM ainda iniciando (contornado).** A segunda execução falhou com `502 Bad Gateway` em 4 segundos. Pelos horários dos Logs, vi que o LLM só liga quando o container inicia e leva de 1 a 2 minutos. Contornei com uma espera fixa de 150 s no `CMD` do Dockerfile. Permanece como espera fixa, em vez de uma verificação de disponibilidade.

**3. Timeout do proxy (corrigido).** A terceira execução falhou com `504 Gateway Timeout` após cerca de 32 s, embora meu timeout fosse de 180 s. Os horários mostraram que o limite era do proxy. Corrigi usando streaming.

**4. Imagem errada na validação (corrigido).** Na validação em ambiente limpo, enviei por engano o `.tar` antigo, que tinha o mesmo nome. Percebi porque os Logs não mostravam os registros novos. Apaguei o arquivo antigo e repeti as execuções (detalhes em `docs/validacao-ambiente-limpo.md`).

**5. Textos vagos (permanece).** Uma User Story vaga como "quero que o sistema seja rápido" é tratada como "não é User Story", em vez de receber uma orientação específica. Permanece por ser uma decisão do modelo a partir do prompt; melhorá-la exigiria uma categoria a mais de resposta.

## Uso de IA no desenvolvimento

Usei o **Claude (navegador)** no planejamento inicial e o **Claude Code** como tutor no restante do projeto. O registro completo, por iteração, com data, está em [docs/uso-de-ia.md](docs/uso-de-ia.md).

| Tarefa delegada | Resultado aproveitado | Correções ou alterações minhas | Verificação |
|---|---|---|---|
| Diagnosticar os erros da plataforma (SSL, 502, 504) | Leitura dos Logs e soluções: `verify=False` temporário, espera no `CMD`, streaming | Apliquei e testei uma de cada vez na plataforma | Nova execução após cada correção |
| Explicar Docker, HTTP, variáveis de ambiente e testes em Python | Entendimento para montar o Dockerfile e os testes | Pedi explicações mais diretas quando as dicas ficaram vagas | Execuções locais e na plataforma |
| Mostrar o código da organização em pacote, do tratamento de erros e da interpretação dos cards | Estrutura final do `gerador_cards/` | Digitei o código; um trecho mal explicado gerou um prompt duplicado, que identifiquei e removi | Testes manuais e depois automatizados |
| Escrever os testes simulados | 37 testes com `Mock` e `monkeypatch` | Um arquivo foi salvo com nome errado (`tests_main.py`); percebi pelo número de testes e corrigi | `python -m pytest -v` |
| Rascunhar README, relatório e roteiro do vídeo | Estrutura dos documentos | Reescrevi a motivação com a minha experiência e reorganizei a execução após a validação | Validação seguindo só o README, num clone novo |

## Reflexão final

**Principal aprendizado:** Antes do projeto, nunca tinha programado em Python, nem feito uma integração com uma LLM real em um projeto. Também nunca havia usado Docker. Por isso, fazê-lo foi uma grande oportunidade de aprender a realmente programar em Python, como usar Docker e uma fazer imagem, testes automatizados com pytest, integração via rede com um LLM, e diversas outras competências, que nunca tinha tido contato. Acredito que mexer com uma nova stack (já que eu venho do desenvolvimento de jogos) foi essencial para despertar o meu interesse em estudar diversas outras áreas da computação, que hoje em dia me interesso cada vez mais.

**Competência mais desenvolvida:** Desenvolvimento em Python de uma aplicação e uso de Docker foram as competências mais desenvolvidas nesse projeto. Também aprendi significativamente sobre redes e seus protocolos, códigos de retorno, e integração de sistemas.

**Aspecto que ainda precisa ser aprimorado:** Ainda sou muito iniciante em Python, e, por isso, não fui capaz de escrever todo o código sozinho durante o projeto, e precisei de bastante ajuda para conseguir entregar dentro do prazo. Logo, acredito que ter mais experiência com as ferramentas que utilizei (já que meu primeiro contato com elas foi aqui) é algo que preciso, e vou, aprimorar com o tempo.