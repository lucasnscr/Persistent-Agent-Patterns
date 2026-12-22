# Heartbeat

## Que problema resolve?

Um objetivo pode ficar travado se a aplicação espera por um webhook que atrasou ou se perdeu. Também pode ficar com progresso incorreto se um resultado de CI se tornar inválido. O Heartbeat reativa o agente para consultar a fonte observada e atualizar os objetivos cuja checagem venceu.

O [Goal](../goals) descreve o resultado esperado. O Heartbeat compara esse resultado com as evidências disponíveis a cada ciclo. Essa reconciliação permite que o processo aguarde sem deixar um modelo rodando durante a espera.

## Como funciona

![Ciclo de reconciliação do Heartbeat com retorno ao próximo tick quando há pendências](heartbeat.svg)

[Arquivo editável no draw.io](heartbeat.drawio)

1. Acione um tick para o escopo. `tick()` seleciona os objetivos `active` com `next_check <= now`.
2. Consulte a fonte de observação por repositório e critério. Na demo integrada, o observador lê os snapshots de CI, revisão e homologação no SQLite.
3. Atualize as referências de evidência. Se a fonte deixar de apresentar uma evidência de um objetivo ativo, o critério volta a ficar pendente.
4. Conclua o objetivo quando todos os critérios tiverem evidência. Se ainda houver pendências, mantenha o estado ativo e avance `next_check` pelo intervalo configurado.
5. Retorne somente os objetivos cujo progresso mudou ou que foram concluídos. Sem mudanças, a CLI exibe `quiet`.

**Quando usar.** O trabalho tem pendências duráveis e fontes externas consultáveis. Reserve webhooks para reagir cedo. Use o ciclo periódico para reconciliar o que ficou para trás. Em uma rotina que sempre roda o mesmo procedimento, um [Playbook](../playbooks) descreve melhor a responsabilidade.

**Em produção.** Agende por escopo, filtre objetivos vencidos e limite a quantidade de leituras por ciclo. Em serviços distribuídos, use controle de concorrência e confirme a versão do estado antes de persistir mudanças. Na demo, a CLI avança um relógio simulado e a transação SQLite serializa os ciclos locais.

## Experimente

```bash
python3 -m persistent_agents heartbeat
```

No minuto 0 o ciclo não encontra evidência e fica em silêncio. A checagem no minuto 59 ainda não venceu. No minuto 60, o ciclo registra um resultado de CI e mantém o objetivo ativo, pois os demais critérios seguem pendentes.

[Veja `tick()` no código](./__init__.py)
