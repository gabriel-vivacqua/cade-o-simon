"""Agente 2: Q-Learning. Treina com o gato num lugar e é testado com ele em outro.

    python qlearning.py --treino 1 --teste 2
"""

import argparse
import random

from condominio import INICIO, MAPA, Condominio, carregar_cenario
from replay import salvar

ALFA, GAMA, EPSILON, EPISODIOS = 0.5, 0.95, 0.2, 500


def treinar(gato):
    q = {s: {a: 0.0 for a in vizinhos} for s, vizinhos in MAPA.items()}
    for _ in range(EPISODIOS):
        s = INICIO
        while s != gato:
            if random.random() < EPSILON:
                a = random.choice(list(q[s]))
            else:
                a = max(q[s], key=q[s].get)
            # A ação é "ir para o vizinho a", então o próximo estado é o próprio a.
            recompensa = -MAPA[s][a] + (50 if a == gato else 0)
            futuro = 0 if a == gato else max(q[a].values())
            q[s][a] += ALFA * (recompensa + GAMA * futuro - q[s][a])
            s = a
    return q


def executar(q, gato):
    s, caminho = INICIO, [INICIO]
    while s != gato and len(caminho) < 15:
        if not any(q[s].values()):
            # Os episódios de treino sempre acabavam aqui: a tabela está zerada.
            return caminho, False
        s = max(q[s], key=q[s].get)
        caminho.append(s)
    return caminho, s == gato


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--treino", default="1")
    parser.add_argument("--teste", default="2")
    parser.add_argument("--ver", action="store_true", help="abre o replay animado no navegador")
    args = parser.parse_args()
    random.seed(42)

    q = treinar(carregar_cenario(args.treino)["gato"])
    print(f"Treinei {EPISODIOS} episódios no cenário {args.treino}.\n")
    for nome in (args.treino, args.teste):
        caminho, achou = executar(q, carregar_cenario(nome)["gato"])
        print(f"Cenário {nome}: {' > '.join(caminho)}")
        print("  Achou o gato!\n" if achou else "  Cheguei. Cadê o gato? A tabela Q não diz o que fazer daqui.\n")

    # O replay mostra a última execução: a política treinada num cenário, solta no outro.
    ambiente = Condominio(carregar_cenario(args.teste))
    ambiente.pensamento = f"Em cada lugar, a ação com maior Q(s, a). A tabela foi treinada no cenário {args.treino}."
    ambiente.percorrer(caminho, "seguir_politica", "Achei!" if achou else "Cheguei. Cadê o gato?")
    ambiente.resgatado = achou
    salvar(ambiente, f"Q-Learning, treino {args.treino}, teste {args.teste}", args.ver, etiqueta="Decisão",
           le_grupo=False, placar="CHEGOU AO GATO" if achou else "SIMON CONTINUA SOLTO")
