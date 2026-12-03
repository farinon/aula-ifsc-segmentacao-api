"""Testes do laboratório: uma requisição HTTP e uma tentativa de conexão TCP.

Cada teste compara o que aconteceu com o que era esperado.
[OK] quer dizer "o resultado bateu com a previsão", e não "o sistema está seguro".

Exemplos:
    python probe.py http http://api:3000/reservas
    python probe.py tcp 172.18.0.2 5432 --expect fechado --label "Cliente -> banco"
"""

import argparse
import json
import socket
import sys
from ipaddress import ip_address
from urllib.request import urlopen


def testar_http(url, rotulo):
    """Pede as reservas à API. Se vierem dados, a API conseguiu consultar o banco."""
    try:
        with urlopen(url, timeout=5) as resposta:
            status = resposta.status
            corpo = json.load(resposta)
    except (OSError, ValueError) as erro:
        print(f"[FALHA] {rotulo}: {erro}")
        return 1

    if status != 200 or corpo.get("status") != "ok" or not corpo.get("reservas"):
        print(f"[FALHA] {rotulo}: resposta diferente da esperada")
        return 1

    print(f"[OK] {rotulo}: HTTP 200; consulta SQL concluida")
    print(json.dumps(corpo, ensure_ascii=False, indent=2))
    return 0


def testar_tcp(ip, porta, esperado, rotulo):
    """Tenta abrir uma conexão TCP com ip:porta, sem enviar dado nenhum.

    O teste usa o IP do banco, e não o nome "banco": no cenário segmentado o
    cliente nem consegue resolver esse nome, e uma falha de DNS não pode ser
    confundida com bloqueio de rede.
    """
    try:
        with socket.create_connection((ip, porta), timeout=3):
            alcancou = True
            motivo = "conexao TCP estabelecida"
    except OSError as erro:
        alcancou = False
        motivo = type(erro).__name__  # ex.: TimeoutError, quando o pacote é descartado

    resultado = "ALCANCAVEL" if alcancou else "NAO ALCANCAVEL"
    acertou = alcancou == (esperado == "aberto")
    marca = "[OK]" if acertou else "[FALHA]"

    print(f"{marca} {rotulo}: {resultado} ({ip}:{porta}; {motivo})")
    if alcancou:
        print("     Alcance TCP nao comprova autenticacao nem leitura de dados.")
    return 0 if acertou else 1


def main():
    # Dois comandos: "http" e "tcp", cada um com seus parâmetros.
    parser = argparse.ArgumentParser(description="Testes do laboratorio de segmentacao")
    comandos = parser.add_subparsers(dest="comando", required=True)

    http = comandos.add_parser("http", help="cliente -> API -> banco")
    http.add_argument("url")
    http.add_argument("--label", default="Cliente -> API -> banco")

    tcp = comandos.add_parser("tcp", help="alcance direto a uma porta TCP")
    tcp.add_argument("ip", type=ip_address)  # recusa nomes: só aceita IP (ver testar_tcp)
    tcp.add_argument("porta", type=int)
    tcp.add_argument("--expect", choices=["aberto", "fechado"], required=True)
    tcp.add_argument("--label", required=True)

    args = parser.parse_args()
    if args.comando == "http":
        return testar_http(args.url, args.label)
    return testar_tcp(str(args.ip), args.porta, args.expect, args.label)


if __name__ == "__main__":
    sys.exit(main())
