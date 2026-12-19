# Ficha de Leitura com LLM

Aplicação de terminal em Python que transforma o resumo (*abstract*) de um artigo científico em uma ficha de leitura em português, sempre com os mesmos seis campos. O vídeo de demonstração está [no YouTube](https://youtu.be/R86A6NWDGBM).

## Problema

Um estudante que faz revisão de literatura para o TCC precisa transformar o resumo de um artigo em uma ficha de leitura padronizada, porque hoje anota cada artigo à mão e perde tempo na hora de comparar os trabalhos. A ferramenta atende estudantes de graduação e pós-graduação nessa situação, e eu a uso no meu próprio TCC.

### Por que um LLM

Cada autor escreve o resumo de um jeito, e a mesma palavra pode ter papéis diferentes. Em um dos exemplos deste repositório, *methods* se refere aos métodos de outros autores, usados na comparação. Em outro, os autores contam que testaram só em ambiente interno, o que é uma limitação, sem usar essa palavra. Uma busca por palavras-chave erraria os dois casos, porque preencher a ficha exige interpretar o texto e reescrevê-lo em português.

## Como funciona

1. O programa lê o resumo pelo terminal e só aceita textos de 30 a 600 palavras.
2. O resumo segue para o modelo junto com as instruções e o formato da ficha.
3. A resposta volta em JSON, e o programa confere se ela chegou inteira, se tem os seis campos e se o tipo de estudo é um dos previstos.
4. A ficha aparece no terminal. Se alguma etapa falhar, aparece uma mensagem curta que explica o que fazer.

| Campo | Conteúdo |
|---|---|
| Tipo de estudo | `empirico`, `proposta_de_metodo`, `revisao`, `teorico` ou `outro` |
| Problema | O que o trabalho tenta resolver |
| Método | Como o trabalho resolve |
| Dados | Base, amostra ou contexto usado |
| Resultados | Principais achados |
| Limitações | Limitações citadas pelos autores |

Quando o resumo não traz a informação, o campo recebe "não informado".

## Limites do projeto

Cada execução trata um único resumo, com uma chamada ao modelo, e a ficha sai sempre em português. Ler o PDF, comparar artigos e guardar o histórico das fichas ficaram fora do escopo do P0.

## Requisitos e versões

| Item | Versão | Uso |
|---|---|---|
| Python | 3.11 ou superior (testado com 3.11, 3.12 e 3.14) | Linguagem |
| `openai` | 3.65.0 | Chamada ao modelo |
| `python-dotenv` | 1.2.4 | Leitura do `.env` |
| `pytest` | 9.2.0 | Testes automatizados |
| [uv](https://docs.astral.sh/uv/) | opcional | Ambiente virtual e instalação |

As bibliotecas estão com versão fixa no `requirements.txt`. Também é preciso ter uma chave de API do Gemini, que é gratuita e pode ser criada no [Google AI Studio](https://aistudio.google.com/apikey).

## Instalação

### Com uv

```powershell
git clone https://github.com/IgorPrGv/Project-P0-Softex.git
cd Project-P0-Softex
uv venv
uv pip install -r requirements.txt
```

### Sem uv

```powershell
git clone https://github.com/IgorPrGv/Project-P0-Softex.git
cd Project-P0-Softex
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

No Linux e no macOS, o ambiente é ativado com `source .venv/bin/activate`. Os comandos das próximas seções usam `uv run`. Sem o uv, basta retirar esse começo e manter o resto do comando.

## Configuração do acesso ao LLM

Copie o modelo de configuração e preencha `LLM_API_KEY` com a sua chave. O `.env` está no `.gitignore` e não vai para o repositório.

```powershell
Copy-Item .env.example .env
```

No Linux e no macOS, use `cp .env.example .env`. As outras variáveis já vêm preenchidas para o Gemini.

| Variável | Valor inicial | O que controla |
|---|---|---|
| `LLM_API_KEY` | vazio | Chave do provedor (obrigatória) |
| `LLM_BASE_URL` | endereço do Gemini | Endpoint compatível com a API da OpenAI (obrigatória) |
| `LLM_MODEL` | `gemini-3.5-flash` | Modelo usado (obrigatória) |
| `LLM_TIMEOUT` | `180` | Segundos de espera pela resposta |
| `LLM_TEMPERATURE` | `0` | Variação da resposta, de 0 a 2 |
| `LLM_MAX_TOKENS` | `2000` | Limite de tokens, que inclui o raciocínio oculto do modelo |
| `LLM_REASONING_EFFORT` | `low` | Esforço de raciocínio do modelo (`none`, `low`, `medium` ou `high`) |
| `LOG_LEVEL` | `INFO` | Nível de detalhe dos registros |

Para usar outro provedor compatível com a API da OpenAI, como a LLM institucional do curso, troque a URL, o modelo e a chave no `.env`. Se ele não aceitar o parâmetro de raciocínio, deixe `LLM_REASONING_EFFORT` vazio.

## Execução

Para colar o resumo no terminal, execute o comando abaixo, cole o texto e pressione Enter em uma linha vazia.

```powershell
uv run python -m reading_card
```

A leitura termina na primeira linha vazia. Se o resumo tiver parágrafos separados, salve o texto em um arquivo e envie pelo PowerShell 7.

```powershell
Get-Content examples\robotics\robot_model_identification_review.txt | uv run python -m reading_card
```

No Linux e no macOS, o comando equivalente é `uv run python -m reading_card < examples/robotics/robot_model_identification_review.txt`.

## Exemplos de entrada e saída

A ficha abaixo foi gerada pelo programa a partir de `examples/robotics/gaussian_process_mpc_path_following.txt`, o resumo de Wang et al. (2023).

```
FICHA DE LEITURA
Tipo de estudo : proposta_de_metodo
Problema       : Controle de seguimento de trajetória de alto desempenho para robôs móveis terrestres operando em terrenos off-road.
Método         : Combina aprendizado baseado em Processos Gaussianos (GP) e linearização por retroalimentação (FBL) com controle preditivo baseado em modelo (MPC), chamado GP-FBLMPC.
Dados          : Dados de observação coletados durante experimentos de campo em ambiente externo utilizando um robô móvel Clearpath Husky A200.
Resultados     : O GP-FBLMPC apresentou desempenho comparável ao GP-NMPC em erros de seguimento, com maior capacidade de generalização para caminhos não treinados e maior eficiência computacional. Exigiu poucos dados de treinamento para reduzir erros em novos caminhos complexos no mesmo terreno.
Limitações     : não informado
```

Com um texto curto demais, o programa avisa antes de chamar o modelo.

```
> "texto curto" | uv run python -m reading_card
Erro: Texto curto demais (2 palavras). Um resumo tem pelo menos 30.
```

A pasta `examples/` traz dez resumos em inglês, cinco sobre saúde mental com dispositivos vestíveis e cinco sobre modelagem e controle de robôs. O arquivo [`examples/FONTES.md`](examples/FONTES.md) informa o artigo, a licença e o tipo de estudo esperado de cada um.

## Estrutura do repositório

```
Project-P0-Softex/
├── README.md               # este arquivo
├── RELATORIO_EXECUCAO.md   # evolução, decisões, testes, falhas e uso de IA
├── LICENSE                 # licença MIT
├── requirements.txt        # dependências com versões fixas
├── .python-version         # versão do Python usada pelo uv (3.12)
├── .env.example            # modelo do .env, sem a chave
├── .gitignore              # deixa fora do Git o .env, o .venv e os logs
├── pytest.ini              # configuração dos testes
├── reading_card/           # o programa
│   ├── __main__.py         # permite `python -m reading_card`
│   ├── cli.py              # lê e confere a entrada, mostra a ficha ou o erro
│   ├── config.py           # lê e confere o .env
│   ├── prompt.py           # monta as instruções e o resumo enviados ao modelo
│   ├── llm_client.py       # chama a API e traduz os erros do SDK
│   ├── parser.py           # confere a resposta e cria a ficha
│   ├── models.py           # a ficha (ReadingCard) e os tipos de estudo (StudyType)
│   ├── errors.py           # erros do programa, com mensagem e código de saída
│   └── logging_setup.py    # registros em logs/app.log
├── tests/                  # testes com pytest e cliente falso, sem chamar o LLM
└── examples/               # dez resumos reais para testar
    ├── FONTES.md           # artigo, DOI, licença e tipo esperado de cada resumo
    ├── mental_health/      # cinco resumos de saúde mental com vestíveis
    └── robotics/           # cinco resumos de identificação e controle de robôs
```

## Erros tratados

| Situação | O que a mensagem orienta | Código de saída |
|---|---|---|
| Entrada vazia, curta ou longa demais | Corrigir o tamanho do texto | 1 |
| Chave ou outra variável do `.env` ausente ou inválida | Corrigir a variável indicada | 2 |
| Modelo inexistente ou indisponível | Conferir `LLM_MODEL` | 2 |
| Chave recusada pelo provedor | Conferir `LLM_API_KEY` | 3 |
| Sem conexão ou URL errada | Conferir a internet e `LLM_BASE_URL` | 3 |
| Tempo esgotado | Tentar de novo ou aumentar `LLM_TIMEOUT` | 3 |
| Limite de uso atingido ou provedor fora do ar | Tentar mais tarde | 3 |
| Resposta vazia, cortada ou fora do formato | Informa o que veio errado na resposta | 4 |

## Registros

Cada execução grava em `logs/app.log` o tamanho da entrada, o modelo, os parâmetros, o tempo de resposta, os tokens gastos e o tipo de erro, se houver. A chave, o texto do resumo e a ficha ficam de fora.

```
INFO reading_card.cli: entrada aceita: 1454 caracteres, 200 palavras
INFO reading_card.llm_client: chamando model=gemini-3.5-flash temperature=0.0 max_tokens=2000 reasoning_effort=low timeout=180.0s
INFO reading_card.llm_client: modelo respondeu em 56.5s finish_reason=stop prompt_tokens=564 completion_tokens=204 total_tokens=768
```

## Testes

### Testes simulados

Os 57 testes automatizados trocam a API por um cliente falso, por isso rodam sem rede, sem chave e sem gastar a cota.

```powershell
uv run pytest
```

| Arquivo | O que testa |
|---|---|
| `test_input.py` | Validação da entrada |
| `test_config.py` | Leitura do `.env`, com credencial ausente e valores inválidos |
| `test_prompt.py` | Montagem das instruções enviadas ao modelo |
| `test_parser.py` | Resposta válida, vazia, cortada e fora do formato |
| `test_llm_client.py` | Parâmetros da chamada e erros do provedor |
| `test_cli.py` | Execução completa e registros sem dados sensíveis |

### Testes reais

Com a chave do Gemini, testei os dez resumos de `examples/` e as principais falhas, entre elas credencial ausente, credencial inválida, falta de conexão e tempo esgotado. Os resultados estão no [relatório de execução](RELATORIO_EXECUCAO.md).

## Limitações conhecidas

**A ficha depende do que está no resumo.** Muitos autores não descrevem ali as limitações ou os detalhes do método, e esses campos ficam como "não informado" mesmo quando o artigo completo traz a informação. A ficha serve para comparar e escolher leituras, e o artigo ainda precisa ser lido.

**O programa confere o formato, e o conteúdo fica por conta de quem usa.** Se o modelo interpretar mal uma frase, a ficha pode sair completa e ainda conter um erro. Nos dez exemplos o tipo de estudo foi o esperado, mas essa amostra é pequena para garantir o mesmo acerto em outras áreas. O mesmo resumo também pode gerar textos um pouco diferentes a cada execução.

**O tempo e a quantidade de uso dependem do plano gratuito do Gemini.** Durante os testes, a resposta levou de 2 a 156 segundos para resumos parecidos, e o limite era de 20 chamadas por dia em cada modelo. Se o tempo se esgotar, aumente `LLM_TIMEOUT`. Se a cota acabar, use outro modelo em `LLM_MODEL` ou espere o dia seguinte.

## Versões por nível

| Nível | Tag |
|---|---|
| Básico | [`p0-basico`](https://github.com/IgorPrGv/Project-P0-Softex/tree/p0-basico) |
| Intermediário | [`p0-intermediario`](https://github.com/IgorPrGv/Project-P0-Softex/tree/p0-intermediario) |
| Avançado | [`p0-avancado`](https://github.com/IgorPrGv/Project-P0-Softex/tree/p0-avancado) |

## Licença

Distribuído sob a licença MIT, disponível em [`LICENSE`](LICENSE).
