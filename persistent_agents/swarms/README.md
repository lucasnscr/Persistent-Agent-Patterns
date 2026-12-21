# Agent Swarms

O líder inicia tarefas assíncronas com concorrência limitada. Researcher e reviewer recebem dados delimitados. O clone captura um snapshot da conversa. O agregador mantém resultados individuais de sucesso, erro ou timeout.

```bash
python3 -m persistent_agents swarms
```

[A implementação](./__init__.py)
