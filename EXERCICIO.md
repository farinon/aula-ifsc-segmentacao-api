# Atividade: do requisito à rede

## Contexto

O sistema de reservas da pousada já roda no cenário segmentado (`laboratorio/depois.yaml`):

| Componente | Rede borda | Rede dados |
| --- | --- | --- |
| Cliente (site ou app do hóspede) | sim | — |
| API | sim | sim |
| Banco (PostgreSQL) | — | sim |

A pousada vai ganhar **dois serviços novos**. Leia os requisitos com atenção: é deles que sai a resposta.

| Serviço | Requisito |
| --- | --- |
| `relatorios` | Gera relatórios de ocupação para a gerência. Obtém os dados **somente pela API** (`GET /reservas`). |
| `backup` | Faz a cópia noturna do banco com `pg_dump`. Precisa falar **direto com o banco** e **não recebe requisições** de ninguém. |

## O que fazer (em duplas)

1. **Decida a rede de cada serviço.** Complete a tabela: borda, dados, as duas ou nenhuma?

   | Serviço | Rede borda | Rede dados |
   | --- | --- | --- |
   | `relatorios` | ? | ? |
   | `backup` | ? | ? |

2. **Liste as comunicações necessárias** no formato `origem → destino : porta`.
3. **Justifique cada decisão pelo requisito.** O nome do serviço não decide nada; a necessidade, sim.
4. **Implemente.** Copie `depois.yaml` para `atividade.yaml` e acrescente os dois serviços. Para simular cada
   serviço, use a mesma imagem do cliente (`python:3.13-slim`, com o `probe.py` montado em `/lab/probe.py`).
   No `atividade.yaml`, troque a porta da API de `18081` para `18082` (ou rode `bash laboratorio.sh encerrar`
   antes): se os cenários da aula estiverem de pé, a porta 18081 já está ocupada.
5. **Teste e guarde a saída.** Dentro da pasta `laboratorio`:

   ```bash
   P="docker compose -p ifsc-aula-2026-atividade -f atividade.yaml"
   $P up -d --wait
   BANCO_IP=$(docker inspect --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$($P ps -q banco)")

   # Relatórios deve consultar a API...
   $P exec -T relatorios python /lab/probe.py http http://api:3000/reservas --label "Relatórios -> API"
   # ...e NÃO deve alcançar o banco
   $P exec -T relatorios python /lab/probe.py tcp "$BANCO_IP" 5432 --expect fechado --label "Relatórios -> banco"
   # Backup deve alcançar o banco
   $P exec -T backup python /lab/probe.py tcp "$BANCO_IP" 5432 --expect aberto --label "Backup -> banco"

   $P down --volumes
   ```

6. **Entregue** a tabela, as comunicações, as justificativas e a saída dos testes.

## Como a atividade será avaliada

| Critério | O que se espera |
| --- | --- |
| Comunicações | Identifica o que cada serviço precisa acessar |
| Coerência | Cada serviço fica só nas redes de que precisa |
| Restrição | O que não é necessário continua bloqueado |
| Justificativa | A decisão é explicada pelo requisito |
| Verificação | Os testes conferem com a previsão |

## Desafio extra (opcional)

O backup só precisa **ler** o banco. Crie um papel de banco próprio para ele, com o mínimo de privilégio
necessário, em vez de usar o usuário administrador. Explique por que isso reduz o estrago se as credenciais
do backup vazarem.

> Testes de alcance só no ambiente do laboratório, com dados fictícios.
