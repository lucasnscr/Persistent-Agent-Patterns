from dataclasses import dataclass

from ..store import transaction


@dataclass(frozen=True)
class Goal:
    id: str
    scope: str
    outcome: str
    requirements: tuple[tuple[str, str], ...]
    next_check: int = 0


def register(conn, goal):
    if not goal.requirements or len(set(goal.requirements)) != len(goal.requirements):
        raise ValueError("Informe critérios não vazios e distintos")
    with transaction(conn):
        conn.execute(
            "INSERT INTO goals (id, scope, outcome, next_check) VALUES (?, ?, ?, ?)",
            (goal.id, goal.scope, goal.outcome, goal.next_check),
        )
        conn.executemany(
            "INSERT INTO criteria (goal_id, repository, name) VALUES (?, ?, ?)",
            ((goal.id, repo, name) for repo, name in goal.requirements),
        )


def update_status(conn, goal_id, status, *, scope):
    previous = {"active": ("paused",), "paused": ("active",), "abandoned": ("active", "paused")}
    if status not in previous:
        raise ValueError("Somente uma reconciliação com evidências pode concluir um objetivo")
    with conn:
        return bool(conn.execute(
            """UPDATE goals SET status = ?
               WHERE id = ? AND scope = ? AND status IN (?, ?)""",
            (status, goal_id, scope, previous[status][0], previous[status][-1]),
        ).rowcount)


def describe(conn, goal_id, *, scope):
    row = conn.execute(
        "SELECT * FROM goals WHERE id = ? AND scope = ?", (goal_id, scope)
    ).fetchone()
    if row is None:
        raise KeyError(goal_id)
    criteria = conn.execute(
        """SELECT repository, name, evidence FROM criteria
           WHERE goal_id = ? ORDER BY repository, name""",
        (goal_id,),
    )
    return dict(row) | {"criteria": [dict(criterion) for criterion in criteria]}
