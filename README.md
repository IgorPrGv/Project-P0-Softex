# Ficha de Leitura com LLM (Projeto P0)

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

A ficha usa só o que está no resumo. O programa não lê PDF nem o artigo completo.

## Requisitos

- Python 3.12 (o arquivo `.python-version` fixa a versão)
- [uv](https://docs.astral.sh/uv/) para criar o ambiente e instalar as dependências (recomendado), ou `pip`
- Uma chave de API do Gemini (gratuita): https://aistudio.google.com/apikey

## Instalação

Com uv:

```powershell
git clone https://github.com/IgorPrGv/Project-P0-Softex.git
cd Project-P0-Softex
uv venv
uv pip install -r requirements.txt
```

O `uv venv` cria o ambiente `.venv` com o Python 3.12 (baixa a versão se faltar). Os comandos abaixo usam `uv run`, que executa dentro desse ambiente sem precisar ativá-lo.

Sem uv:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Nesse caso, troque `uv run python` por `python` nos comandos abaixo. No Linux ou macOS, ative com `source .venv/bin/activate`.

## Configuração

1. Copie o modelo de configuração:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Abra o `.env` e preencha `LLM_API_KEY` com a sua chave. Duas variáveis são opcionais: `LLM_TIMEOUT` (segundos de espera, padrão 60) e `LLM_REASONING_EFFORT` (`none`, `low`, `medium` ou `high`). O Gemini 3.5 "pensa" antes de responder, e esses tokens ocultos contam no limite da resposta; com `low`, a ficha sai mais rápido e não é cortada. Deixe vazio se o provedor não aceitar o parâmetro. O `.env` está no `.gitignore` e não vai para o repositório.
3. `LLM_BASE_URL` e `LLM_MODEL` já vêm configurados para o Gemini. Para ver os modelos disponíveis para a sua chave:
   ```powershell
   uv run python -c "from dotenv import load_dotenv; load_dotenv(); import os; from openai import OpenAI; c = OpenAI(api_key=os.environ['LLM_API_KEY'], base_url=os.environ['LLM_BASE_URL']); print('\n'.join(m.id for m in c.models.list()))"
   ```

Outro provedor compatível com a API da OpenAI (por exemplo, a LLM institucional do Devel) pode ser usado trocando `LLM_BASE_URL`, `LLM_MODEL` e `LLM_API_KEY`, sem mudar o código.

## Execução

Colando o resumo:

```powershell
uv run python -m reading_card
```

Cole o resumo e pressione Enter numa linha vazia.

A partir de um arquivo (PowerShell 7):

```powershell
Get-Content examples\en_empirical_weight_gain_kidney_transplant.txt | uv run python -m reading_card
```

No Linux ou macOS: `uv run python -m reading_card < examples/en_empirical_weight_gain_kidney_transplant.txt`.

## Estrutura do código

```
reading_card/
├── __main__.py     # permite `python -m reading_card`
├── cli.py          # captura e valida a entrada; exibe a ficha ou o erro
├── config.py       # lê e valida o .env
├── prompt.py       # monta as mensagens enviadas ao modelo
├── llm_client.py   # chama a API e converte erros do SDK em erros da aplicação
├── parser.py       # valida a resposta e cria a ficha
├── models.py       # ReadingCard e StudyType
└── errors.py       # erros da aplicação, com mensagem e código de saída
```

## Erros tratados

O programa não mostra traceback: imprime uma mensagem curta e termina com um código de saída.

| Situação | Mensagem (resumo) | Código |
|---|---|---|
| Entrada vazia, curta ou longa demais | Diz o número de palavras recebido e o limite | 1 |
| `LLM_API_KEY`, `LLM_BASE_URL` ou `LLM_MODEL` ausente ou inválido | Indica a variável a corrigir no `.env` | 2 |
| Modelo inexistente ou indisponível para a chave (404) | Pede para conferir `LLM_MODEL` | 2 |
| Chave recusada (401/403; no Gemini, 400) | Pede para conferir `LLM_API_KEY` | 3 |
| Sem conexão ou URL errada | Pede para conferir a internet e `LLM_BASE_URL` | 3 |
| Tempo esgotado | Sugere tentar de novo ou aumentar `LLM_TIMEOUT` | 3 |
| Limite de uso (429) ou provedor fora do ar (5xx) | Pede para tentar mais tarde | 3 |
| Resposta vazia, JSON inválido, campo faltando, tipo fora da lista ou resposta cortada | Diz o que veio errado | 4 |

## Exemplos

Os resumos de exemplo estão em `examples/` (dois em inglês, do PLOS ONE, e três em português, da revista Texto Livre), com fonte, licença e tipo de estudo esperado em `examples/FONTES.md`.

## Limitações conhecidas

- A ficha reflete só o resumo. Método e limitações costumam vir incompletos no resumo.
- O tempo de resposta do Gemini varia muito: de 5 a quase 60 segundos para o mesmo tipo de resumo. Se der tempo esgotado, rode de novo ou aumente `LLM_TIMEOUT`.
- No plano gratuito do Gemini, muitas chamadas seguidas atingem o limite de uso (erro 429); espere um minuto.
- No Windows PowerShell 5.1, o envio por `Get-Content ... |` troca acentos por `?`, porque esse terminal envia texto em ASCII para outros programas. Use o PowerShell 7 ou cole o resumo.

## Licença

MIT. Ver `LICENSE`.
