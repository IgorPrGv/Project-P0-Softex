# Relatório de execução do P0

A Ficha de Leitura com LLM transforma o resumo de um artigo científico em uma ficha padronizada, para apoiar a revisão de literatura do TCC. O modelo usado é o `gemini-3.5-flash`, no plano gratuito do Google AI Studio.

## Evolução por nível

| Nível | O que foi feito |
|---|---|
| Básico (`p0-basico`) | Um único arquivo lia o resumo no terminal, chamava o modelo e mostrava a ficha. A chave já ficava fora do código, no `.env`. |
| Intermediário (`p0-intermediario`) | O código foi dividido em módulos, um para cada etapa do fluxo. O programa passou a conferir a entrada, a configuração e a resposta do modelo, e cada erro ganhou uma mensagem curta no lugar do erro técnico do Python. |
| Avançado (`p0-avancado`) | Os parâmetros do modelo passaram a ser configurados pelo `.env`. Entraram os registros de execução sem dados sensíveis, os 57 testes automatizados e a validação em ambiente limpo. Os exemplos foram trocados por dez resumos de artigos da minha pesquisa. |

## Decisões principais

| Decisão | Alternativa considerada | Justificativa |
|---|---|---|
| Usar o Gemini no computador local | LLM institucional | O enunciado pede execução local, com entrada pelo terminal, e a LLM institucional só responde de dentro da plataforma do curso. |
| Chamar o Gemini pelo SDK da OpenAI | SDK próprio do Google | Vários provedores aceitam esse mesmo formato, inclusive a LLM institucional. Para trocar de provedor, basta mudar a URL, o modelo e a chave no `.env`. |
| Pedir a resposta em JSON e conferir cada campo no código | Enviar ao modelo um esquema fechado (`json_schema`) | O modo JSON garante só o formato, então o programa confere os campos e o tipo de estudo. Essa conferência revelou a ficha cortada, descrita nas falhas. O esquema fechado não foi testado e fica como melhoria. |
| Reduzir o raciocínio do modelo (`LLM_REASONING_EFFORT=low`) | Só aumentar o limite de tokens | Extrair campos de um texto curto dispensa raciocínio longo. Com o valor `low`, as fichas passaram a sair inteiras e mais rápido. |
| Desligar a repetição automática de chamadas | Manter as duas repetições padrão do SDK | Cada repetição gastaria parte das 20 chamadas diárias sem avisar o usuário. Agora a falha aparece na primeira tentativa, e a pessoa decide se tenta de novo. |

## Testes e resultados

Os testes reais usaram a chave do Gemini. Os simulados rodam com pytest e um cliente falso, e os 57 passaram. Os resumos usados de T01 a T03 foram depois substituídos pelos dez exemplos atuais, avaliados no T14.

| Teste | Entrada ou situação | Resultado esperado | Resultado obtido | Tipo |
|---|---|---|---|---|
| T01 | Resumo em inglês de um estudo empírico | Ficha em português, com os números do texto | Tipo `empirico`, com R² = 0,10 e 374 pacientes mantidos | Real |
| T02 | Resumo em inglês de uma revisão | Tipo `revisao`, sem dados próprios | Como esperado | Real |
| T03 | Três resumos em português | Um tipo diferente para cada resumo | Os três tipos como esperado | Real |
| T04 | Texto com 2 palavras | Recusa antes de chamar o modelo | "Texto curto demais (2 palavras)" | Real e simulado |
| T05 | Credencial ausente | Aviso de que falta a chave | "LLM_API_KEY não foi definida" | Real e simulado |
| T06 | Credencial inválida | Aviso sobre a chave, sem mostrá-la | O Gemini respondeu 400, e o programa pediu para conferir a chave | Real e simulado |
| T07 | Modelo indisponível para a chave | Aviso sobre o modelo | "Modelo não encontrado ou indisponível" | Real e simulado |
| T08 | URL inexistente | Aviso de falha de comunicação | "Não foi possível conectar" | Real e simulado |
| T09 | Limite de espera de 0,5 segundo | Aviso de tempo esgotado | "O modelo não respondeu em 0.5 segundos" | Real e simulado |
| T10 | Mais de 20 chamadas no dia | Aviso de limite de uso | "Limite de uso do provedor atingido" | Real e simulado |
| T11 | Resposta vazia, cortada ou fora do formato | Erro que explica o que veio errado | Como esperado em todos os casos | Simulado |
| T12 | Execução completa com modelo falso | Registros sem chave, resumo ou ficha | Como esperado | Simulado |
| T13 | Cópia do repositório em ambiente limpo, seguindo o README | Instalação, testes e ficha funcionando | Como esperado, com uv e com pip | Real |
| T14 | Os dez resumos de `examples/` | Tipo previsto em `FONTES.md` e limitações só onde o resumo declara | Os dez tipos como esperado e limitações preenchidas nos dois resumos que as declaram | Real |

## Falhas e limitações

### A ficha vinha cortada

