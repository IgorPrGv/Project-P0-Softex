# Ficha de Leitura com LLM (Projeto P0)

**Vídeo de demonstração:** [assistir no YouTube](LINK_DO_VIDEO)

Aplicação de terminal em Python que transforma o resumo (abstract) de um artigo científico em uma ficha de leitura padronizada, usando um LLM por API.

## Problema

Um estudante que faz revisão de literatura para o TCC precisa transformar o resumo de um artigo em uma ficha de leitura padronizada, porque hoje lê e anota cada artigo à mão e perde tempo comparando trabalhos.

**Usuário:** estudantes de graduação e pós-graduação fazendo revisão de literatura. O autor usa a ferramenta no próprio TCC.

**Por que um LLM:** cada autor escreve o resumo de um jeito. Não há marcadores fixos para "método" ou "resultado", que muitas vezes aparecem na mesma frase, e o resumo pode estar em inglês. Separar e reescrever essas partes em português exige interpretar o texto, o que regras fixas (palavras-chave, expressões regulares) não fazem de forma confiável.

## Como funciona

1. O programa lê o resumo pelo terminal e recusa texto vazio, curto demais (menos de 30 palavras) ou longo demais (mais de 600).
2. Carrega a configuração do `.env` e confere se chave, URL e modelo estão preenchidos.
3. Envia o resumo ao modelo com instruções e o formato esperado da ficha.
4. Confere a resposta: JSON válido, todos os campos preenchidos e tipo de estudo dentro da lista.
5. Exibe a ficha no terminal, ou uma mensagem de erro curta explicando o que fazer.

Campos da ficha:

| Campo | Conteúdo |
|---|---|
| Tipo de estudo | `empirico`, `proposta_de_metodo`, `revisao`, `teorico` ou `outro` |
| Problema | O que o trabalho tenta resolver |
| Método | Como o trabalho resolve |
| Dados | Base, amostra ou contexto usado |
| Resultados | Principais achados |
| Limitações | Limitações citadas pelos autores, ou "não informado" |

## Limites do projeto

- Uma execução trata um resumo e faz uma chamada ao modelo.
- A ficha usa só o que está no resumo. O programa não lê PDF nem o artigo completo, não compara artigos e não guarda histórico.
- A saída é sempre em português, mesmo quando o resumo está em inglês.

## Requisitos e versões

