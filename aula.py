"""Comece por aqui:  python aula.py

Abre a aula no navegador. Para fechar, aperte Ctrl+C neste terminal.
"""

import json
import os
import subprocess
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from condominio import BATERIA, INICIO, ISCAS, Condominio, carregar_cenario

PASTA = Path(__file__).parent
MISSAO = PASTA / "ultima_missao.json"
PORTA = int(os.getenv("PORTA", "8000"))

# Cada botão da página roda um destes arquivos, igualzinho a rodar no terminal.
PROGRAMAS = {
    "busca": ["busca.py", "--cenario", "1"],
    "qlearning": ["qlearning.py", "--treino", "1", "--teste", "2"],
    "react": ["react_na_mao.py", "--cenario", "1"],
    "langchain": ["react_langchain.py", "--cenario", "2"],
    "trote": ["react_langchain.py", "--cenario", "3"],
}

jogo = {"ambiente": None}
um_por_vez = threading.Lock()  # dois cliques seguidos não podem misturar as missões


def executar(comando):
    """Roda um programa e devolve o que ele escreveu, os erros e a missão para o replay."""
    ambiente = {**os.environ, "AULA_ABERTA": "1", "PYTHONIOENCODING": "utf-8"}
    with um_por_vez:
        MISSAO.unlink(missing_ok=True)
        try:
            r = subprocess.run([sys.executable, *comando], cwd=PASTA, env=ambiente, timeout=180,
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
        except subprocess.TimeoutExpired:
            return "", "Demorou demais. Veja se o seu laço termina e tente de novo.", None
        missao = json.loads(MISSAO.read_text(encoding="utf-8")) if MISSAO.exists() else None
        return r.stdout, r.stderr, missao


def novo(_):
    cenario = carregar_cenario("1")
    jogo["ambiente"] = Condominio(cenario)
    return {"passos": [], "grupo": cenario["grupo"], "inicio": INICIO, "carga": BATERIA, "iscas": ISCAS}


def jogar(pedido):
    if jogo["ambiente"] is None:
        novo({})
    ambiente = jogo["ambiente"]
    if pedido["acao"] not in ("procurar_no_grupo", "ir_para", "oferecer_isca"):
        raise ValueError("ação desconhecida")
    ambiente.pensamento = pedido.get("pensamento", "")
    getattr(ambiente, pedido["acao"])(pedido["entrada"])
    return {"passo": ambiente.diario[-1]}


def rodar(pedido):
    saida, erros, missao = executar(PROGRAMAS[pedido["qual"]])
    return {"saida": (erros.strip() or saida)[-1500:], "missao": missao}


def conferir(pedido):
    qual = "camera" if pedido["qual"] == "camera" else "ciclo"
    saida, erros, missao = executar(["conferir.py", "--json", qual])
    try:
        return {**json.loads(saida.strip().splitlines()[-1]), "missao": missao}
    except (json.JSONDecodeError, IndexError):  # erro de sintaxe no arquivo do aluno, por exemplo
        return {"ok": False, "itens": [], "erro": erros[-900:], "missao": None}


class Servidor(BaseHTTPRequestHandler):
    def responder(self, codigo, tipo, corpo):
        self.send_response(codigo)
        self.send_header("Content-Type", f"{tipo}; charset=utf-8")
        self.end_headers()
        self.wfile.write(corpo.encode("utf-8"))

    def do_GET(self):
        if self.path != "/":
            return self.responder(404, "text/plain", "não achei")
        self.responder(200, "text/html", (PASTA / "pagina.html").read_text(encoding="utf-8"))

    def do_POST(self):
        rota = {"/novo": novo, "/jogar": jogar, "/rodar": rodar, "/conferir": conferir}.get(self.path)
        # Só aceita pedidos da própria página.
        if not rota or self.headers.get("Content-Type") != "application/json":
            return self.responder(404, "text/plain", "não achei")
        try:
            pedido = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            self.responder(200, "application/json", json.dumps(rota(pedido), ensure_ascii=False))
        except Exception as erro:
            self.responder(400, "text/plain", str(erro))

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    # No Windows, sem isto, duas aulas abertas dividiriam a mesma porta.
    ThreadingHTTPServer.allow_reuse_address = os.name != "nt"
    for porta in range(PORTA, PORTA + 20):
        try:
            servidor = ThreadingHTTPServer(("127.0.0.1", porta), Servidor)
            break
        except OSError:
            continue  # porta ocupada, tenta a próxima
    else:
        sys.exit("Não achei uma porta livre.")
    endereco = f"http://127.0.0.1:{porta}"
    print(f"\n  Aula aberta em {endereco}\n  Para fechar: Ctrl+C\n")
    # Carrega a busca antes, para o primeiro passo do robô não demorar.
    threading.Thread(target=lambda: __import__("busca"), daemon=True).start()
    webbrowser.open(endereco)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nAté a próxima!")
