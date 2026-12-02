# Segmentação de redes e superfície de ataque

*Estudo de caso: a API de reservas de uma pousada*

Material de apoio da aula de **Gestão e Segurança de Tecnologia da Informação**
(Curso Superior de Tecnologia em Sistemas para Internet, 6ª fase).

O caso é o sistema de reservas de uma pousada fictícia: um **cliente** (o site ou o app do hóspede)
consome uma **API**, que consulta um **banco PostgreSQL**. A pergunta da aula é: quais comunicações
esse sistema realmente precisa, e como bloquear o resto sem quebrar o funcionamento?

## O que tem aqui

| Arquivo | Para que serve |
| --- | --- |
| [`EXERCICIO.md`](EXERCICIO.md) | Enunciado completo da atividade "Do requisito à rede" |
| [`QUESTIONARIO.md`](QUESTIONARIO.md) | Questionário de fixação (5 questões) |
| [`GABARITO.md`](GABARITO.md) | Respostas comentadas da atividade e do questionário |
| [`laboratorio/`](laboratorio/) | Os dois cenários em Docker Compose e os testes usados na aula |

## Como rodar o laboratório

Pré-requisitos: Docker com Docker Compose v2. No Windows, use o terminal do WSL ou o Git Bash.

```bash
cd laboratorio
bash laboratorio.sh preparar   # baixa as imagens, constrói a API e sobe os dois cenários
bash laboratorio.sh antes      # cenário inicial: cliente, API e banco na mesma rede
bash laboratorio.sh depois     # cenário segmentado: rede borda e rede dados
bash laboratorio.sh verificar  # confere de novo os dois cenários
bash laboratorio.sh encerrar   # para os contêineres
bash laboratorio.sh limpar     # para e apaga os volumes
```

Cada cenário roda três testes:

1. o cliente consulta a API, que lê o banco (deve funcionar nos dois cenários);
2. a API alcança a porta 5432 do banco (deve funcionar nos dois cenários);
3. o cliente tenta alcançar direto a porta 5432 do banco (funciona **antes**, deve ser bloqueado **depois**).

Na saída, `[OK]` quer dizer que o resultado **bateu com a previsão**, e não que o sistema está seguro.
No cenário segmentado, o terceiro teste espera uns 3 segundos: o pacote é descartado, e esse é o bloqueio esperado.

## Antes de usar

- Dados e senhas são **fictícios** e servem só para o laboratório. Não reaproveite em produção.
- Faça testes de alcance **somente** em ambientes que você tem autorização para testar.
- No laboratório o isolamento é feito pelo Docker, que cria as regras de firewall das redes. Fora dele, o mesmo
  princípio aparece em VLANs e sub-redes com regras no firewall, em DMZ e nos grupos de segurança da nuvem.

## Referências

- NAKAMURA, E. T.; GEUS, P. L. *Segurança de redes em ambientes cooperativos*. São Paulo: Novatec, 2007.
- TANENBAUM, A. S.; WETHERALL, D. *Redes de computadores*. 5. ed. São Paulo: Pearson Prentice Hall, 2011.
- Docker Docs: [Bridge network driver](https://docs.docker.com/engine/network/drivers/bridge/) e
  [Packet filtering and firewalls](https://docs.docker.com/engine/network/packet-filtering-firewalls/).
- OWASP: [Attack Surface Analysis Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Attack_Surface_Analysis_Cheat_Sheet.html).
- NIST: [SP 800-41 Rev. 1, Guidelines on Firewalls and Firewall Policy](https://csrc.nist.gov/pubs/sp/800/41/r1/final).

Autor: Tiago da Costa Farinon.
