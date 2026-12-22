# Skills e Playbooks

## Que problema resolve?

Quando equipes mantêm cópias de um mesmo procedimento, as instruções divergem a cada correção. Quando a rotina é centralizada sem ajustes por equipe, o resultado pode chegar com frequência ou sensibilidade inadequada.

Uma **Skill** documenta um procedimento reutilizável. O **Playbook** configura o uso recorrente dessa Skill, com uma versão, uma cadência e preferências. A plataforma mantém o procedimento comum. Cada equipe decide quando rodar e qual volume de pendências merece um resumo.

## Como funciona

![Adoções por equipe usam uma Skill compartilhada e passam pela mesma execução por janela](playbooks.svg)

[Arquivo editável no draw.io](playbooks.drawio)

1. Leia a [Skill compartilhada](../../skills/migration_status/SKILL.md) e confira a versão pedida pela [adoção da equipe](../../skills/migration_status/adoptions.toml). Se a versão divergir, a execução retorna um erro.
2. Calcule a janela da execução com base no horário e na cadência adotada. Leia o Goal do escopo e conte os critérios sem evidência.
3. Registre a execução no SQLite com a chave `(scope, skill, slot)`. Mesmo uma execução silenciosa ocupa a janela. Uma segunda chamada na mesma janela mantém o registro anterior.
4. Entregue um resumo quando a execução for nova e o limite de pendências for atingido. A CLI representa o silêncio com `null`.

| Equipe | Versão | Cadência simulada | Quando gera resumo |
| --- | --- | --- | --- |
| Plataforma | 1.0.0 | 60 minutos | A partir de uma pendência. |
| Dados | 1.0.0 | 120 minutos | A partir de duas pendências. |

**Quando usar.** Várias equipes repetem o mesmo procedimento com preferências próprias. Um procedimento usado sob demanda pode começar como uma Skill e ganhar uma adoção quando surgir a recorrência.

**Em produção.** Mantenha responsável, versionamento e avaliações para o procedimento. Separe as configurações por equipe, e deixe o scheduler cuidar dos disparos. No laboratório, a CLI simula o disparo e uma função Python aplica o procedimento documentado no Markdown.

## Experimente

```bash
python3 -m persistent_agents playbooks
```

As duas equipes têm uma pendência no minuto 120. Plataforma recebe um resumo. Dados retorna `null` porque o seu limite é de duas pendências.

[Veja `load_adoptions()` e `run_due()` no código](./__init__.py)
