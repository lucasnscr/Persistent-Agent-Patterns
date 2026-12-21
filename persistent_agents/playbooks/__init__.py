from dataclasses import dataclass
from pathlib import Path
import tomllib

from ..goals import describe
from ..store import transaction


SKILL_DIR = Path(__file__).resolve().parents[2] / "skills" / "migration_status"


@dataclass(frozen=True)
class Adoption:
    scope: str
    version: str
    every_minutes: int
    min_pending: int

    def __post_init__(self):
        if self.every_minutes < 1 or self.min_pending < 1:
            raise ValueError("Cadência e limite de pendências precisam ser positivos")


def load_adoptions():
    with (SKILL_DIR / "adoptions.toml").open("rb") as config:
        return [Adoption(**entry) for entry in tomllib.load(config)["adoptions"]]


def run_due(conn, adoption, goal_id, *, now):
    procedure = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    # Este playbook associa uma versão conhecida do procedimento a um executor local.
    if f'  version: "{adoption.version}"' not in procedure.split("---", 2)[1].splitlines():
        raise ValueError(f"Versão indisponível: {adoption.version}")
    slot = now - now % adoption.every_minutes
    with transaction(conn):
        goal = describe(conn, goal_id, scope=adoption.scope)
        pending = sum(item["evidence"] is None for item in goal["criteria"])
        summary = f'{goal["id"]}: {pending} critério(s) pendente(s)'
        if pending < adoption.min_pending:
            summary = ""
        created = conn.execute(
            "INSERT INTO playbook_runs VALUES (?, ?, ?, ?, ?) ON CONFLICT DO NOTHING",
            (adoption.scope, "migration-status", adoption.version, slot, summary),
        )
    return summary if created.rowcount and summary else None
