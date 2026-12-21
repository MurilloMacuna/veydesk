import json
import sqlite3
import webbrowser
from datetime import date
from contextlib import closing
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from agenda.registros import salvar
from estoque.movimentos import mover, validar
from financeiro.resumo import resumo, centavos, PROGRAMA

RAIZ = Path(__file__).resolve().parent
BANCO = RAIZ / "veydesk.db"


def preparar(db):
    db.row_factory = sqlite3.Row
    db.executescript("""
    CREATE TABLE IF NOT EXISTS itens(
      id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT, hora TEXT DEFAULT '',
      titulo TEXT, tipo TEXT, valor INTEGER, feito INTEGER, produto TEXT, qtd INTEGER);
    CREATE TABLE IF NOT EXISTS metas(mes TEXT PRIMARY KEY, valor INTEGER);
    """)


def executar(db, p):
    mes = p["mes"]
    if date.fromisoformat(mes + "-01").isoformat()[:7] != mes:
        raise ValueError("Mês inválido.")
    acao = p["acao"]
    with db:
        if acao == "salvar":
            salvar(db, p)
        elif acao == "mover":
            mover(db, p)
        elif acao == "meta":
            db.execute(
                "INSERT OR REPLACE INTO metas VALUES(?,?)", (mes, centavos(p["valor"]))
            )
        elif acao == "apagar":
            db.execute("DELETE FROM itens WHERE id=?", (p["id"],))
        elif acao == "alternar":
            db.execute(
                "UPDATE itens SET feito=1-feito WHERE id=? AND produto IS NULL",
                (p["id"],),
            )
        elif acao != "listar":
            raise ValueError("Operação desconhecida.")
        validar(db)
        ano = mes[:4]
        linhas = [
            dict(r)
            for r in db.execute(
                "SELECT * FROM itens WHERE data LIKE ? ORDER BY data,hora,id",
                (ano + "%",),
            )
        ]
        atuais = [r for r in linhas if r["data"].startswith(mes)]
        metas = dict(
            db.execute("SELECT mes,valor FROM metas WHERE mes LIKE ?", (ano + "%",))
        )
        return dict(
            itens=atuais,
            mes=resumo(atuais, metas.get(mes, 0)),
            ano=resumo(linhas, sum(metas.values())),
            estoque=dict(
                db.execute(
                    "SELECT produto,sum(qtd) FROM itens WHERE produto IS NOT NULL GROUP BY produto ORDER BY produto"
                )
            ),
            motor="C" if PROGRAMA.is_file() else "Python",
        )


class Site(BaseHTTPRequestHandler):
    def enviar(self, dados, tipo="application/json", status=200):
        if not isinstance(dados, bytes):
            dados = json.dumps(dados).encode()
        self.send_response(status)
        self.send_header("Content-Type", tipo + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self):
        if self.path == "/":
            self.enviar((RAIZ / "web/index.html").read_bytes(), "text/html")
        else:
            self.send_error(404)

    def do_POST(self):
        host = f"127.0.0.1:{self.server.server_port}"
        if (
            self.path != "/api"
            or self.headers.get("Host") != host
            or self.headers.get("Origin") != "http://" + host
            or self.headers.get_content_type() != "application/json"
        ):
            return self.send_error(403)
        try:
            tam = int(self.headers.get("Content-Length", 0))
            if not 0 < tam < 10000:
                return self.send_error(413)
            pedido = json.loads(self.rfile.read(tam))
            with closing(sqlite3.connect(BANCO)) as db:
                preparar(db)
                resposta = executar(db, pedido)
            self.enviar(resposta)
        except (ValueError, KeyError, TypeError, OverflowError) as erro:
            self.enviar({"erro": str(erro)}, status=400)
        except Exception:
            self.enviar(
                {"erro": "Confira o banco local e o programa de cálculo."}, status=500
            )


def iniciar():
    with HTTPServer(("127.0.0.1", 0), Site) as app:
        url = f"http://127.0.0.1:{app.server_port}"
        print("VeyDesk aberto em", url, "• Ctrl+C para encerrar.", flush=True)
        webbrowser.open(url)
        try:
            app.serve_forever()
        except KeyboardInterrupt:
            pass
