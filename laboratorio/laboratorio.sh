#!/usr/bin/env bash
# Para o script no primeiro erro (-e), em variável não definida (-u)
# e quando qualquer comando de um pipe falha (pipefail).
set -euo pipefail

# Entra na pasta onde está este script, de onde quer que ele seja chamado.
cd "$(dirname "$0")"

# Atalho para "docker compose" em um cenário (antes ou depois).
# -p dá um nome de projeto próprio a cada cenário, para que os dois rodem
# ao mesmo tempo sem misturar contêineres, redes e volumes.
compor() {
  local cenario="$1"
  shift
  docker compose -p "ifsc-aula-2026-$cenario" -f "$cenario.yaml" "$@"
}

# Confere se o Docker está instalado e rodando.
requisitos() {
  command -v docker >/dev/null 2>&1 || {
    echo "Docker nao encontrado. Instale ou abra seu ambiente Docker e tente novamente."
    exit 1
  }
  docker compose version >/dev/null
  docker info >/dev/null
}

# Roda os três testes de um cenário.
testar() {
  local cenario="$1"
  local expectativa="aberto"
  local banco_id
  local banco_ip
  if [ "$cenario" = "depois" ]; then
    expectativa="fechado"
  fi
  banco_id="$(compor "$cenario" ps -q banco)"
  if [ -z "$banco_id" ]; then
    echo "O cenario $cenario nao esta iniciado. Execute: bash laboratorio.sh preparar"
    return 1
  fi
  # Descobre o IP do banco. Como o banco está em uma única rede em cada
  # cenário, o template do docker inspect devolve exatamente um endereço.
  # O teste usa o IP, e não o nome "banco" (o motivo está no probe.py).
  banco_ip="$(docker inspect --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$banco_id")"
  if [ -z "$banco_ip" ]; then
    echo "Nao foi possivel identificar o IP do banco no cenario $cenario."
    return 1
  fi
  # "exec" roda um comando dentro de um contêiner que já está de pé;
  # -T desliga o terminal interativo, que um script não precisa.
  echo
  echo "CENARIO: $cenario"
  echo "1. Cliente consulta a API, que le dados reais do PostgreSQL."
  compor "$cenario" exec -T cliente python /lab/probe.py http http://api:3000/reservas
  echo
  echo "2. A API continua alcancando a porta TCP do banco."
  compor "$cenario" exec -T api python /opt/aula/probe.py tcp "$banco_ip" 5432 --expect aberto --label "API -> banco"
  echo
  echo "3. Cliente tenta alcancar diretamente o IP e a porta TCP do banco."
  compor "$cenario" exec -T cliente python /lab/probe.py tcp "$banco_ip" 5432 --expect "$expectativa" --label "Cliente -> banco"
}

uso() {
  echo "Uso: bash laboratorio.sh preparar|antes|depois|verificar|encerrar|limpar"
}

if [ "$#" -ne 1 ]; then
  uso
  exit 2
fi
requisitos
case "$1" in
  preparar)
    # config confere a sintaxe dos YAMLs; pull baixa as imagens;
    # up --wait sobe tudo e só termina quando os healthchecks passam.
    compor antes config --quiet
    compor depois config --quiet
    compor antes pull banco cliente
    compor antes up -d --build --wait --wait-timeout 120
    compor depois up -d --no-build --wait --wait-timeout 120
    testar antes
    testar depois
    echo
    echo "Os dois cenarios passaram nos testes deste computador."
    echo "Antes: http://127.0.0.1:18080/reservas"
    echo "Depois: http://127.0.0.1:18081/reservas"
    ;;
  antes|depois)
    testar "$1"
    ;;
  verificar)
    testar antes
    testar depois
    ;;
  encerrar)
    compor antes down
    compor depois down
    echo "Cenarios encerrados. Os volumes didaticos foram preservados."
    ;;
  limpar)
    compor antes down --volumes
    compor depois down --volumes
    echo "Somente os volumes dos dois projetos didaticos foram removidos."
    ;;
  *)
    uso
    exit 2
    ;;
esac
