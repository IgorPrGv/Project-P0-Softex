# Relatório de execução — P0: Ficha de Leitura com LLM

**Problema:** um estudante que faz revisão de literatura para o TCC precisa transformar o resumo de um artigo em uma ficha de leitura padronizada, porque hoje lê e anota cada artigo à mão e perde tempo comparando trabalhos.

**Provedor e modelo:** Gemini (Google AI Studio, plano gratuito) pelo endpoint compatível com OpenAI, modelo `gemini-3.5-flash`. Python 3.12.14, `openai` 3.65.0.

## Evolução por nível

| Nível | Tag | O que foi feito |
|---|---|---|
| Básico | `p0-basico` | Um arquivo (`reading_card.py`): lê o resumo do terminal, chama o modelo com `temperature=0` e resposta em JSON e imprime a ficha. Chave, URL e modelo no `.env`; `.gitignore`, `.env.example`, `requirements.txt` com versões fixas; dois resumos de exemplo do PLOS ONE. |
| Intermediário | `p0-intermediario` | O script vira o pacote `reading_card/`, com um módulo por responsabilidade (entrada, configuração, prompt, chamada, resposta, apresentação). Validação da entrada (vazia, menos de 30 ou mais de 600 palavras), da configuração e da resposta (vazia, cortada, JSON inválido, campo faltando, tipo de estudo fora da lista). Cada erro do SDK vira uma mensagem curta com código de saída, sem traceback. Três resumos em português da revista Texto Livre. |
| Avançado | `p0-avancado` | Temperatura, limite de tokens, timeout, esforço de raciocínio e nível de log configuráveis pelo `.env`. Registros em `logs/app.log` sem chave, resumo ou resposta. 57 testes com pytest, sem rede. Versões documentadas no README. Validação em ambiente limpo. |

## Decisões principais

| Decisão | Alternativa considerada | Justificativa |
|---|---|---|
| SDK `openai` apontando para o endpoint compatível do Gemini | SDK próprio do Google (`google-genai`) | O mesmo código serve para o Gemini e para a LLM institucional do Devel; trocar de provedor é só mudar `LLM_BASE_URL`, `LLM_MODEL` e `LLM_API_KEY`. |
| Pedir JSON (`response_format=json_object`) e validar cada campo no `parser.py` | Schema estrito (`json_schema`) | O modo JSON garante o formato, não o conteúdo; há relatos de suporte inconsistente a schema estrito na camada compatível do Gemini. A validação própria pegou a falha de resposta cortada (ver abaixo). |
| `max_retries=0` no cliente | Deixar o SDK repetir a chamada sozinho (padrão: 2 vezes) | A falha aparece na hora, com mensagem clara, e o comportamento fica testável; repetir em silêncio gastaria a cota diária de 20 chamadas. |
| `LLM_REASONING_EFFORT=low` no `.env.example` | Só aumentar `max_tokens` | Extrair campos de um resumo não precisa de raciocínio longo; `low` zerou os tokens ocultos e baixou o tempo de resposta. |
| Pacote na raiz (`reading_card/`) com `requirements.txt` | Layout `src/` com `pyproject.toml` | Quem avalia roda com dois comandos de instalação e `python -m reading_card`, sem passo de instalação do pacote. |

## Testes e resultados

**Reais:** com a chave real do Gemini, em 2026-12-05. **Simulados:** com pytest e cliente falso no lugar do SDK, sem rede (`uv run pytest`: 57 testes, todos passando).

| Teste | Entrada ou situação | Resultado esperado | Resultado obtido | Tipo |
|---|---|---|---|---|
| T01 | Resumo em inglês, estudo empírico (PLOS ONE) | Ficha em português, `empirico`, números preservados | Ok: `empirico`, R² = 0,10 e 374 pacientes mantidos | Real |
| T02 | Resumo em inglês, revisão (PLOS ONE) | `revisao`; "Dados: não informado" | Ok | Real |
| T03 | 3 resumos em português (Texto Livre) | `empirico`, `revisao`, `proposta_de_metodo`; "Limitações: não informado" | Ok nos 3 com `gemini-3.5-flash` | Real |
| T04 | Entrada com 2 palavras | Recusa antes de chamar o modelo; código 1 | "Texto curto demais (2 palavras)..."; código 1 | Real e simulado |
| T05 | `LLM_API_KEY` vazia (credencial ausente) | Mensagem pedindo a chave; código 2 | "LLM_API_KEY não foi definida..."; código 2 | Real e simulado |
| T06 | Chave inválida (credencial inválida) | Mensagem sobre a chave, sem traceback e sem mostrar a chave; código 3 | Gemini respondeu 400 (não 401); "O provedor recusou a requisição (400)..."; código 3 | Real e simulado |
| T07 | `LLM_MODEL=gemini-2.5-flash` (bloqueado para chaves novas) | Mensagem sobre o modelo; código 2 | "Modelo ... não encontrado ou indisponível..."; código 2 | Real e simulado |
| T08 | `LLM_BASE_URL` inexistente | Falha de comunicação; código 3 | "Não foi possível conectar..."; código 3 | Real e simulado |
| T09 | `LLM_TIMEOUT=0.5` | Tempo esgotado; código 3 | "O modelo não respondeu em 0.5 segundos..."; código 3 | Real e simulado |
| T10 | Mais de 20 chamadas no dia | Limite de uso; código 3 | "Limite de uso do provedor atingido..."; código 3 | Real e simulado |
| T11 | Resposta cortada, vazia, JSON inválido, campo faltando, tipo fora da lista | Erro de resposta; código 4 | Ok em todos | Simulado |
| T12 | Execução completa com modelo falso | Log sem chave, resumo ou resposta | Ok | Simulado |
| T13 | Ambiente limpo: cópia do repositório, `uv venv` + `uv pip install`, `.env` novo | Instala, testes passam, ficha gerada | Ok (também pelo caminho `python -m venv` + `pip`) | Real |

