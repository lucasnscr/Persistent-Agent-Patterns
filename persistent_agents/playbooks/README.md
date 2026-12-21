# Skills e Playbooks

O [procedimento](../../skills/migration_status/SKILL.md) vive em um único arquivo. Cada equipe define sua própria [cadência e limite de pendências](../../skills/migration_status/adoptions.toml). O executor Python aplica o procedimento de status e grava uma execução por equipe e janela.

```bash
python3 -m persistent_agents playbooks
```

[A implementação](./__init__.py)
