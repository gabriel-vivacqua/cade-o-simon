# Cadê o Simon?

**Aula prática de 2 horas: agentes ReAct com LangChain**
Inteligência Artificial e Robótica · fim do semestre · Autor: **Gabriel E Vivacqua**

![O Mautron Bot lê o grupo, anda pelo condomínio e resgata o gato](missao.gif)

O robô aspirador do começo do curso foi promovido e ganhou nome: **Mautron Bot**. A missão dele é achar o Simon, um gato que fugiu num condomínio. Ninguém sabe onde o gato está, e as pistas estão no grupo dos moradores, no meio de muita conversa fiada.

## Como rodar

Precisa de Python 3.11 ou mais novo.

```bash
git clone https://github.com/gabriel-vivacqua/cade-o-simon.git
cd cade-o-simon
python3 -m venv .venv            # no Windows: python -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate
pip install -r requirements.txt
python aula.py
```

Não precisa de chave nem de LLM.

A aula abre no navegador com um **tutorial** que explica tudo. Depois é só seguir as 5 etapas:

| Etapa | O que você faz | Tempo |
|---|---|---|
| 1. Jogue | Você é o cérebro do robô e procura o gato | 15 min |
| 2. Compare | Vê a busca, o Q-Learning e o ReAct tentarem | 25 min |
| 3. Programe | Completa 3 linhas em `exercicio.py` e cria o seu agente ReAct | 30 min |
| 4. LangChain | Cria uma ferramenta nova em `react_langchain.py` | 25 min |
| 5. Conclua | Compara os três agentes e vê um morador tentar enganar o robô | 15 min |

A página confere o seu código e dá dicas.

<details><summary>Travou? Soluções</summary>

Etapa 3:

```python
passo = decidir(historico)
observacao = acoes[nome](entrada)
historico = historico + "\n" + passo + "\nObservação: " + observacao + "\n"
```

Etapa 4, no lugar do `TODO`:

```python
    @tool
    def ver_camera(local: str) -> str:
        """Mostra a câmera de um lugar, sem andar até lá. Gasta 3 de bateria."""
        return ambiente.ver_camera(local)

    return [procurar_no_grupo, ir_para, oferecer_isca, ver_camera]
```
</details>

## Precisa de LLM ou de chave?

**Não.** A aula inteira funciona sem LLM, sem chave e sem conta. O repositório não traz nenhuma chave.

| | Sem chave (padrão) | Com a sua chave |
|---|---|---|
| **Quem decide no ReAct** | um exemplo com decisões **escritas à mão** | um LLM de verdade |
| **O que a página mostra** | "exemplo sem LLM" | o nome do modelo |
| **Jogo, busca, Q-Learning e correção dos exercícios** | funcionam | funcionam igual |

### Quero ver um LLM decidindo

**Opção 1: Gemini, com chave gratuita**

1. Crie a sua chave em [aistudio.google.com/apikey](https://aistudio.google.com/apikey).
2. Na pasta do projeto, rode `cp .env.example .env` (no Windows, `copy .env.example .env`).
3. Abra o `.env` e cole a chave: `GOOGLE_API_KEY=sua-chave`
4. Volte para a aula e clique de novo nos botões. Não precisa reiniciar.

No plano gratuito, o Google pode usar o conteúdo enviado para melhorar os produtos dele. Não envie dados pessoais.

**Opção 2: Ollama, no seu computador e sem chave**

1. Instale o [Ollama](https://ollama.com) e rode `ollama pull qwen3:4b`.
2. Crie o `.env` como acima e escreva nele: `MODELO=ollama:qwen3:4b`

### A minha chave vai parar no GitHub?

Não, se ela ficar só no `.env`: esse arquivo está no `.gitignore`, então o git o ignora. O `.env.example` vai para o GitHub, mas é só um modelo vazio. **Nunca cole a chave no `.env.example` nem no código.**

## Qual a relação com os agentes da disciplina?

É o mesmo conceito de agente: todos percebem o ambiente, escolhem uma ação e tentam chegar a um objetivo. O que muda é **de onde vem a decisão**.

| | Busca | Q-Learning | ReAct |
|---|---|---|---|
| **Estado** | objeto `State` | linha da tabela Q | tudo o que foi pensado, feito e observado até agora |
| **Ações** | `successors()` | espaço de ações do ambiente | ferramentas |
| **Objetivo** | `is_goal()` | recompensa | uma frase em português |
| **Quem escolhe a ação** | o algoritmo, seguindo o plano | a política aprendida, `argmax Q(s, a)` | o LLM, lendo o histórico |
| **Quando "pensa"** | antes de agir | durante o treino | entre uma ação e outra |
| **O que precisa saber antes** | estados, transições e custos | nada do modelo, mas precisa de muitos episódios | nada deste ambiente, mas depende do que o LLM já aprendeu |
| **Se o gato muda de lugar** | planeja de novo, se alguém avisar | treina de novo | lê a nova pista e muda o plano |
| **Garantia** | ótimo, com custo uniforme | converge, sob certas condições | nenhuma |

Três ideias para levar para casa:

**ReAct também é uma política.** No Q-Learning, a política olha o estado: π(a | s). No ReAct, ela olha o histórico: π(aₜ | o₁, a₁, …, oₜ). O artigo acrescenta um detalhe bonito: o pensamento é tratado como uma ação a mais, que não altera o ambiente, só o contexto da próxima decisão.

**ReAct não aposenta a busca.** Abram `ir_para` em `condominio.py`: quem calcula a rota é o mesmo custo uniforme da etapa 2. O LLM decide *para onde* ir, porque isso exige entender português. O algoritmo decide *como* chegar, porque nisso ele é ótimo, barato e nunca inventa um corredor.

**Escolham o agente pelo problema.** Regras conhecidas e objetivo claro? Busca. Dá para simular milhares de tentativas? Aprendizagem por reforço. A informação está em texto bagunçado e vai aparecendo aos poucos? Aí o ReAct começa a valer o que custa.

## Arquivos

| Arquivo | O que é |
|---|---|
| `aula.py` | **comece aqui**, abre a aula |
| `exercicio.py` | **exercício da etapa 3** |
| `react_langchain.py` | ReAct com LangChain, **com o `TODO` da etapa 4** |
| `react_na_mao.py` | ReAct completo em Python puro |
| `busca.py`, `qlearning.py` | os agentes já vistos na disciplina |
| `condominio.py`, `cenarios/` | o ambiente e os casos |
| `GUIA_DO_NINJA.md` | roteiro para quem dá a aula |

Os outros arquivos (`pagina.html`, `replay.py`, `conferir.py`, `cerebros.py`) fazem a página funcionar e não precisam ser lidos.

## Referências

- Yao et al. *ReAct: Synergizing Reasoning and Acting in Language Models*. ICLR 2023. [Página](https://react-lm.github.io/) · [Artigo](https://arxiv.org/abs/2210.03629)
- [Agentes na documentação do LangChain](https://docs.langchain.com/oss/python/langchain/agents)
- [Material da disciplina](https://insper.github.io/ia_bcc/) · [aigyminsper](https://insper.github.io/ai_gym/)

## Uso de IA generativa

Este material foi feito com apoio de IA generativa (Claude) na ideia, no código e no texto.

Eu revisei as versões que a IA gerou e pedi mudanças, principalmente na compreensão do exercício. No começo ele não estava claro: nada indicava para os alunos como executar ou mexer na atividade, nem o que se aprendia ali. Por isso pedi uma aula mais visual e intuitiva, com um tutorial na entrada e a explicação de cada etapa. Também pedi que ficasse claro que não é preciso ter chave nem LLM para fazer a aula.
