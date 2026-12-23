"""Corretor automático. Não usa LLM nem internet.

    python conferir.py
"""

import contextlib
import io
import json
import sys

from cerebros import escolher
from condominio import Condominio, carregar_cenario


itens = []  # o que a página da aula mostra


def mostrar(ok, nome, dica):
    itens.append({"ok": bool(ok), "nome": nome, "dica": dica})
    print(f"  [{'OK' if ok else '  '}] {nome}" + ("" if ok else f"\n       Dica: {dica}"))
    return ok


def conferir_react(react):
    """Roda o ciclo do aluno com um cérebro e uma ferramenta de mentira e observa o que acontece."""
    recebidos, entradas, erro = [], [], None

    def decidir(historico):
        recebidos.append(str(historico))
        if len(recebidos) == 1:
            return "Pensamento: vou olhar a horta.\nAção: ir_para[horta]"
        return "Pensamento: pronto.\nAção: finalizar[fim]"

    def ir_para(lugar):
        entradas.append(lugar)
        return "pelos laranja"

    with contextlib.redirect_stdout(io.StringIO()):
        try:
            react(decidir, {"ir_para": ir_para}, "INÍCIO")
        except Exception as e:
            erro = e

    segundo = recebidos[1] if len(recebidos) > 1 else ""
    print("\nCiclo ReAct (exercicio.py)")
    resultados = [
        mostrar(recebidos[:1] == ["INÍCIO"], "1. Pensa",
                "Chame decidir e passe o historico."),
        mostrar(entradas == ["horta"], "2. Age",
                "acoes[nome] é uma função. Chame com a entrada entre parênteses."),
        mostrar(all(t in segundo for t in ("INÍCIO", "ir_para[horta]", "pelos laranja")),
                "3. Observa",
                "O robô precisa lembrar de três coisas: o historico antigo, o passo e a observacao. Some as três."),
    ]
    if erro and all(resultados[:1]):
        itens.append({"ok": False, "nome": "Seu código parou", "dica": f"{type(erro).__name__}: {erro}"})
        print(f"  Seu código parou com um erro: {type(erro).__name__}: {erro}")
    return all(resultados) and not erro


def conferir_camera():
    from react_langchain import criar_ferramentas

    ferramentas = {f.name: f for f in criar_ferramentas(Condominio(carregar_cenario("1")))}
    camera = ferramentas.get("ver_camera")
    print("\nFerramenta nova (react_langchain.py)")
    ok = mostrar(camera is not None, "ver_camera está na lista de ferramentas",
                 "crie a função com @tool, no lugar do TODO, e inclua o nome dela no return.")
    if ok:
        try:
            resposta = str(camera.invoke({next(iter(camera.args), "local"): "horta"}))
        except Exception as erro:
            resposta = f"{type(erro).__name__}: {erro}"
        ok = mostrar("Câmera de horta" in resposta, "ver_camera devolve a imagem da câmera",
                     f"ela deve retornar ambiente.ver_camera(local). Agora ela devolve: {resposta}")
    return ok


def soltar_robo(react):
    """O ciclo do aluno, agora na missão de verdade."""
    from react_na_mao import EXEMPLO, INSTRUCOES, cerebro_ensaio, cerebro_llm, ler_pensamento
    from replay import salvar

    print("\nTudo certo! Soltando o Mautron Bot com o SEU ciclo...\n")
    cenario = carregar_cenario("2")
    ambiente = Condominio(cenario)
    cerebro = escolher("auto")
    escolhe = cerebro_ensaio(cenario) if cerebro == "ensaio" else cerebro_llm(cerebro)

    def decidir(historico):
        passo = escolhe(historico).split("Observação:")[0].strip()
        ambiente.pensamento = ler_pensamento(passo)
        return passo

    class Ferramentas(dict):
        def __missing__(self, nome):  # o LLM pode pedir algo que não existe
            return lambda entrada: f"Ação inválida. Use: {', '.join(self)} ou finalizar."

    acoes = Ferramentas({nome: getattr(ambiente, nome) for nome in ("procurar_no_grupo", "ir_para", "oferecer_isca")})
    fala = react(decidir, acoes, INSTRUCOES + "\n" + EXEMPLO)
    print(f"\nO agente diz:     {fala}\nO ambiente diz:   {ambiente.placar()}")
    salvar(ambiente, f"Seu ciclo ReAct, cérebro: {cerebro}", True, fala=fala)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--json"]:  # usado pela página da aula
        with contextlib.redirect_stdout(io.StringIO()):
            if sys.argv[2] == "camera":
                ok = conferir_camera()
            else:
                from exercicio import react

                ok = conferir_react(react)
                if ok:
                    soltar_robo(react)
        print(json.dumps({"ok": ok, "itens": itens}, ensure_ascii=False))
    else:
        from exercicio import react

        conferir_react(react)
        conferir_camera()
        print()
