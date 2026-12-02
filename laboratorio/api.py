"""API didática: uma requisição HTTP executa uma consulta SQL real."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

import psycopg
from psycopg.rows import dict_row


def consultar_reservas():
    with psycopg.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", "5432")),
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        connect_timeout=3,
        row_factory=dict_row,
    ) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT id, hospede, quarto FROM reservas ORDER BY id")
            return cursor.fetchall()


class AulaHandler(BaseHTTPRequestHandler):
    server_version = "AulaIFSC"
    sys_version = ""

    def responder(self, status, payload):
        content = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/saude":
            self.responder(200, {"status": "ok"})
            return
        if path != "/reservas":
            self.responder(404, {"erro": "Recurso inexistente"})
            return
        try:
            reservas = consultar_reservas()
        except psycopg.Error as error:
            print("Consulta indisponivel:", type(error).__name__, flush=True)
            self.responder(503, {"erro": "Consulta temporariamente indisponivel"})
            return
        self.responder(
            200,
            {
                "status": "ok",
                "origem": "Consulta SQL real ao PostgreSQL",
                "reservas": reservas,
            },
        )


if __name__ == "__main__":
    print("API didatica em 0.0.0.0:3000", flush=True)
    ThreadingHTTPServer(("0.0.0.0", 3000), AulaHandler).serve_forever()
