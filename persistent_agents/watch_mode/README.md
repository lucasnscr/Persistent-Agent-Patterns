# Watch Mode

Um evento de engenharia pode gerar silêncio, resposta, investigação ou acompanhamento. O exemplo filtra repositórios, deduplica por escopo e ID e registra o acompanhamento de um deploy no SQLite. Uma verificação posterior consome o agendamento vencido e consulta a situação observada.

```bash
python3 -m persistent_agents watch-mode
```

[A implementação](./__init__.py)
