"""Transforma a missão que acabou de rodar em uma página animada."""

import json
import os
import webbrowser
from pathlib import Path

from condominio import BATERIA, INICIO, TRECHOS

PASTA = Path(__file__).parent


def salvar(ambiente, agente, abrir, fala="", etiqueta="Pensamento", le_grupo=True, placar=None):
    if not ambiente.diario:
        return  # o agente não fez nada, não há o que mostrar
    dados = {
        "agente": agente,
        "titulo": ambiente.cenario["titulo"],
        "gato": ambiente.cenario["gato"],
        "grupo": ambiente.cenario["grupo"],
        "trechos": TRECHOS,
        "inicio": INICIO,
        "carga": BATERIA,
        "passos": ambiente.diario,
        "sucesso": ambiente.resgatado,
        "placar": placar or ambiente.placar(),
        "fala": fala,
        "etiqueta": etiqueta,
        "le_grupo": le_grupo,
    }
    (PASTA / "ultima_missao.json").write_text(json.dumps(dados, ensure_ascii=False), encoding="utf-8")
    # "<" escapado para que nenhum texto do grupo ou do LLM vire código na página.
    texto = json.dumps(dados, ensure_ascii=False).replace("<", "\\u003c")
    pagina = (PASTA / "pagina.html").read_text(encoding="utf-8").replace("/*DADOS*/null", texto)
    arquivo = PASTA / "ultima_missao.html"
    arquivo.write_text(pagina, encoding="utf-8")
    if os.getenv("AULA_ABERTA"):
        return  # a página da aula já mostra o replay
    print(f"\nReplay animado: {arquivo.name}" + ("" if abrir else " (use --ver para abrir sozinho)"))
    if abrir:
        webbrowser.open(arquivo.as_uri())
