# Watch Mode

## Que problema resolve?

Quem acompanha um canal ou pipeline precisa distinguir um sinal que pede intervenção de uma atualização de rotina. Um agente acionado só quando alguém o menciona pode perder uma falha de CI. Um agente que responde a cada evento pode repetir alertas e tirar a atenção da equipe.

O Watch Mode recebe eventos de fontes autorizadas e produz uma decisão explícita. No laboratório, uma falha de CI pede investigação, uma aprovação pede resposta e um deploy pede uma nova checagem. A decisão `ignore` mantém o fluxo em silêncio.

## Como funciona

![Fluxo do Watch Mode, do filtro de entrada à reavaliação do deploy](watch-mode.svg)

[Arquivo editável no draw.io](watch-mode.drawio)

1. Receba um evento com ID, escopo, repositório e tipo. A lista de repositórios permitidos filtra a entrada.
2. Classifique o tipo de evento e tente registrar a decisão com a chave `(scope, id)`. Uma entrega duplicada retorna `ignore` e mantém a decisão original.
3. Encaminhe uma das quatro decisões.

   | Decisão | Exemplo de entrada | Resultado |
   | --- | --- | --- |
   | `ignore` | Evento sem regra, repositório fora do escopo ou ID repetido | Segue em silêncio. |
   | `respond` | Revisão aprovada | Retorna uma decisão de resposta. |
   | `investigate` | Falha no CI | Retorna uma decisão de investigação. |
   | `follow_up` | Deploy em homologação | Grava o próximo horário de verificação. |

4. Na retomada, `follow_ups()` consulta os agendamentos vencidos do escopo. Depois de ler a fonte observada de cada item, consome o agendamento na mesma transação local.

**Quando usar.** Há sinais assíncronos úteis, e parte deles pode ser descartada antes de envolver pessoas ou ferramentas. Para uma rotina com gatilho e resposta fixos, um webhook ligado a um workflow costuma bastar.

**Em produção.** Use IDs de entrega estáveis, verifique a origem e a autorização antes da classificação e trate o envio de alertas como um efeito externo independente. Um registro local evita repetir a decisão. Para recuperar um envio interrompido, use uma fila transacional e uma chave de idempotência no destino.

## Experimente

```bash
python3 -m persistent_agents watch-mode
```

A falha de CI aparece duas vezes. A primeira entrega retorna `investigate` e a segunda retorna `ignore`. A aprovação retorna `respond`. O deploy recebido no minuto 5 agenda o acompanhamento para o minuto 20. Na demo, a CLI imprime as decisões e simula a consulta posterior.

[Veja `watch()` e `follow_ups()` no código](./__init__.py)
