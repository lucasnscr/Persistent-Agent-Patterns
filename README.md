# Persistent Agent Patterns

Seis padrões de arquitetura para agentes que acompanham um objetivo entre execuções. Cada pasta mostra um padrão com um exemplo próprio. O cenário integrado acompanha uma migração fictícia para Java 25 em dois repositórios.

A organização segue o [Resilience Patterns](https://github.com/lucasnscr/Resilience-Patterns). Os padrões vêm de [Patterns for building persistent agents](https://www.langchain.com/blog/patterns-for-building-persistent-agents), de Nathan Drezner, publicado pela LangChain.

## Guias dos padrões

Cada guia explica o problema, o fluxo da solução, quando aplicar o padrão e o que observar na demo. Os diagramas aparecem no GitHub. Os arquivos `.drawio` têm caixas, textos e conexões editáveis.

| Guia | Pergunta que o padrão responde | Demo | Diagrama editável |
| --- | --- | --- | --- |
| [Watch Mode](persistent_agents/watch_mode) | Quais eventos pedem resposta, investigação ou acompanhamento? | `python3 -m persistent_agents watch-mode` | [Abrir no draw.io](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Flucasnscr%2FPersistent-Agent-Patterns%2Fmain%2Fpersistent_agents%2Fwatch_mode%2Fwatch-mode.drawio) |
| [Goals](persistent_agents/goals) | Como retomar um objetivo e comprovar sua conclusão? | `python3 -m persistent_agents goals` | [Abrir no draw.io](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Flucasnscr%2FPersistent-Agent-Patterns%2Fmain%2Fpersistent_agents%2Fgoals%2Fgoals.drawio) |
| [Skills e Playbooks](persistent_agents/playbooks) | Como compartilhar um procedimento com cadências e preferências por equipe? | `python3 -m persistent_agents playbooks` | [Abrir no draw.io](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Flucasnscr%2FPersistent-Agent-Patterns%2Fmain%2Fpersistent_agents%2Fplaybooks%2Fplaybooks.drawio) |
| [Heartbeat](persistent_agents/heartbeat) | Como corrigir pendências quando um evento se atrasa ou se perde? | `python3 -m persistent_agents heartbeat` | [Abrir no draw.io](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Flucasnscr%2FPersistent-Agent-Patterns%2Fmain%2Fpersistent_agents%2Fheartbeat%2Fheartbeat.drawio) |
| [Dreaming](persistent_agents/dreaming) | Como transformar observações confirmadas em memória confiável? | `python3 -m persistent_agents dreaming` | [Abrir no draw.io](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Flucasnscr%2FPersistent-Agent-Patterns%2Fmain%2Fpersistent_agents%2Fdreaming%2Fdreaming.drawio) |
| [Agent Swarms](persistent_agents/swarms) | Como distribuir trabalho e continuar atendendo enquanto ele roda? | `python3 -m persistent_agents swarms` | [Abrir no draw.io](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2Flucasnscr%2FPersistent-Agent-Patterns%2Fmain%2Fpersistent_agents%2Fswarms%2Fagent-swarms.drawio) |

Abra o diagrama no editor pela tabela. Para editar offline, baixe o `.drawio` pelo guia e abra por **File → Open From → Device**. Ao atualizar o desenho, exporte a prévia SVG ao lado do arquivo editável para que ela continue refletindo o fluxo.

## Migração Java 25 de ponta a ponta

Requer Python 3.11 ou superior. As demos usam a biblioteca padrão, um relógio simulado e evidências sintéticas. Execute os comandos na raiz do repositório.

Use os comandos em ordem. Cada chamada abre um processo novo e lê o mesmo arquivo.

```bash
demo_dir=$(mktemp -d)
python3 -m persistent_agents migration --db "$demo_dir/state.sqlite3" start
python3 -m persistent_agents migration --db "$demo_dir/state.sqlite3" status
python3 -m persistent_agents migration --db "$demo_dir/state.sqlite3" review
python3 -m persistent_agents migration --db "$demo_dir/state.sqlite3" validate
python3 -m persistent_agents migration --db "$demo_dir/state.sqlite3" status
```

1. `start` cria o objetivo e processa uma falha de CI. A segunda entrega do evento retorna `ignore`. O líder continua respondendo enquanto os subagentes trabalham. O playbook resume o que está pendente.
2. `review` registra CI aprovado e revisão humana simulada para o serviço pendente. O objetivo segue ativo até a validação.
3. `validate` registra a checagem de homologação, reavalia o deploy e consolida uma observação de revisão. O Heartbeat encontra as seis evidências e conclui o objetivo.
4. `status` exibe o estado e as referências de evidência por repositório.

```mermaid
flowchart LR
    E[Eventos simulados] --> W[Watch Mode]
    W --> A[Swarms e acompanhamento]
    H[Heartbeat por equipe] --> G[(Goals e evidências)]
    F[Snapshots de CI, revisão e homologação] --> H
    G --> P[Playbook de status]
    B[Feedback verificado] --> D[Dreaming]
    D --> M[(Memória por escopo)]
```

| Componente local | Equivalente em uma AI Factory |
| --- | --- |
| Eventos e snapshots sintéticos | Webhooks e consultas autenticadas a CI, revisão e homologação |
| SQLite e transações locais | Repositório persistente, leases e chaves de idempotência para efeitos externos |
| Chamadas explícitas na CLI | Scheduler com cadência por equipe e gatilhos por evento |
| Funções assíncronas | Workers, filas, identidades por papel e worktrees por alteração |
| Políticas fixas e respectivas fixtures | Motor de autorização e revalidação na retomada |
| Referências `sim:…` | Traces e links verificáveis para artefatos reais |

Os exemplos têm execução local determinística. As decisões são regras Python, os subagentes vivem no processo do líder e o agendamento acontece quando a CLI é chamada. O código automatiza apenas a simulação.

## Testes

```bash
python3 -m unittest discover -s tests -v
```

O teste integrado executa três processos independentes e verifica que o objetivo permanece ativo até a homologação. A suíte cobre ainda deduplicação, pausa, reversão de evidência, silêncio, conflitos de memória e falha isolada em subagentes.

[Texto para o Medium](docs/post-medium.md)

[Apresentação em PowerPoint](docs/agentes-persistentes.pptx)
