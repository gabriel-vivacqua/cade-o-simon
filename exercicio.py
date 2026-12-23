"""EXERCÍCIO: faça o robô pensar, agir e observar. Faltam 3 linhas.

Edite, salve e clique em "Conferir meu código" na página da aula.
"""

from react_na_mao import ler_acao


def react(decidir, acoes, historico):
    # decidir    função que lê o histórico e responde o próximo passo do robô
    # acoes      dicionário com as ferramentas do robô
    # historico  texto com tudo o que o robô já sabe

    for tentativa in range(12):

        # 1. PENSA: chame a função decidir, passando o historico.
        passo = ""

        print(passo)
        nome, entrada = ler_acao(passo)   # exemplo: nome = "ir_para", entrada = "horta"

        if nome == "finalizar":
            return entrada

        # 2. AGE: acoes[nome] é uma função. Chame essa função, passando a entrada.
        observacao = ""

        print("Observação:", observacao)

        # 3. OBSERVA: some o passo e a observacao no fim do historico.
        historico = historico

    return "Acabaram os passos."


if __name__ == "__main__":
    from conferir import conferir_react, soltar_robo

    if conferir_react(react):
        soltar_robo(react)
