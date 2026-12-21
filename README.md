# Persistent Agent Patterns

Seis padrões de arquitetura para agentes que acompanham um objetivo entre execuções. Cada pasta mostra um padrão com um exemplo próprio. O cenário integrado acompanha uma migração fictícia para Java 25 em dois repositórios.

A organização segue o [Resilience Patterns](https://github.com/lucasnscr/Resilience-Patterns). Os padrões vêm de [Patterns for building persistent agents](https://www.langchain.com/blog/patterns-for-building-persistent-agents), de Nathan Drezner, publicado pela LangChain.

## Executar

Requer Python 3.11 ou superior. Os exemplos usam a biblioteca padrão, um relógio simulado e evidências sintéticas. Todos os comandos rodam na raiz do repositório, sem configuração de credenciais ou instalação de pacotes.

| Padrão | O que observar | Comando |
| --- | --- | --- |
| [Watch Mode](persistent_agents/watch_mode) | Filtra eventos, ignora duplicatas e reavalia um deploy após 15 minutos | `python3 -m persistent_agents watch-mode` |
| [Goals](persistent_agents/goals) | Registra escopo e critérios verificáveis. Permite pausar, retomar ou abandonar | `python3 -m persistent_agents goals` |
| [Skills e Playbooks](persistent_agents/playbooks) | Reutiliza um `SKILL.md` versionado com cadência e preferências por equipe | `python3 -m persistent_agents playbooks` |
| [Heartbeat](persistent_agents/heartbeat) | Reconcilia objetivos vencidos do escopo e fica em silêncio sem mudança | `python3 -m persistent_agents heartbeat` |
| [Dreaming](persistent_agents/dreaming) | Consolida observações confirmadas e mantém contradições no buffer | `python3 -m persistent_agents dreaming` |
| [Agent Swarms](persistent_agents/swarms) | Delega a researcher, reviewer e clone com limite de paralelismo e timeout | `python3 -m persistent_agents swarms` |

## Migração Java 25 de ponta a ponta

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
