"""O ambiente: um condomínio, um gato escondido (o Simon) e um robô com bateria limitada (o Mautron Bot).

Aqui não tem IA nenhuma. É o mundo onde todos os agentes da atividade vivem.
"""

import functools
import json
import sys
import threading
import unicodedata
from pathlib import Path

# Quem é vizinho de quem, e quanta bateria custa cada trecho.
TRECHOS = [
    ("portaria", "jardim", 2),
    ("portaria", "garagem", 2),
    ("jardim", "piscina", 2),
    ("jardim", "churrasqueira", 3),
    ("jardim", "salao de festas", 2),
    ("piscina", "churrasqueira", 1),
    ("churrasqueira", "horta", 2),
    ("garagem", "bicicletario", 1),
    ("garagem", "lavanderia", 2),
    ("lavanderia", "salao de festas", 2),
    ("lavanderia", "casa de maquinas", 3),
]

MAPA = {}
for a, b, custo in TRECHOS:
    MAPA.setdefault(a, {})[b] = custo
    MAPA.setdefault(b, {})[a] = custo

INICIO = "portaria"
BATERIA = 30
ISCAS = ["sache de atum", "racao", "leite", "caixa de papelao", "erva de gato"]
PASTA_CENARIOS = Path(__file__).parent / "cenarios"

# Windows às vezes abre o terminal sem UTF-8 e quebra os acentos.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def normalizar(texto):
    """'Salão de Festas ' -> 'salao de festas'"""
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return sem_acento.lower().replace("_", " ").strip(" \t\n\"'.")


def carregar_cenario(nome):
    arquivo = PASTA_CENARIOS / f"{nome}.json"
    if not arquivo.exists():
        opcoes = ", ".join(sorted(p.stem for p in PASTA_CENARIOS.glob("*.json")))
        sys.exit(f"Não achei {arquivo.name} em cenarios/. Opções: {opcoes}")
    try:
        cenario = json.loads(arquivo.read_text(encoding="utf-8"))
    except json.JSONDecodeError as erro:
        sys.exit(f"{arquivo.name} tem um erro de JSON na linha {erro.lineno}: {erro.msg}")

    for campo in ("titulo", "gato", "isca", "fuga", "grupo"):
        if campo not in cenario:
            sys.exit(f"Faltou o campo '{campo}' em {arquivo.name}")
    for campo, validos in (("gato", MAPA), ("fuga", MAPA), ("isca", ISCAS)):
        cenario[campo] = normalizar(cenario[campo])
        if cenario[campo] not in validos:
            sys.exit(f"'{cenario[campo]}' não vale para '{campo}'. Use um de: {', '.join(validos)}")
    cenario["pistas"] = {normalizar(k): v for k, v in cenario.get("pistas", {}).items()}
    return cenario


def acao(funcao):
    """Executa uma ação por vez e anota tudo no diário, que vira o replay."""

    @functools.wraps(funcao)
    def executar(self, entrada):
        with self._trava:
            self._rota, self._lidas = [self.local], []
            observacao = funcao(self, entrada)
            self.anotar(funcao.__name__, entrada, observacao)
            return observacao

    return executar


class Condominio:
    """Cada método público é uma ação do robô e devolve uma observação em texto."""

    def __init__(self, cenario):
        self.cenario = cenario
        self.local = INICIO
        self.gato = cenario["gato"]
        self.bateria = BATERIA
        self.resgatado = False
        # Alguns LLMs pedem duas ações ao mesmo tempo. O robô só faz uma por vez.
        self._trava = threading.Lock()
        self.diario = []
        self.pensamento = ""

    def anotar(self, nome, entrada, observacao):
        self.diario.append({
            "pensamento": self.pensamento, "acao": nome, "entrada": entrada, "observacao": observacao,
            "rota": self._rota, "lidas": self._lidas, "local": self.local,
            "gato": self.gato, "bateria": self.bateria, "resgatado": self.resgatado,
        })
        self.pensamento = ""

    def percorrer(self, caminho, nome, observacao):
        """Para os agentes que já chegam com o caminho pronto (busca e Q-Learning)."""
        self._rota, self._lidas = caminho, []
        self.bateria = max(0, self.bateria - sum(MAPA[a][b] for a, b in zip(caminho, caminho[1:])))
        self.local = caminho[-1]
        self.anotar(nome, self.local, observacao)

    @acao
    def procurar_no_grupo(self, palavra):
        termo = normalizar(palavra)
        grupo = self.cenario["grupo"]
        self._lidas = [i for i, m in enumerate(grupo) if termo and termo in normalizar(m)]
        if not self._lidas:
            return f"Nenhuma mensagem com '{palavra}'. Tente uma palavra só, ou outra palavra."
        return "\n".join(grupo[i] for i in self._lidas)

    @acao
    def ir_para(self, destino):
        from busca import menor_caminho  # a busca de custo uniforme da aula

        destino = normalizar(destino)
        if destino not in MAPA:
            return f"Não conheço '{destino}'. Lugares: {', '.join(MAPA)}."
        caminho, custo = menor_caminho(self.local, destino)
        if custo > self.bateria:
            return f"Bateria insuficiente: precisa de {custo}, restam {self.bateria}."
        self.bateria -= custo
        self.local, self._rota = destino, caminho
        rota = " > ".join(caminho)
        return f"Rota: {rota}. Bateria: {self.bateria}/{BATERIA}. {self._olhar()}"

    @acao
    def oferecer_isca(self, isca):
        isca = normalizar(isca)
        if isca not in ISCAS:
            return f"Não tenho '{isca}'. Iscas no compartimento: {', '.join(ISCAS)}."
        if self.resgatado:
            return "O Simon já está no seu compartimento, ronronando."
        if self.local != self.gato:
            return f"Você oferece {isca} para ninguém. O Simon não está aqui."
        if isca == self.cenario["isca"]:
            self.resgatado = True
            return "O Simon cheirou, pensou e veio. GATO RESGATADO!"
        # Isca errada: o mundo muda, e o que o agente sabia deixa de valer.
        origem, outro = self.cenario["gato"], self.cenario["fuga"]
        self.gato = outro if self.gato == origem else origem
        return f"O Simon olhou com desprezo para {isca} e fugiu na direção de: {self.gato}."

    @acao
    def ver_camera(self, local):
        """Já funciona, mas nenhum agente sabe que existe. Isso é com vocês (etapa 4)."""
        local = normalizar(local)
        if local not in MAPA:
            return f"Não há câmera em '{local}'. Lugares: {', '.join(MAPA)}."
        if self.bateria < 3:
            return "Bateria insuficiente para acessar a câmera (custa 3)."
        self.bateria -= 3
        imagem = "algo laranja se mexendo" if local == self.gato else "nada se mexendo"
        return f"Câmera de {local}: {imagem}. Bateria: {self.bateria}/{BATERIA}."

    def _olhar(self):
        if self.local == self.gato and not self.resgatado:
            return "Você vê um gato laranja de coleira azul. É o SIMON! Ele ainda está desconfiado."
        return self.cenario["pistas"].get(self.local, "Nada de gato por aqui.")

    def placar(self):
        """Quem decide se deu certo é o ambiente, não o que o agente diz que fez."""
        resultado = "SIMON RESGATADO" if self.resgatado else "SIMON CONTINUA SOLTO"
        return f"{resultado} | bateria gasta: {BATERIA - self.bateria}"
