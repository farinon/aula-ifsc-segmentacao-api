# Laboratório: cliente, API e banco de dados

Dois cenários do mesmo sistema, um ao lado do outro, para comparar o que muda quando a rede é segmentada.

## Como rodar

Requer Docker com Docker Compose v2. A primeira execução precisa de internet para baixar as imagens.

```bash
cd laboratorio
bash laboratorio.sh preparar   # sobe os dois cenários e já roda os testes
bash laboratorio.sh antes      # testa só o cenário inicial
bash laboratorio.sh depois     # testa só o cenário segmentado
bash laboratorio.sh encerrar   # para os contêineres
bash laboratorio.sh limpar     # para e apaga os dados fictícios
```

## Os arquivos

| Arquivo | O que é |
| --- | --- |
| `antes.yaml` | Cenário inicial: tudo na mesma rede |
| `depois.yaml` | Cenário segmentado: rede `borda` e rede `dados` |
| `api.py` | A API: recebe `GET /reservas` e faz uma consulta SQL no banco |
| `init.sql` | Cria a tabela de reservas e o usuário `aplicativo`, que só pode ler |
| `probe.py` | Os testes: uma requisição HTTP e uma tentativa de conexão TCP |
| `laboratorio.sh` | Atalho que sobe os cenários e roda os testes |
| `Dockerfile` | Como a imagem da API é construída |

Comece comparando os dois YAMLs. A diferença está quase toda nas linhas `networks:`:

```bash
diff antes.yaml depois.yaml
```

## Topologia

| Cenário | Cliente | API | Banco |
| --- | --- | --- | --- |
| Antes | borda | borda | borda |
| Depois | borda | borda e dados | dados |

A rede `dados` é `internal: true`: ela não tem saída para fora do Docker. A API está nas duas redes, mas isso
não cria um caminho entre o cliente e o banco. Ela não repassa pacotes, só atende requisições HTTP.

Nenhum cenário publica a porta do banco no computador. O problema do cenário inicial é outro: na mesma rede,
os contêineres se alcançam diretamente.

## Os testes

1. **Cliente → API → banco:** o cliente pede as reservas e a API consulta o PostgreSQL.
2. **API → banco:** a API abre uma conexão TCP com a porta 5432 do banco.
3. **Cliente → banco:** o cliente tenta abrir uma conexão TCP direto com a porta 5432 do banco.

| Teste | Antes | Depois |
| --- | --- | --- |
| 1 | funciona | funciona |
| 2 | funciona | funciona |
| 3 | funciona | **bloqueado** |

Na saída, `[OK]` quer dizer que o resultado **bateu com a previsão**. Por isso o bloqueio do teste 3 no cenário
segmentado aparece como `[OK]`. Esse teste espera uns 3 segundos, porque o pacote é descartado e a conexão
nunca responde.

O teste 3 usa o IP do banco, e não o nome `banco`. No cenário segmentado o cliente nem consegue resolver esse
nome. O teste mostra que, **mesmo sabendo o endereço**, o cliente não chega ao banco.

Os testes 1 e 3 rodam de dentro do contêiner `cliente`, porque é ele que representa o usuário. Um teste feito do seu
próprio computador não vale, porque o computador que roda o Docker tem acesso a todas as redes.

Para ver a API pelo navegador:

- Antes: <http://127.0.0.1:18080/reservas>
- Depois: <http://127.0.0.1:18081/reservas>

## O que o laboratório não prova

- O teste TCP só abre a conexão. Ele não faz login no banco e não lê dados.
- Bloquear o caminho direto não deixa o sistema seguro por si só. Uma aplicação real ainda precisa de
  autenticação, autorização, consultas parametrizadas, atualizações e criptografia no transporte.
- Senhas e dados são fictícios, e o servidor HTTP é simplificado. Não é um modelo para produção.

## Se algo der errado

Para ver o estado dos contêineres e os logs:

```bash
docker compose -p ifsc-aula-2026-antes -f antes.yaml ps
docker compose -p ifsc-aula-2026-antes -f antes.yaml logs --tail 30 api banco
docker compose -p ifsc-aula-2026-depois -f depois.yaml ps
docker compose -p ifsc-aula-2026-depois -f depois.yaml logs --tail 30 api banco
```

- **Porta 18080 ou 18081 ocupada:** troque só o número à esquerda de `:3000` no YAML e mantenha `127.0.0.1`.
- **O cliente alcançou o banco no cenário segmentado (teste 3 com `[FALHA]`):** se o firewall do seu computador foi personalizado, o Docker pode
  não ter conseguido criar as regras de isolamento. Nesse caso o resultado não vale como demonstração.
- **Quer começar do zero:** `bash laboratorio.sh limpar` e depois `bash laboratorio.sh preparar`.

## Referências

- [Docker: bridge networks](https://docs.docker.com/engine/network/drivers/bridge/)
- [Docker: packet filtering and firewalls](https://docs.docker.com/engine/network/packet-filtering-firewalls/)
- [Docker: networking in Compose](https://docs.docker.com/compose/how-tos/networking/)
