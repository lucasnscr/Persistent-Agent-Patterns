from collections import defaultdict
import json

from ..store import transaction


def note(conn, scope, topic, value, source, *, confirmed=False):
    with conn:
        conn.execute(
            """INSERT INTO observations (scope, topic, value, source, confirmed)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT (scope, topic, value, source) DO UPDATE
               SET confirmed = MAX(confirmed, excluded.confirmed)""",
            (scope, topic, value, source, confirmed),
        )


def consolidate(conn, scope):
    promoted = {}
    with transaction(conn):
        candidates = defaultdict(list)
        for row in conn.execute(
            """SELECT id, topic, value, source FROM observations
               WHERE scope = ? AND confirmed = 1 ORDER BY id""",
            (scope,),
        ):
            candidates[row["topic"]].append(row)
        for topic, rows in candidates.items():
            memory = conn.execute(
                "SELECT value, sources FROM memories WHERE scope = ? AND topic = ?",
                (scope, topic),
            ).fetchone()
            values = {row["value"] for row in rows}
            if memory:
                values.add(memory["value"])
            if len(values) != 1:
                continue
            value = values.pop()
            sources = {row["source"] for row in rows}
            if memory:
                sources.update(json.loads(memory["sources"]))
            conn.execute(
                """INSERT INTO memories VALUES (?, ?, ?, ?)
                   ON CONFLICT (scope, topic) DO UPDATE SET sources = excluded.sources""",
                (scope, topic, value, json.dumps(sorted(sources))),
            )
            conn.executemany("DELETE FROM observations WHERE id = ?", ((row["id"],) for row in rows))
            promoted[topic] = value
    return promoted