| Item | Versão | Para quê |
|---|---|---|
| Python | 3.12 (testado com 3.12.14; `.python-version` fixa a versão) | Linguagem |
| `openai` | 3.65.0 | SDK que chama o endpoint compatível com OpenAI |
| `python-dotenv` | 1.2.4 | Lê o arquivo `.env` |
| `pytest` | 9.2.0 | Testes automatizados |
| [uv](https://docs.astral.sh/uv/) | qualquer versão recente (recomendado; opcional) | Cria o ambiente e instala as dependências |

As versões estão fixadas em `requirements.txt`. Também é preciso uma chave de API do Gemini, gratuita: https://aistudio.google.com/apikey

## Instalação

Com uv:

```powershell
git clone https://github.com/IgorPrGv/Project-P0-Softex.git
cd Project-P0-Softex
uv venv
uv pip install -r requirements.txt
```

O `uv venv` cria o ambiente `.venv` com o Python 3.12 (baixa a versão se faltar). Os comandos abaixo usam `uv run`, que executa dentro desse ambiente sem precisar ativá-lo.

Sem uv (precisa do Python 3.12 já instalado):

```powershell
git clone https://github.com/IgorPrGv/Project-P0-Softex.git
cd Project-P0-Softex
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Nesse caso, troque `uv run python` por `python` e `uv run pytest` por `pytest` nos comandos abaixo. No Linux ou macOS, ative com `source .venv/bin/activate`.

## Configuração do acesso ao LLM

1. Copie o modelo de configuração:
   ```powershell
   Copy-Item .env.example .env
   ```
   (Linux/macOS: `cp .env.example .env`.)
2. Abra o `.env` e preencha `LLM_API_KEY` com a sua chave. O `.env` está no `.gitignore` e não vai para o repositório.
3. As outras variáveis já vêm preenchidas para o Gemini:

| Variável | Obrigatória | Padrão no `.env.example` | O que controla |
|---|---|---|---|
| `LLM_API_KEY` | Sim | (vazio) | Chave do provedor |
| `LLM_BASE_URL` | Sim | `https://generativelanguage.googleapis.com/v1beta/openai/` | Endpoint compatível com OpenAI |
| `LLM_MODEL` | Sim | `gemini-3.5-flash` | Modelo |
| `LLM_TIMEOUT` | Não | `60` | Segundos de espera pela resposta |
| `LLM_TEMPERATURE` | Não | `0` | Variação da resposta (0 a 2); 0 deixa a ficha mais estável |
| `LLM_MAX_TOKENS` | Não | `2000` | Limite de tokens da resposta, incluindo o raciocínio oculto |
| `LLM_REASONING_EFFORT` | Não | `low` | Quanto o modelo "pensa" antes de responder (`none`, `low`, `medium`, `high`); vazio = não enviar |
| `LOG_LEVEL` | Não | `INFO` | Detalhe dos registros em `logs/app.log` |

Por que `LLM_REASONING_EFFORT=low`: o Gemini 3.5 raciocina antes de responder, e esses tokens ocultos contam no `LLM_MAX_TOKENS`. Sem o ajuste, a ficha chegou a vir cortada (ver `RELATORIO_EXECUCAO.md`).

Para ver os modelos disponíveis para a sua chave:

```powershell
uv run python -c "from dotenv import load_dotenv; load_dotenv(); import os; from openai import OpenAI; c = OpenAI(api_key=os.environ['LLM_API_KEY'], base_url=os.environ['LLM_BASE_URL']); print('\n'.join(m.id for m in c.models.list()))"
```

Outro provedor compatível com a API da OpenAI (por exemplo, a LLM institucional do Devel) pode ser usado trocando `LLM_BASE_URL`, `LLM_MODEL` e `LLM_API_KEY` no `.env`, sem mudar o código. Se o provedor não aceitar `reasoning_effort`, deixe `LLM_REASONING_EFFORT` vazio.

## Execução

Colando o resumo:

```powershell
uv run python -m reading_card
```

Cole o resumo e pressione Enter numa linha vazia.

A partir de um arquivo (PowerShell 7):

```powershell
Get-Content examples\pt_review_ml_education.txt | uv run python -m reading_card
```

No Linux ou macOS: `uv run python -m reading_card < examples/pt_review_ml_education.txt`.

## Exemplo de entrada e saída

Entrada: `examples/pt_empirical_ambiguity_llms.txt` (resumo de Moraes et al., 2025, revista Texto Livre).

Saída (execução real em 2026-12-05):

```
FICHA DE LEITURA
Tipo de estudo : empirico
Problema       : A ambiguidade linguística em sistemas de processamento de linguagem natural (NLP), especificamente nos modelos ChatGPT (3.5) e Gemini.
Método         : Avaliação qualitativa e quantitativa da capacidade dos modelos em tipificar, explicar, desambiguar e gerar frases ambíguas nos níveis semântico, sintático e lexical.
Dados          : Um corpus desenvolvido com 120 frases ambíguas e não ambíguas em Português Brasileiro.
Resultados     : Os modelos apresentaram explicações frequentemente inconsistentes e equívocos nas respostas, atingindo uma acurácia máxima de apenas 49,58%.
Limitações     : não informado
```

Exemplo de falha (entrada curta):

```
> "texto curto" | uv run python -m reading_card
Erro: Texto curto demais (2 palavras). Um resumo tem pelo menos 30.
```

Os cinco resumos de exemplo estão em `examples/` (dois em inglês, do PLOS ONE, e três em português, da revista Texto Livre), com fonte, licença e tipo de estudo esperado em `examples/FONTES.md`.

## Estrutura do código

```
reading_card/
├── __main__.py        # permite `python -m reading_card`
├── cli.py             # captura e valida a entrada; exibe a ficha ou o erro
├── config.py          # lê e valida o .env
├── prompt.py          # monta as mensagens enviadas ao modelo
├── llm_client.py      # chama a API e converte erros do SDK em erros da aplicação
├── parser.py          # valida a resposta e cria a ficha
├── models.py          # ReadingCard e StudyType
├── errors.py          # erros da aplicação, com mensagem e código de saída
└── logging_setup.py   # registros em logs/app.log
tests/                 # testes com pytest, sem chamada real ao LLM
```

## Erros tratados

O programa não mostra traceback: imprime uma mensagem curta e termina com um código de saída.

| Situação | Mensagem (resumo) | Código |
|---|---|---|
| Entrada vazia, curta ou longa demais | Diz o número de palavras recebido e o limite | 1 |
| Variável do `.env` ausente ou inválida (incluindo chave ausente) | Indica a variável a corrigir | 2 |
| Modelo inexistente ou indisponível para a chave (404) | Pede para conferir `LLM_MODEL` | 2 |
| Chave inválida (401/403; no Gemini, 400) | Pede para conferir `LLM_API_KEY` | 3 |
| Sem conexão ou URL errada | Pede para conferir a internet e `LLM_BASE_URL` | 3 |
| Tempo esgotado | Sugere tentar de novo ou aumentar `LLM_TIMEOUT` | 3 |
| Limite de uso (429) ou provedor fora do ar (5xx) | Pede para tentar mais tarde | 3 |
| Resposta vazia, JSON inválido, campo faltando, tipo fora da lista ou resposta cortada | Diz o que veio errado | 4 |
| Erro inesperado (bug) | Aponta para `logs/app.log` | 1 |

## Registros (logs)

Cada execução acrescenta linhas em `logs/app.log` (fora do git): início e fim, tamanho da entrada, modelo e parâmetros usados, tempo da chamada, `finish_reason`, tokens gastos e tipo de erro. Os registros **não** guardam a chave, o texto do resumo nem a ficha gerada.

```
INFO reading_card.cli: input accepted: 996 characters, 142 words
INFO reading_card.llm_client: calling model=gemini-3.5-flash temperature=0.0 max_tokens=2000 reasoning_effort=low timeout=60.0s
INFO reading_card.llm_client: model replied in 1.9s finish_reason=stop prompt_tokens=372 completion_tokens=175 total_tokens=547
```

## Testes

### Testes automatizados (simulados, sem chamada real)

```powershell
uv run pytest
```

Os testes ficam em `tests/` e substituem o SDK por um cliente falso; não usam rede nem chave. Cobrem:

| Arquivo | O que testa |
|---|---|
| `test_input.py` | Validação da entrada (vazia, curta, longa, limites) |
| `test_config.py` | Carregamento do `.env`: valores padrão, credencial ausente, valores inválidos, chave fora do `repr` |
| `test_prompt.py` | Preparação da solicitação (mensagens, delimitadores, campos e tipos no prompt) |
| `test_parser.py` | Respostas simuladas: válida, vazia, cortada, JSON inválido, campo faltando, tipo fora da lista |
| `test_llm_client.py` | Parâmetros enviados ao modelo e erros simulados do SDK (timeout, conexão, 400, 401, 403, 404, 429, 503) |
| `test_cli.py` | Execução completa com modelo falso: sucesso, credencial inválida, entrada curta sem chamar o modelo, logs sem segredo nem conteúdo |

### Testes reais (com o Gemini)

Feitos à mão com a chave real e registrados no `RELATORIO_EXECUCAO.md`: os cinco exemplos de `examples/`, credencial ausente, credencial inválida, modelo inexistente, URL inexistente, tempo esgotado e limite de uso.

## Limitações conhecidas

- A ficha reflete só o resumo. Método e limitações costumam vir incompletos no resumo.
- O modelo pode errar ou resumir demais; a ficha é um ponto de partida para a leitura, não substitui o artigo.
- O tempo de resposta do Gemini varia muito: de 2 a quase 60 segundos para resumos parecidos. Se der tempo esgotado, rode de novo ou aumente `LLM_TIMEOUT`.
- O plano gratuito do Gemini permite **20 chamadas por dia por modelo** no `gemini-3.5-flash` (cota `GenerateRequestsPerDayPerProjectPerModel-FreeTier`, conferida em 2026-12-05). Ao passar disso, o programa mostra "Limite de uso do provedor atingido" (429). A cota é separada por modelo: troque `LLM_MODEL` para `gemini-3.5-flash-lite` no `.env` até a cota voltar. O `flash-lite` é mais rápido, mas em um teste preencheu "Limitações" com uma sugestão de pesquisa futura que o `flash` marcou como "não informado".
- O Gemini responde 400 (e não 401) para chave inválida, com corpo vazio; o programa trata qualquer 400 como chave inválida, porque a requisição é sempre a mesma.
- No Windows PowerShell 5.1, o envio por `Get-Content ... |` troca acentos por `?`, porque esse terminal envia texto em ASCII para outros programas. Use o PowerShell 7 ou cole o resumo.

## Relatório

Evolução por nível, decisões, testes, falhas e uso de IA: [`RELATORIO_EXECUCAO.md`](RELATORIO_EXECUCAO.md).

## Licença

MIT. Ver `LICENSE`.
