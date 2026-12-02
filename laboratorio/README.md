# Laboratório: cliente, API e banco de dados

Este material acompanha o Plano_Aula_IFSC_Redes_Ciberseguranca.md.

## Preparação

Requer Docker Engine e Docker Compose v2 com suporte à opção --wait. A primeira preparação precisa de internet para baixar imagens e a dependência Python.

~~~bash
cd laboratorio
bash laboratorio.sh preparar
~~~

O comando prepara os cenários ANTES e DEPOIS, com três contêineres cada, e executa os testes. Faça isso antes do ensaio e da prova. Durante a aula, os cenários já devem estar iniciados.

## Comandos para a apresentação

~~~bash
bash laboratorio.sh antes
bash laboratorio.sh depois
~~~

Em cada cenário são mostrados:

1. HTTP 200 e dados obtidos pela API com uma consulta SQL real.
2. Alcance TCP da API até o banco.
3. Alcance TCP do cliente até o banco, usando o IP literal.

No cenário ANTES, as três conexões funcionam. No DEPOIS, as duas primeiras funcionam e a terceira deve falhar. Uma falha esperada no terceiro teste do cenário DEPOIS aparece como [OK].

## Topologia

| Cenário | Cliente | API | Banco |
| --- | --- | --- | --- |
| Antes | borda | borda | borda |
| Depois | borda | borda e dados | dados |

Cada cenário usa redes próprias do seu projeto Compose. A rede dados do cenário DEPOIS é interna. A API tem interfaces nas duas redes; não se cria uma ponte de comunicação arbitrária entre cliente e banco por esse simples fato.

Nenhum cenário publica a porta do banco no host. O problema inicial é o alcance direto entre contêineres na mesma rede. Isso evita confundir retirada de publicação de porta com isolamento entre contêineres.

As portas de observação da API são publicadas somente no loopback:

- Antes: http://127.0.0.1:18080/reservas
- Depois: http://127.0.0.1:18081/reservas

O ator cliente do experimento é o contêiner cliente. O host Docker tem privilégios e caminhos de acesso diferentes; testes feitos do host não substituem os testes desse ator.

## O que a prática demonstra

- A restrição de uma comunicação direta desnecessária.
- A preservação das comunicações necessárias à aplicação.
- O efeito de segmentar redes bridge em uma instalação Docker padrão.

O teste TCP não autentica no banco nem lê dados. A consulta HTTP, por sua vez, faz a API consultar o PostgreSQL. O bloqueio não comprova segurança completa: a aplicação ainda exige controles de autenticação, autorização, consultas seguras, manutenção e proteção de transporte em um ambiente real.

As credenciais e os registros são fictícios. O servidor HTTP da biblioteca padrão é um recurso de laboratório. A arquitetura é simplificada para demonstrar comunicação, e não um modelo completo de produção.

## Se um teste falhar

- Não trate uma saída inesperada como evidência de proteção. Verifique se o teste falhou porque a expectativa não foi atendida.
- Execute os dois cenários: o banco deve estar acessível pela API em ambos.
- Para diagnosticar, use os comandos abaixo:

~~~bash
docker compose -p ifsc-aula-2026-antes -f antes.yaml ps
docker compose -p ifsc-aula-2026-antes -f antes.yaml logs --tail 30 api banco
docker compose -p ifsc-aula-2026-depois -f depois.yaml ps
docker compose -p ifsc-aula-2026-depois -f depois.yaml logs --tail 30 api banco
~~~

Se as portas 18080 ou 18081 já estiverem ocupadas, altere somente o número correspondente à esquerda de :3000 nos arquivos YAML, preservando 127.0.0.1.

Se a integração de firewall ou o roteamento do seu computador tiverem sido personalizados e a conexão direta continuar possível no cenário DEPOIS, o isolamento esperado não foi comprovado nesse ambiente. Corrija e ensaie antes da aula ou apresente capturas de uma execução previamente validada. Não altere regras globais do firewall improvisadamente durante a prova.

## Encerramento

~~~bash
bash laboratorio.sh encerrar
~~~

Para descartar também os dados fictícios dos dois projetos e repetir a inicialização:

~~~bash
bash laboratorio.sh limpar
bash laboratorio.sh preparar
~~~

O comando limpar remove somente os volumes desses projetos didáticos.

## Estado de validação na entrega

Os arquivos foram preparados para Docker Compose. A sintaxe, a topologia declarada e o comportamento do código Python foram verificados separadamente. O ambiente de elaboração não dispõe de Docker: a construção das imagens, a consulta ao PostgreSQL em contêiner e o isolamento de rede precisam ser validados no computador da apresentação pelo comando preparar.

## Referências técnicas

- [Docker: bridge networks](https://docs.docker.com/engine/network/drivers/bridge/)
- [Docker: packet filtering and firewalls](https://docs.docker.com/engine/network/packet-filtering-firewalls/)
- [Docker: networking in Compose](https://docs.docker.com/compose/how-tos/networking/)
- [Psycopg: instalação](https://www.psycopg.org/psycopg3/docs/basic/install.html)
