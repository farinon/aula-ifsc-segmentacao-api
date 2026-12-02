# Questionário de fixação

Cinco questões rápidas sobre a aula. As respostas comentadas estão em [`GABARITO.md`](GABARITO.md).

**1. Na configuração inicial (`antes.yaml`), por que o cliente consegue alcançar a porta 5432 do banco?**

- a) Porque a porta 5432 foi publicada no host.
- b) Porque cliente e banco estão na mesma rede.
- c) Porque o banco está sem senha.
- d) Porque a API repassa o tráfego do cliente.

**2. O teste "Cliente → banco" conseguiu abrir uma conexão TCP. Isso significa que…**

- a) o cliente leu os dados do banco.
- b) a senha do banco vazou.
- c) o serviço está alcançável e pode receber tentativas de acesso.
- d) o firewall está desligado.

**3. Se o banco já exige senha, por que vale restringir quem alcança a porta dele?**

- a) Porque o PostgreSQL não verifica senhas.
- b) Porque cada camada reduz o risco: sem alcance, não há tentativa de senha, exploração de falha nem sobrecarga.
- c) Porque a API fica mais rápida.
- d) Não vale: a senha já basta.

**4. A segmentação deste laboratório impede uma SQL injection feita pela API?**

- a) Sim, porque o banco ficou na rede dados.
- b) Não, porque a injeção usa a conexão legítima da API com o banco.
- c) Só se a API usar HTTPS.
- d) Só se o banco estiver na rede borda.

**5. Sem Docker, qual opção aplica o mesmo princípio da aula?**

- a) Trocar a porta do banco de 5432 para 6543.
- b) Colocar o servidor de banco numa VLAN ou sub-rede própria, com regras no firewall liberando só o servidor da aplicação.
- c) Desligar o DNS interno.
- d) Aumentar o tamanho da senha do banco.