## Falhas e limitações

**1. Acentos trocados por `?` (Básico).** Ao enviar um resumo por `Get-Content arquivo | python ...`, o texto chegava com `?` no lugar dos acentos. Identifiquei comparando a ficha com o resumo original. O Python lia a entrada na codificação do Windows (cp1252), e o Windows PowerShell 5.1 manda texto em ASCII para outros programas. Tratamento: a entrada e a saída passaram a usar UTF-8; no PowerShell 7 funciona. **Permanece** no PowerShell 5.1, porque a perda acontece antes de o texto chegar ao programa; está nas limitações do README.

**2. Modelo indisponível, erro 404 (Básico).** O primeiro teste real terminou com um traceback longo de `NotFoundError`. A mensagem do Google dizia que o `gemini-2.5-flash` não está mais disponível para usuários novos, embora apareça na lista de modelos da chave. Tratamento: troca para `gemini-3.5-flash` e, no Intermediário, o 404 passou a gerar uma mensagem curta pedindo para conferir `LLM_MODEL`.

**3. Ficha cortada pelo raciocínio oculto (Intermediário).** Com `max_tokens=800`, 4 dos 5 exemplos terminaram com "A resposta do modelo foi cortada", e o 5º passou de 60 segundos. Identificado pela validação de `finish_reason` no `parser.py`. Medindo os tokens: `completion_tokens=31`, mas cerca de 765 tokens consumidos sem aparecer na resposta. O `gemini-3.5-flash` "pensa" antes de responder, e esse raciocínio conta no limite. Tratamento: `LLM_REASONING_EFFORT=low` (zero tokens ocultos e resposta em 2 a 5 segundos) e limite padrão de 2000 tokens.

**4. Cota diária de 20 chamadas (Avançado).** Durante a validação em ambiente limpo, toda chamada passou a devolver 429. O detalhe do erro mostrou a cota `GenerateRequestsPerDayPerProjectPerModel-FreeTier` com valor 20 e espera de cerca de 15,7 horas. O programa já tratava o 429 com mensagem clara. **Permanece**, porque é regra do plano gratuito. A cota é separada por modelo, então trocar `LLM_MODEL` para `gemini-3.5-flash-lite` contorna o limite sem mudar o código. Nesse modelo, um resumo sem limitações explícitas recebeu uma frase sobre pesquisas futuras no campo "Limitações", o que o `flash` não fez.

**Outras limitações:** a ficha só reflete o resumo; o tempo de resposta do Gemini varia de 2 a quase 60 segundos; o Gemini responde 400 com corpo vazio para chave inválida, então o programa trata qualquer 400 como chave inválida.

## Uso de IA no desenvolvimento

| Ferramenta | Tarefa delegada | Resultado aproveitado | Correções ou alterações feitas por mim | Forma de verificação |
|---|---|---|---|---|
| Claude Code (Claude Opus 5.5) | Ler o enunciado e os fóruns; propor e comparar ideias de problema | Critérios para escolher o problema; escolha da ficha de leitura | Rejeitei a primeira ideia (reclamações de banco) por não ser uma necessidade minha e escolhi um problema do meu TCC | Comparei com os critérios do enunciado |
| Claude Code | Rascunhar requisitos, campos da ficha e arquitetura | Campos, módulos, mapa de erros | Pedi fontes para as práticas de engenharia; troquei o fluxo de branches para `develop` + `main`; pedi nomes em inglês e uso do uv; vetei artigos do arXiv como exemplos (não revisados por pares) | Revisão dos documentos; fontes consultadas |
| Claude Code | Escrever o código do Básico e do Intermediário | `reading_card.py`, depois o pacote `reading_card/` | Revisei o código e fiz os commits e PRs | Testes reais com a minha chave; testes simulados |
| Claude Code | Diagnosticar o 404 e a ficha cortada | Troca de modelo; `LLM_REASONING_EFFORT` | — | Chamadas mínimas e medição de tokens antes e depois |
| Claude Code | Avançado: configuração, logs, testes pytest, validação em ambiente limpo, rascunho deste relatório | 57 testes; logs sem dados sensíveis | Revisei e reescrevi a reflexão final | `uv run pytest`; execução em cópia limpa do repositório |

## Reflexão final

> **[RASCUNHO — reescrever com as suas palavras]**

- **Principal aprendizado:** o modelo devolver "um JSON" não quer dizer que a resposta esteja certa. Duas das falhas reais (ficha cortada e 400 para chave inválida) só apareceram com chamadas reais, e só ficaram claras porque cada etapa validava o que recebia.
- **Competência mais desenvolvida:** C03, tratar falhas sem expor informação sensível: cada erro do provedor virou uma mensagem que diz o que fazer, e os logs guardam só o necessário.
- **O que ainda precisa melhorar:** avaliar a qualidade da ficha de forma sistemática (hoje confiro à mão, em cinco exemplos) e reduzir a dependência da cota gratuita.
