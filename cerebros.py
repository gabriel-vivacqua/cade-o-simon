"""Quem toma as decisões: um LLM, uma pessoa ou um ensaio escrito à mão."""

import os
import sys

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult

load_dotenv()

MODELO_PADRAO = "google_genai:gemini-3.5-flash-lite"

AVISO_ENSAIO = """\
============================ MODO ENSAIO ============================
Não achei uma chave de LLM. As decisões abaixo foram ESCRITAS À MÃO
para mostrar o formato. O laço, as ferramentas e o ambiente são reais.
Para ver um LLM decidindo, veja "Quero ver um LLM decidindo" no README.
=====================================================================
"""


def escolher(cerebro):
    """'auto' vira um LLM se houver chave ou MODELO no .env; senão, vira 'ensaio'."""
    if cerebro != "auto":
        return cerebro
    if os.getenv("MODELO"):
        return os.environ["MODELO"]
    if os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"):
        return MODELO_PADRAO
    return "ensaio"


def criar_llm(nome):
    try:
        return init_chat_model(nome)
    except Exception as erro:
        sys.exit(f"Não consegui criar o modelo '{nome}': {erro}")


def explicar_erro(erro):
    """O que mais dá errado em sala é chave e limite de uso. Um traceback não ajuda."""
    sys.exit(
        f"\nO LLM não respondeu ({type(erro).__name__}): {str(erro)[:300]}\n\n"
        "Causas comuns: chave errada no .env, limite gratuito atingido (espere um minuto)\n"
        "ou Ollama desligado. Para seguir sem LLM: --cerebro ensaio"
    )


def passos_do_ensaio(cenario):
    if "ensaio" not in cenario:
        sys.exit("Este cenário não tem ensaio. Use um LLM ou, na versão na mão, --cerebro humano.")
    print(AVISO_ENSAIO)
    return cenario["ensaio"]


class LLMDeEnsaio(BaseChatModel):
    """Finge ser um chat model do LangChain e recita os passos do cenário."""

    passos: list

    @property
    def _llm_type(self):
        return "ensaio"

    def bind_tools(self, tools, **kwargs):
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        i = sum(isinstance(m, AIMessage) for m in messages)
        passo = self.passos[i]
        if passo["acao"] == "finalizar":
            resposta = AIMessage(passo["entrada"])
        else:
            argumento = {"procurar_no_grupo": "palavra", "ir_para": "destino", "oferecer_isca": "isca"}
            chamada = {
                "name": passo["acao"],
                "args": {argumento[passo["acao"]]: passo["entrada"]},
                "id": f"passo-{i}",
            }
            resposta = AIMessage(passo["pensamento"], tool_calls=[chamada])
        return ChatResult(generations=[ChatGeneration(message=resposta)])
