"""Testes de HTTP e alcance TCP, com expectativas explícitas."""

import argparse
import ipaddress
import json
import socket
import sys
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


def testar_http(url, label):
    try:
        with urlopen(url, timeout=5) as response:
            body = json.load(response)
            valid = (
                response.status == 200
                and body.get("status") == "ok"
                and bool(body.get("reservas"))
            )
        if not valid:
            print("[FALHA] " + label + ": resposta diferente da esperada")
            return 1
    except (HTTPError, URLError, OSError, ValueError) as error:
        print("[FALHA] " + label + ": " + str(error))
        return 1
    print("[OK] " + label + ": HTTP 200; consulta SQL concluida")
    print(json.dumps(body, ensure_ascii=False, indent=2))
    return 0


def testar_tcp(host, port, expect, label):
    # Exige IP literal: falha de DNS não será interpretada como isolamento.
    ipaddress.ip_address(host)
    reached = False
    reason = "Conexao TCP estabelecida"
    try:
        with socket.create_connection((host, port), timeout=3):
            reached = True
    except OSError as error:
        reason = type(error).__name__
    expected_open = expect == "aberto"
    observed = "ALCANCAVEL" if reached else "NAO ALCANCAVEL"
    correct = reached == expected_open
    print(
        ("[OK] " if correct else "[FALHA] ")
        + label
        + ": "
        + observed
        + " ("
        + host
        + ":"
        + str(port)
        + "; "
        + reason
        + ")"
    )
    if reached:
        print("     Alcance TCP nao comprova autenticacao nem leitura de dados.")
    return 0 if correct else 1


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    http = commands.add_parser("http")
    http.add_argument("url")
    http.add_argument("--label", default="Cliente -> API -> banco")
    tcp = commands.add_parser("tcp")
    tcp.add_argument("host", type=ipaddress.ip_address)
    tcp.add_argument("port", type=int)
    tcp.add_argument("--expect", choices=["aberto", "fechado"], required=True)
    tcp.add_argument("--label", required=True)
    args = parser.parse_args()
    if args.command == "http":
        return testar_http(args.url, args.label)
    return testar_tcp(str(args.host), args.port, args.expect, args.label)


if __name__ == "__main__":
    sys.exit(main())
