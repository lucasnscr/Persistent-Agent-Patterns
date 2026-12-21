import argparse
import asyncio
import json
import sqlite3

from . import dreaming, goals, heartbeat, playbooks, swarms, watch_mode
from .store import database


SCOPE = "plataforma"
GOAL_ID = "java-25"
REPOS = ("catalog-api", "orders-api")
CRITERIA = ("java25_ci", "human_review", "staging")


def show(label, value):
    print(f"{label}: {json.dumps(value, ensure_ascii=False)}")


def new_goal(conn, scope=SCOPE):
    goals.register(conn, goals.Goal(
        GOAL_ID, scope, "Migrar dois serviços para Java 25",
        tuple((repo, name) for repo in REPOS for name in CRITERIA),
    ))


def record(conn, repository, criterion, evidence):
    with conn:
        conn.execute(
            """INSERT INTO snapshots VALUES (?, ?, ?, ?)
               ON CONFLICT (scope, repository, criterion)
               DO UPDATE SET evidence = excluded.evidence""",
            (SCOPE, repository, criterion, evidence),
        )


def observe(conn, repository, criterion):
    row = conn.execute(
        """SELECT evidence FROM snapshots
           WHERE scope = ? AND repository = ? AND criterion = ?""",
        (SCOPE, repository, criterion),
    ).fetchone()
    return row["evidence"] if row else None


def reconcile(conn, now):
    changes = heartbeat.tick(
        conn, SCOPE, now=now, observe=lambda repo, name: observe(conn, repo, name)
    )
    show("Heartbeat", changes or "quiet")


def event(conn, event_id, kind, now):
    decision = watch_mode.watch(
        conn, watch_mode.Event(event_id, SCOPE, "orders-api", kind),
        allowed_repositories=REPOS, now=now,
    )
    show("Watch Mode", {"action": decision.action, "due": decision.due})


async def delegate():
    conversation = ["Investigue a falha de compatibilidade em orders-api"]
    pending = swarms.start_swarm(swarms.migration_jobs("orders-api", conversation))
    conversation.append("Qual é o andamento?")
    show("Swarms", {"líder": "Investigações em andamento", "aguardando": not pending.done()})
    show("Resultados", [
        {"role": result.name, "evidence": result.evidence, "error": result.error}
        for result in await pending
    ])


def migration(conn, step):
    match step:
        case "start":
            new_goal(conn)
            for name in CRITERIA:
                record(conn, "catalog-api", name, f"sim:catalog-api/{name}")
            event(conn, "ci-1", "ci_failed", 0)
            event(conn, "ci-1", "ci_failed", 0)
            asyncio.run(delegate())
            reconcile(conn, 0)
            adoption = next(item for item in playbooks.load_adoptions() if item.scope == SCOPE)
            show("Playbook", playbooks.run_due(conn, adoption, GOAL_ID, now=0))
            dreaming.note(conn, f"{SCOPE}/orders-api", "testes", "Usar PostgreSQL via Testcontainers",
                          "sim:orders-api/PR-42", confirmed=True)
        case "review":
            goals.describe(conn, GOAL_ID, scope=SCOPE)
            record(conn, "orders-api", "java25_ci", "sim:orders-api/ci-2")
            record(conn, "orders-api", "human_review", "sim:orders-api/PR-42/approval")
            event(conn, "review-1", "review_approved", 60)
            reconcile(conn, 60)
        case "validate":
            goals.describe(conn, GOAL_ID, scope=SCOPE)
            if observe(conn, "orders-api", "human_review") is None:
                raise ValueError("Execute a etapa review antes de validate")
            event(conn, "staging-1", "staging_deployed", 65)
            record(conn, "orders-api", "staging", "sim:orders-api/staging-check-3")
            followups = watch_mode.follow_ups(
                conn, SCOPE, now=80, inspect=lambda repo: observe(conn, repo, "staging")
            )
            show("Acompanhamento", followups)
            reconcile(conn, 120)
            show("Dreaming", dreaming.consolidate(conn, f"{SCOPE}/orders-api"))
        case "status":
            show("Goal", goals.describe(conn, GOAL_ID, scope=SCOPE))


def showcase(pattern):
    with database(":memory:") as conn:
        match pattern:
            case "watch-mode":
                event(conn, "ci-1", "ci_failed", 0)
                event(conn, "ci-1", "ci_failed", 0)
                event(conn, "review-1", "review_approved", 2)
                event(conn, "staging-1", "staging_deployed", 5)
                show("Acompanhamento", watch_mode.follow_ups(
                    conn, SCOPE, now=20, inspect=lambda repo: f"Verificação local de {repo}"
                ))
            case "goals":
                new_goal(conn)
                show("Goal", goals.describe(conn, GOAL_ID, scope=SCOPE))
                goals.update_status(conn, GOAL_ID, "paused", scope=SCOPE)
                show("Status", goals.describe(conn, GOAL_ID, scope=SCOPE)["status"])
            case "playbooks":
                for adoption in playbooks.load_adoptions():
                    new = f"java-25-{adoption.scope}"
                    goals.register(conn, goals.Goal(
                        new, adoption.scope, "Validar Java 25", (("orders-api", "java25_ci"),)
                    ))
                    show(adoption.scope, playbooks.run_due(conn, adoption, new, now=120))
            case "heartbeat":
                new_goal(conn)
                reconcile(conn, 0)
                record(conn, "orders-api", "java25_ci", "sim:orders-api/ci-2")
                reconcile(conn, 59)
                reconcile(conn, 60)
            case "dreaming":
                dreaming.note(conn, SCOPE, "dtos", "Java Records", "sim:PR-1", confirmed=True)
                dreaming.note(conn, SCOPE, "dtos", "Java Records", "sim:PR-2", confirmed=True)
                dreaming.note(conn, SCOPE, "testes", "H2", "sim:PR-3", confirmed=True)
                dreaming.note(conn, SCOPE, "testes", "PostgreSQL", "sim:PR-4", confirmed=True)
                show("Memória consolidada", dreaming.consolidate(conn, SCOPE))
                show("Buffer restante", [
                    dict(row) for row in conn.execute("SELECT topic, value, source FROM observations")
                ])
            case "swarms":
                asyncio.run(delegate())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for pattern in ("watch-mode", "goals", "playbooks", "heartbeat", "dreaming", "swarms"):
        commands.add_parser(pattern)
    scenario = commands.add_parser("migration", help="Demonstra os seis padrões em conjunto")
    scenario.add_argument("--db", required=True, help="Arquivo SQLite compartilhado pelas etapas")
    scenario.add_argument("step", choices=("start", "review", "validate", "status"))
    args = parser.parse_args()
    try:
        if args.command == "migration":
            with database(args.db) as conn:
                migration(conn, args.step)
        else:
            showcase(args.command)
    except KeyError:
        parser.error("Objetivo ausente. Use a etapa start com o mesmo arquivo SQLite.")
    except ValueError as exc:
        parser.error(str(exc))
    except sqlite3.IntegrityError as exc:
        if args.command != "migration" or args.step != "start" or "goals.id" not in str(exc):
            raise
        parser.error("Objetivo já criado. Use status para acompanhar ou comece com um novo arquivo SQLite.")


if __name__ == "__main__":
    main()
