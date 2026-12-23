# Guia do ninja

Roteiro para quem conduz a aula. São 110 minutos, com 10 de folga.

## Objetivos

Ao final, o aluno explica o ciclo pensar, agir e observar, implementa um agente ReAct na mão e com LangChain, e diz o que ele tem em comum com busca e Q-Learning.

## Antes da aula

- Peça que instalem tudo na véspera: são uns 500 MB.
- Se for usar LLM, cada aluno cria a própria chave. O plano gratuito tem limite por minuto e por dia, e cada passo do agente é uma chamada. Teste antes, porque o resultado varia entre modelos e execuções.
- Sem internet, a aula funciona igual, com o exemplo escrito à mão.

## Etapa por etapa

**1. Jogue (15 min).** Em dupla. Depois pergunte: "vocês planejaram tudo antes de começar?". Quase ninguém planeja, e essa resposta já é a definição de ReAct.

**2. Compare (25 min).** Rode na ordem busca, Q-Learning, ReAct.
- *Busca:* abram `busca.py` e achem a linha `destino = cenario["gato"]`. É justo? Se alguém disser que dá para buscar sem saber onde o gato está, tem razão: o estado pode ser o conjunto de lugares possíveis. O que ela não faz é ler o grupo.
- *Q-Learning:* treinar mais resolveria? Só até o gato mudar de novo. E pôr as mensagens no estado faria a tabela Q explodir.

**3. Programe (30 min).** O coração da aula. Aos 15 minutos, mostre a solução para quem travou. O erro mais comum é guardar só a observação e perder o histórico: sem memória, o robô repete o mesmo passo.

**4. LangChain (25 min).** Abram `react_na_mao.py` e `react_langchain.py` lado a lado e procurem onde foi parar cada pedaço:

| Na mão | No LangChain |
|---|---|
| o `for` | dentro de `create_agent` |
| dicionário de ações | funções com `@tool` |
| histórico em texto | lista de mensagens |
| `ler_acao` | `tool_calls` já estruturado |
| `finalizar[...]` | o modelo responde sem chamar ferramenta |

No artigo, o pensamento é sempre escrito. No LangChain, só aparece se o modelo quiser. Com LLM ligado, troquem a docstring de `ver_camera` por "Faz uma coisa" e vejam o que muda.

**5. Conclua (15 min).** Pergunta de saída: no projeto final de vocês, um agente ReAct teria ido melhor ou pior?

## Para quem terminar antes

- Comparar com e sem pensamento (precisa de LLM): `python react_na_mao.py --sem-pensar --ver`. Uma execução só não prova nada.
- Copiar `cenarios/1.json` para `cenarios/meu.json`, apagar o campo `ensaio`, inventar um caso e rodar `python react_na_mao.py --cenario meu --ver`.

## Problemas comuns

| Sintoma | Solução |
|---|---|
| o navegador não abriu | copie o endereço que aparece no terminal |
| aparece "exemplo sem LLM" mesmo com chave | o arquivo precisa se chamar exatamente `.env` |
| "O LLM não respondeu" | chave errada ou limite atingido; espere um minuto |
| modelo não encontrado | o nome mudou; defina `MODELO=` no `.env` |
| erro de `libEGL` no Linux | `sudo apt install libegl1` |
