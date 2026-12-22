# Goals

## Que problema resolve?

Uma entrega pode ficar dias aguardando CI, revisão ou homologação. Se o agente guarda o progresso só na conversa, uma execução nova precisa reconstruir o que já aconteceu. O padrão Goals mantém um objetivo que outra execução consegue retomar e um conjunto de critérios que a equipe consegue auditar.

No exemplo, a migração acaba quando os dois serviços têm CI em Java 25, aprovação humana e validação em homologação. Abrir uma PR é uma etapa. A conclusão exige seis referências de evidência.

## Como funciona

![Máquina de estados do Goal com o registro de evidências da migração](goals.svg)

[Arquivo editável no draw.io](goals.drawio)

| Informação persistida | Papel na retomada |
| --- | --- |
| Identificador e escopo | Identificam o objetivo e delimitam quem pode consultá-lo ou alterá-lo. |
| Resultado esperado | Descreve o que a equipe pretende entregar. |
| Critérios por repositório | Definem o que deve ser observado em cada serviço. |
| Referência de evidência | Liga o critério a um resultado verificável, como a execução de CI. |
| Estado e próxima checagem | Indicam se o objetivo volta a ser acompanhado e quando. |

`register()` grava o objetivo e os critérios na mesma transação. Ele começa como `active`. A operação `update_status()` permite pausar um objetivo ativo, retomar um pausado ou abandonar um objetivo em qualquer um desses dois estados. A passagem para `completed` ocorre no [Heartbeat](../heartbeat), depois que todos os critérios têm evidência observada. Os estados `completed` e `abandoned` são terminais na demo.

**Quando usar.** A tarefa atravessa execuções e o resultado pode ser verificado. Um pedido pontual com resposta imediata geralmente cabe em uma execução.

**Em produção.** Defina os critérios com o responsável pela entrega e associe a evidência a uma versão concreta, como o commit da PR ou o artefato de deploy. Escopo no banco ajuda a filtrar acesso. A autorização deve ser aplicada também na API e nas ferramentas.

## Experimente

```bash
python3 -m persistent_agents goals
```

A demo lista seis critérios inicialmente sem evidência e depois pausa o objetivo. Na [migração integrada](../../README.md#migração-java-25-de-ponta-a-ponta), consulte `status` após `review` e após `validate`. A primeira consulta mostra cinco evidências e o objetivo ativo. A segunda mostra as seis evidências e a conclusão.

[Veja `Goal`, `register()` e `update_status()` no código](./__init__.py)
