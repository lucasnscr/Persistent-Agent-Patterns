# Seis design patterns para construir agentes de IA persistentes

*Como Watch Mode, Goals, Playbooks, Heartbeat, Dreaming e Agent Swarms ajudam uma AI Factory a acompanhar uma entrega até a homologação.*

Na segunda-feira, um agente abre a última pull request de uma migração para Java 25. Na terça, o pipeline quebra. Na quarta, a equipe aprova a correção. Na quinta, a alteração finalmente passa pela homologação. Em qual desses momentos você considera o trabalho do agente concluído?

Se o pedido era “abra uma PR”, a segunda-feira resolve. Se o pedido era “migre os serviços e valide a mudança”, o agente precisa acompanhar o que acontece depois da primeira execução. Ele precisa se lembrar do resultado esperado, recuperar evidências e retomar o trabalho quando um evento muda a situação.

Essa é a ideia de um **agente persistente**. O processo pode parar enquanto aguarda uma revisão. Quando recebe um evento ou chega a hora de checar o progresso, uma nova execução recupera o estado necessário. A continuidade vem do estado persistido, dos gatilhos de retomada e dos critérios de conclusão.

Nathan Drezner, da LangChain, apresentou seis padrões para construir esse comportamento em 19 de dezembro de 2026. A seguir, uso uma migração fictícia para Java 25 como fio condutor e proponho uma arquitetura de referência para uma AI Factory em ambiente financeiro, no contexto de uma plataforma como a B3. [Patterns for building persistent agents](https://www.langchain.com/blog/patterns-for-building-persistent-agents)

Os seis exemplos e a demonstração integrada estão no repositório público [Persistent Agent Patterns](https://github.com/lucasnscr/Persistent-Agent-Patterns).

## 1. Watch Mode observa eventos e decide quando agir

Um agente que precisa ser mencionado pode perder o momento de ajudar. No Watch Mode, ele recebe eventos autorizados e decide se vale intervir. Imagine um pipeline da migração falhando logo depois da mudança de versão. O agente pode classificar a falha para investigação. Quando chega a aprovação humana, pode registrar a mudança. Após um deploy, pode agendar uma verificação na conversa ou fluxo original.

No laboratório, um deploy de homologação gera uma nova consulta após 15 minutos simulados. A segunda entrega do mesmo evento recebe `ignore`. A chave de deduplicação combina escopo e ID do evento. Em produção, eu aplicaria antes filtros por repositório e tipo de evento e usaria um orçamento de notificações para evitar que o agente anuncie toda mudança trivial.

## 2. Goals dá ao agente um critério para encerrar o trabalho

“Abra uma PR” descreve uma atividade. “Migre os serviços para Java 25 com CI verde, revisão humana e homologação validada” permite verificar um resultado.

Um objetivo precisa persistir o resultado esperado, os critérios, o escopo, o estado e a próxima revisão. Na implementação, cada repositório tem três critérios: build e testes em Java 25, aprovação humana e homologação. Cada critério recebe uma referência para sua evidência.

Assim, o agente pode responder “cinco de seis critérios comprovados, falta homologar `orders-api`” mesmo depois de reiniciar. A última aprovação muda o progresso. A validação em homologação fecha o objetivo.

## 3. Skills e Playbooks reaproveitam o procedimento

Uma ferramenta obtém um diff ou consulta um pipeline. O MCP pode expor essas capacidades ao agente. Uma **Skill** descreve como combiná-las em um procedimento, como revisar uma migração. Um **Playbook**, o nome usado no artigo, aplica uma Skill a um trabalho recorrente, com preferências e agendamento próprios.

No exemplo, duas equipes usam o mesmo `SKILL.md` de acompanhamento. Plataforma revisa a cada 60 minutos e sinaliza uma pendência. Dados revisa a cada 120 minutos e sinaliza a partir de duas. Uma versão do procedimento define como contar evidências. O arquivo de adoção define quando rodar e o que merece atenção em cada equipe.

Na AI Factory, um catálogo versionado em GitHub ou Backstage facilita documentar quem mantém o procedimento, quais versões estão em uso e que avaliações uma mudança precisa passar antes de ser adotada.

## 4. Heartbeat reconcilia o objetivo quando um evento se perde

E se alguém aprovar a PR, mas o webhook atrasar? Um Heartbeat reativa o agente periodicamente para consultar a fonte de verdade e reconciliar o estado observado com o esperado. Quando nada mudou, ele encerra em silêncio.

Um scheduler pode disparar um ciclo por equipe e deixar a consulta selecionar os objetivos ativos com revisão vencida. Em um exemplo com mil escopos e 20 objetivos por escopo, um disparo por hora para cada objetivo produziria 480 mil ativações por dia. Um por escopo produziria 24 mil, uma redução de 95% nos disparos. O volume de leituras e o custo de inferência dependem dos filtros e do trabalho feito em cada ciclo.

No código, se um critério perde a evidência enquanto o objetivo está ativo, o Heartbeat o marca como pendente de novo. Webhooks dão rapidez. A reconciliação cobre atrasos e lacunas.

## 5. Dreaming consolida o que vale lembrar

Durante a migração, uma revisão confirma que os testes de integração devem usar PostgreSQL com Testcontainers. Essa observação entra em um buffer com o escopo e a referência da PR. Um job posterior pode combinar observações concordantes e incorporar a convenção à memória do projeto.

No exemplo, duas referências que sustentam o mesmo valor viram uma memória com duas fontes. Se as evidências se contradizem, as notas ficam no buffer. O job grava a memória e retira apenas as observações tratadas, na mesma transação.

O aprendizado acontece na memória externa do agente e reaparece nas próximas execuções. Políticas oficiais, permissões e Skills compartilhadas seguem seu próprio processo de aprovação.

## 6. Agent Swarms distribui trabalho enquanto o líder atende

Quando o CI falha, o líder pode delegar a investigação de compatibilidade a um **researcher**. Um **reviewer** recebe o artefato e os critérios para fazer uma avaliação independente. Um **clone** parte de um snapshot do contexto para explorar outra alternativa. Enquanto os subagentes trabalham, o líder consegue responder sobre o andamento.

O exemplo inicia tarefas em paralelo, limita a concorrência, aplica timeout e preserva os resultados que chegaram quando outra tarefa falha. A revisão do subagente gera evidência de análise. A aprovação humana continua vindo do fluxo de revisão. Numa implementação que modifica código, um worktree por tarefa ajuda a isolar as alterações antes da integração.

## Como os seis padrões se encaixam

O Goal registra os critérios. Watch Mode percebe a falha de CI e gera a decisão de investigar. O Swarm distribui o diagnóstico. Um Playbook consulta o objetivo e gera o resumo que a equipe quer receber. Uma aprovação posterior entra como evidência observada. O próximo Heartbeat encontra a validação de homologação, confere os demais critérios e conclui. Em outra execução, o Dreaming consolida as observações de revisão do projeto.

Na arquitetura de referência, GitHub Actions fornece os resultados verificáveis de CI. OpenCode pode executar alterações delegadas, com permissões delimitadas. O MCP entrega acesso autorizado às ferramentas. Um LLM Gateway gerencia o acesso aos modelos, enquanto uma camada de coordenação guarda objetivos, retoma pendências e aplica políticas. O runtime deve revalidar a autorização a cada retomada e preservar um registro auditável de ação, identidade e evidência. Merge e produção podem exigir aprovação humana conforme a política do ambiente.

Eu começaria com um objetivo de engenharia que já tenha evidências acessíveis, como a migração de dois serviços. Mediria quanto tempo a equipe leva até a validação, quantas intervenções humanas o fluxo exige e quantas notificações realmente pedem ação. Esses dados ajudam a decidir se vale ampliar a delegação e a memória operacional.

## Experimente com processos separados

O laboratório usa Python e SQLite. Os eventos, aprovações e resultados são simulados. Cada chamada lê o mesmo arquivo de estado, então dá para observar o objetivo antes e depois da homologação.

```bash
demo_dir=$(mktemp -d)
python3 -m persistent_agents migration --db "$demo_dir/state.sqlite3" start
python3 -m persistent_agents migration --db "$demo_dir/state.sqlite3" review
python3 -m persistent_agents migration --db "$demo_dir/state.sqlite3" status
python3 -m persistent_agents migration --db "$demo_dir/state.sqlite3" validate
python3 -m persistent_agents migration --db "$demo_dir/state.sqlite3" status
```

O primeiro `status` mostra o objetivo ativo. O segundo mostra a conclusão com as seis referências de evidência, três por serviço. É esse rastro que permite à equipe verificar se o agente entregou o resultado que ela pediu.

[Resilience Patterns, referência para a organização dos exemplos](https://github.com/lucasnscr/Resilience-Patterns)
