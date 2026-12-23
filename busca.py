"""Agente 1: busca em espaço de estados, do jeito que vocês já conhecem.

    python busca.py --cenario 1
"""

import argparse

from aigyminsper.search.graph import State
from aigyminsper.search.search_algorithms import BuscaCustoUniforme

from condominio import INICIO, MAPA, Condominio, carregar_cenario
from replay import salvar


class Robo(State):
    def __init__(self, local, destino, custo, op):
        super().__init__(op)
        self.local = local
        self.destino = destino
        self.custo = custo

    def successors(self):
        return [Robo(v, self.destino, c, v) for v, c in MAPA[self.local].items()]

    def is_goal(self):
        return self.local == self.destino

    def cost(self):
        return self.custo

    def description(self):
        return "Menor caminho entre dois lugares do condomínio"

    def env(self):
        return self.local


def menor_caminho(origem, destino):
    no = BuscaCustoUniforme().search(Robo(origem, destino, 0, origem), pruning="general")
    return no.show_path().split(" ; "), no.g


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cenario", default="1")
    parser.add_argument("--ver", action="store_true", help="abre o replay animado no navegador")
    args = parser.parse_args()
    cenario = carregar_cenario(args.cenario)

    # Olhem bem para esta linha. Quem contou para o robô onde o gato está?
    destino = cenario["gato"]

    caminho, custo = menor_caminho(INICIO, destino)
    print(f"Plano ótimo: {' > '.join(caminho)}  (custo {custo})")

    ambiente = Condominio(cenario)
    ambiente.pensamento = "O custo uniforme calculou o plano inteiro antes de sair. Alguém contou onde o gato está."
    ambiente.percorrer(caminho, "seguir_plano", "Cheguei ao destino que me deram.")
    ambiente.resgatado = True
    salvar(ambiente, "Busca", args.ver, etiqueta="Decisão", le_grupo=False, placar=f"CHEGOU AO GATO | custo {custo}")