Com o limite de 800 tokens, quatro dos cinco resumos de teste voltaram incompletos. O programa percebeu o corte porque confere o motivo de parada que o Gemini envia junto com a resposta.

A medição dos tokens mostrou a causa. A ficha tinha usado só 31, enquanto cerca de 765 foram para o raciocínio oculto do modelo, que também conta no limite. Para corrigir, reduzi esse raciocínio e aumentei o limite para 2000 tokens. Depois disso, as fichas saíram inteiras.

### O modelo escolhido não estava disponível

O primeiro teste real terminou em um erro 404, com uma mensagem técnica longa. O texto do erro informava que o `gemini-2.5-flash` não aceita mais usuários novos, embora ainda apareça na lista de modelos da chave. Troquei para o `gemini-3.5-flash` e, no Intermediário, esse erro ganhou uma mensagem curta que pede para conferir o nome do modelo.

### A cota e a lentidão do plano gratuito

Durante a validação em ambiente limpo, todas as chamadas passaram a falhar com o erro 429. O detalhe do erro mostrava que eu tinha atingido o limite de 20 chamadas por dia. Mais tarde, ao testar os dez exemplos atuais, o problema foi outro, porque quatro chamadas passaram dos 60 segundos de espera. Os registros mostraram respostas de 30 a 156 segundos, contra 2 a 5 segundos nos primeiros testes.

O programa já encerrava os dois casos com uma mensagem clara. Para concluir os testes, aumentei o tempo de espera e repeti as chamadas que falharam. Depois, a espera padrão passou de 60 para 180 segundos, para que a demora não impeça o uso por quem segue o README. A limitação permanece porque depende do serviço do Google, e o README explica como contornar cada caso.

### O mesmo resumo mudava de tipo

Antes de gravar o vídeo, repeti cinco vezes o resumo do robô quadrúpede. Em quatro execuções o tipo de estudo saiu como `empirico`, e só em uma como `proposta_de_metodo`, que era o esperado. O artigo propõe um método e também o testa com dados, e as instruções só listavam os tipos, sem explicar a diferença entre eles.

A correção foi definir cada tipo nas instruções e pedir a escolha pela contribuição principal do trabalho. Depois disso, repeti os testes com os dez exemplos, e os tipos saíram como esperado. A temperatura zero reduz a variação, mas não garante a mesma resposta em todas as execuções.

### O que a conferência não cobre

O programa confere o formato da resposta, mas não sabe se o modelo interpretou bem o resumo. Em uma das fichas do T14, por exemplo, um valor saiu com ponto decimal em vez de vírgula. Por isso, a ficha ainda precisa da leitura de quem usa.

## Uso de IA no desenvolvimento

| Ferramenta | Tarefa delegada | Resultado aproveitado | Correções ou alterações feitas por mim | Forma de verificação |
|---|---|---|---|---|
| Claude Code (Claude Opus 5.5) | Rascunhar os requisitos, os campos da ficha e a arquitetura | Campos, módulos e erros previstos | Troquei o problema inicial por um da minha pesquisa, mudei o fluxo de branches e pedi nomes em inglês no código e o uso do uv | Leitura dos documentos antes de começar o código |
| Claude Code | Escrever o código, os testes e os rascunhos do README e deste relatório, e diagnosticar a ficha cortada e a variação do tipo de estudo | Pacote `reading_card/`, 57 testes, ajuste do raciocínio do modelo, definição dos tipos nas instruções e documentação | Analisei a arquitetura, revisei o que era feito e tirei o que não estava da melhor forma, conferi rodando o programa e os testes, fiz os commits e os pull requests e troquei os exemplos por artigos da minha pesquisa | Testes com a minha chave, `pytest` e execução em ambiente limpo |

## Reflexão final

O principal aprendizado com esse projeto foi 2 práticas que praticamente são a base dessa área de engenharia de IA. A primeira é estruturar a resposta do modelo, e a segunda é tratar os erros. Mesmo aplicadas aqui de forma simples, elas já deram uma ideia dos tipos de problema que podem aparecer em uma aplicação real. Com a resposta em JSON e campos definidos, o programa consegue conferir cada parte antes de mostrar a ficha. Quando algo falha, o usuário recebe uma mensagem que explica o que fazer.

O caso da ficha cortada mostrou a importância das duas. Descobri que o limite de tokens também inclui o raciocínio oculto do modelo, que consumiu quase todo o espaço da resposta. Sem a conferência, a causa seria bem mais difícil de encontrar. Esse cuidado deve voltar nos próximos projetos, porque qualquer aplicação com LLM precisa definir esse limite e verificar se a resposta chegou inteira.

A competência que mais desenvolvi foi a C03, de integração com serviços externos, principalmente no tratamento das falhas do Gemini. Ainda preciso aprimorar a avaliação das fichas, porque comparei só o tipo de estudo com o esperado, em dez resumos. O próximo passo seria conferir também os outros campos.

## Vídeo de demonstração

A demonstração está [no YouTube](https://youtu.be/R86A6NWDGBM).
