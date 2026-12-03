"""API didática: uma requisição HTTP executa uma consulta SQL real."""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

import psycopg
from psycopg.rows import dict_row


def consultar_reservas():
    # Os dados de conexão vêm das variáveis de ambiente definidas no YAML.
    with psycopg.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ.get("DB_PORT", "5432")),
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        connect_timeout=3,
        row_factory=dict_row,  # cada linha vem como dicionário: {"id": 1, "hospede": ...}
    ) as conexao:
        with conexao.cursor() as cursor:
            cursor.execute("SELECT id, hospede, quarto FROM reservas ORDER BY id")
            return cursor.fetchall()


class AulaHandler(BaseHTTPRequestHandler):
    # Por padrão o servidor anuncia "Python/3.x" no cabeçalho Server.
    # Esconder a versão não fecha porta nenhuma, mas dificulta o reconhecimento:
    # quem ataca não descobre de cara qual software e versão procurar.
    server_version = "AulaIFSC"
    sys_version = ""

    def responder(self, status, dados):
        conteudo = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(conteudo)))
        self.end_headers()
        self.wfile.write(conteudo)

    def do_GET(self):
        caminho = urlsplit(self.path).path
        if caminho != "/reservas":
            self.responder(404, {"erro": "Recurso inexistente"})
            return
        try:
            reservas = consultar_reservas()
        except psycopg.Error as erro:
            # O detalhe do erro fica no log do servidor; o cliente recebe só uma mensagem genérica.
            print("Consulta indisponivel:", type(erro).__name__, flush=True)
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
    # Uma thread por conexão, para que um navegador que abre conexão
    # antecipada (e não manda nada) não trave a API para os outros.
    ThreadingHTTPServer(("0.0.0.0", 3000), AulaHandler).serve_forever()
