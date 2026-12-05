# Ficha de Leitura com LLM (Projeto P0)

Aplicação de terminal em Python que transforma o resumo (abstract) de um artigo científico em uma ficha de leitura padronizada, usando um LLM por API.

## Problema

Um estudante que faz revisão de literatura para o TCC precisa transformar o resumo de um artigo em uma ficha de leitura padronizada, porque hoje lê e anota cada artigo à mão e perde tempo comparando trabalhos.

**Usuário:** estudantes de graduação e pós-graduação fazendo revisão de literatura. O autor usa a ferramenta no próprio TCC.

**Por que um LLM:** cada autor escreve o resumo de um jeito. Não há marcadores fixos para "método" ou "resultado", que muitas vezes aparecem na mesma frase, e o resumo pode estar em inglês. Separar e reescrever essas partes em português exige interpretar o texto, o que regras fixas (palavras-chave, expressões regulares) não fazem de forma confiável.

## Como funciona

1. O programa lê o resumo pelo terminal.
2. Envia o resumo ao modelo com instruções e o formato esperado da ficha.
3. O modelo devolve um JSON com os campos da ficha.
4. O programa exibe a ficha no terminal.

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
2. Abra o `.env` e preencha `LLM_API_KEY` com a sua chave. O `.env` está no `.gitignore` e não vai para o repositório.
3. `LLM_BASE_URL` e `LLM_MODEL` já vêm configurados para o Gemini. Para ver os modelos disponíveis para a sua chave:
   ```powershell
   uv run python -c "from dotenv import load_dotenv; load_dotenv(); import os; from openai import OpenAI; c = OpenAI(api_key=os.environ['LLM_API_KEY'], base_url=os.environ['LLM_BASE_URL']); print('\n'.join(m.id for m in c.models.list()))"
   ```

Outro provedor compatível com a API da OpenAI (por exemplo, a LLM institucional do Devel) pode ser usado trocando `LLM_BASE_URL`, `LLM_MODEL` e `LLM_API_KEY`, sem mudar o código.

## Execução

Colando o resumo:

```powershell
uv run python reading_card.py
```

Cole o resumo e pressione Enter numa linha vazia.

A partir de um arquivo (PowerShell 7):

```powershell
Get-Content examples\en_empirical_weight_gain_kidney_transplant.txt | uv run python reading_card.py
```

No Linux ou macOS: `uv run python reading_card.py < examples/en_empirical_weight_gain_kidney_transplant.txt`.

## Exemplos

Os resumos de exemplo estão em `examples/`, com fonte e licença em `examples/FONTES.md`.

## Limitações conhecidas

- A ficha reflete só o resumo. Método e limitações costumam vir incompletos no resumo.
- No Windows PowerShell 5.1, o envio por `Get-Content ... |` troca acentos por `?`, porque esse terminal envia texto em ASCII para outros programas. Use o PowerShell 7 ou cole o resumo.

## Licença

MIT. Ver `LICENSE`.
