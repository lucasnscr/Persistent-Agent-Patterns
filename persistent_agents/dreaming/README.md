# Dreaming

## Que problema resolve?

Agentes recorrentes podem receber várias vezes a mesma correção sobre um repositório. Guardar cada anotação como regra torna a memória redundante e pode registrar convenções contraditórias. O Dreaming separa a captura durante o trabalho da consolidação posterior.

O laboratório captura observações com origem e escopo. O job consolida as que foram confirmadas e concordam entre si. O agente ganha uma memória externa com referências verificáveis para o próximo trabalho.

## Como funciona

![Fluxo de captura e consolidação com memória por escopo e conflitos preservados](dreaming.svg)

[Arquivo editável no draw.io](dreaming.drawio)

1. `note()` registra escopo, assunto, valor proposto, fonte e confirmação. Repetir a mesma observação com a mesma fonte reaproveita o registro.
2. `consolidate()` lê somente as observações confirmadas do escopo e agrupa por assunto. Compara o grupo com a memória existente, quando houver.
3. Se houver acordo, grava o valor e a união das fontes. A gravação da memória e o consumo das notas tratadas ocorrem na mesma transação SQLite.
4. Se houver valores diferentes, preserva as observações em conflito. Notas ainda sem confirmação também permanecem no buffer para verificação.

**Quando usar.** Correções humanas e decisões de projeto se repetem em trabalhos futuros, e existem referências confiáveis para confirmá-las. Para recuperar decisões já documentadas, pode bastar consultar a fonte de verdade no momento da execução.

**Em produção.** Delimite o acesso por projeto ou equipe, registre a origem e permita corrigir uma memória antiga com revisão humana. O valor consolidado pode orientar procedimentos. A autorização para ferramentas e alterações continua vindo das políticas da plataforma.

## Experimente

```bash
python3 -m persistent_agents dreaming
```

Duas revisões concordam sobre Java Records para DTOs e viram uma única memória com duas fontes. As observações conflitantes sobre H2 e PostgreSQL permanecem no buffer. Na migração integrada, a nota confirmada sobre Testcontainers é consolidada no escopo de `orders-api`.

[Veja `note()` e `consolidate()` no código](./__init__.py)
