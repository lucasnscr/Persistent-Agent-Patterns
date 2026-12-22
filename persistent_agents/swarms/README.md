# Agent Swarms

## Que problema resolve?

Uma investigação com várias partes pode prender o agente principal enquanto o usuário só precisa de uma atualização de status. Delegar tarefas independentes permite manter o atendimento e, quando conveniente, avaliar um resultado a partir de um contexto diferente da implementação.

O **Lead Agent** define os trabalhos, inicia a coleta em segundo plano e integra os resultados. Cada subagente recebe apenas o contexto necessário para o papel que executa.

## Como funciona

![Delegação e agregação assíncronas com concorrência limitada e resposta do líder](agent-swarms.svg)

[Arquivo editável no draw.io](agent-swarms.drawio)

| Papel | Contexto de entrada | Resultado esperado |
| --- | --- | --- |
| Researcher | Pergunta delimitada e repositório alvo | Investigação com evidências sobre a falha. |
| Reviewer | Artefato e critérios de revisão | Avaliação independente do resultado. |
| Clone | Snapshot da conversa no momento da delegação | Análise de uma alternativa com contexto isolado. |

1. `start_swarm()` inicia uma tarefa de coleta e devolve o controle ao líder. Ele pode responder sobre o estado enquanto a tarefa está pendente.
2. O semáforo limita a concorrência. O timeout de cada trabalho começa quando ele adquire uma vaga.
3. Cada trabalho retorna um resultado próprio, com evidência ou erro. A coleta aguarda as tarefas e preserva os sucessos mesmo diante de erro ou timeout de um subagente.
4. O líder interpreta os resultados. Uma análise do Reviewer pode instruir a próxima etapa. A aprovação humana vem do processo autorizado de revisão.

**Quando usar.** Há trabalho paralelo independente ou valor em uma avaliação com contexto separado. Uma tarefa curta e sequencial costuma caber em um único agente.

**Em produção.** Envie tarefas a workers identificados e vincule os resultados ao objetivo. Uma fila persistente permite retomar após a queda do processo. Para alterações em código, worktrees isolam os arquivos de cada tarefa. A demo usa funções assíncronas no processo do líder e produz resultados simulados.

## Experimente

```bash
python3 -m persistent_agents swarms
```

O líder primeiro informa que as investigações estão pendentes. Depois são exibidos os resultados de Researcher, Reviewer e Clone. Acrescentar uma pergunta à conversa do líder, após a delegação, mantém o snapshot do Clone com apenas a mensagem inicial.

[Veja `start_swarm()` e `migration_jobs()` no código](./__init__.py)
