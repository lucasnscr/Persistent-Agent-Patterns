from ..store import transaction


def tick(conn, scope, *, now, observe, interval=60):
    """Reconcilia objetivos vencidos com um retrato observado por critério."""
    if interval < 1:
        raise ValueError("O intervalo precisa ser positivo")
    with transaction(conn):
        due_goals = conn.execute(
            """SELECT id FROM goals WHERE scope = ? AND status = 'active'
               AND next_check <= ? ORDER BY next_check, id""",
            (scope, now),
        ).fetchall()
        changes = {}
        for (goal_id,) in due_goals:
            criteria = conn.execute(
                "SELECT repository, name, evidence FROM criteria WHERE goal_id = ?",
                (goal_id,),
            ).fetchall()
            complete = True
            changed = False
            for repository, name, previous in criteria:
                evidence = observe(repository, name) or None
                complete = complete and evidence is not None
                if evidence != previous:
                    changed = True
                    conn.execute(
                        """UPDATE criteria SET evidence = ?
                           WHERE goal_id = ? AND repository = ? AND name = ?""",
                        (evidence, goal_id, repository, name),
                    )
            status = "completed" if complete else "active"
            conn.execute(
                "UPDATE goals SET status = ?, next_check = ? WHERE id = ?",
                (status, now + interval, goal_id),
            )
            if complete or changed:
                changes[goal_id] = status
    return changes
