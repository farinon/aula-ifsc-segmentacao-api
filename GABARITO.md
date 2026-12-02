# Gabarito comentado

## Atividade: do requisito à rede

| Serviço | Rede borda | Rede dados | Comunicação necessária |
| --- | --- | --- | --- |
| `relatorios` | sim | — | `relatorios → api : 3000` |
| `backup` | — | sim | `backup → banco : 5432` |

- **Relatórios fica na borda.** Ele só consome a API, igual ao cliente. Não precisa da rede dados, então o
  caminho direto até o banco continua bloqueado.
- **Backup fica só na rede dados.** Ele precisa do banco, mas não recebe requisições: não há motivo para estar
  na borda, onde ficaria ao alcance de quem está do lado dos clientes.
- **Por que os dois ficam em lugares diferentes?** Porque os requisitos são diferentes. A decisão vem da
  necessidade, não do nome do serviço. Se o requisito mudar, a política muda junto.

Exemplo do que acrescentar em `atividade.yaml`, dentro de `services:`:

```yaml
  relatorios:
    image: python:3.13-slim
    command: ["python", "-c", "import time; time.sleep(10000000)"]
    volumes:
      - ./probe.py:/lab/probe.py:ro
    networks: [borda]

  backup:
    image: python:3.13-slim
    command: ["python", "-c", "import time; time.sleep(10000000)"]
    volumes:
      - ./probe.py:/lab/probe.py:ro
    networks: [dados]
```

Resultado esperado dos testes: `Relatórios -> API` funciona, `Relatórios -> banco` é bloqueado (espera de uns
3 segundos) e `Backup -> banco` funciona.

**Desafio extra:** um papel só de leitura para o backup (por exemplo, com `GRANT SELECT` nas tabelas e `USAGE`
no esquema) limita o estrago: com as credenciais vazadas, dá para ler, mas não para alterar nem apagar dados.

## Questionário

1. **b.** Na mesma rede do Docker, os contêineres se alcançam. Publicar ou não a porta no host não muda isso.
2. **c.** Abrir a conexão só mostra que a porta está alcançável. Ainda há autenticação e permissões, mas o
   serviço passa a receber tentativas.
3. **b.** É a defesa em profundidade: a senha é uma camada; tirar o alcance elimina várias formas de ataque
   antes mesmo da senha.
4. **b.** A segmentação restringe caminhos de rede. Uma injeção que passa pela API usa a conexão permitida;
   contra isso valem consultas parametrizadas e privilégio mínimo no banco.
5. **b.** É a mesma ideia com outros recursos: separar em redes e liberar só a comunicação necessária.
   Trocar a porta ou desligar o DNS não restringe quem alcança o serviço.
