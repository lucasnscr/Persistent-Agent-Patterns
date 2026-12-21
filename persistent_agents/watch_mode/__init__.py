from dataclasses import dataclass
from enum import StrEnum

from ..store import transaction


class Action(StrEnum):
    IGNORE = "ignore"
    RESPOND = "respond"
    INVESTIGATE = "investigate"
    FOLLOW_UP = "follow_up"


@dataclass(frozen=True)
class Event:
    id: str
    scope: str
    repository: str
    kind: str


@dataclass(frozen=True)
class Decision:
    action: Action
    due: int | None = None


def watch(conn, event, *, allowed_repositories, now):
    if event.repository not in allowed_repositories:
        return Decision(Action.IGNORE)

    actions = {
        "ci_failed": Action.INVESTIGATE,
        "review_approved": Action.RESPOND,
        "staging_deployed": Action.FOLLOW_UP,
    }
    action = actions.get(event.kind, Action.IGNORE)
    due = now + 15 if action == Action.FOLLOW_UP else None
    with conn:
        received = conn.execute(
            "INSERT INTO watch_events VALUES (?, ?, ?, ?, ?) ON CONFLICT DO NOTHING",
            (event.scope, event.id, action, event.repository, due),
        )
    return Decision(action, due) if received.rowcount else Decision(Action.IGNORE)


def follow_ups(conn, scope, *, now, inspect):
    """Reavalia os vencidos. A consulta deve ser local e somente leitura."""
    with transaction(conn):
        rows = conn.execute(
            """SELECT id, repository FROM watch_events
               WHERE scope = ? AND due <= ? ORDER BY due, id""",
            (scope, now),
        ).fetchall()
        results = []
        for row in rows:
            results.append((row["repository"], inspect(row["repository"])))
            conn.execute(
                "UPDATE watch_events SET due = NULL WHERE scope = ? AND id = ?",
                (scope, row["id"]),
            )
    return results
