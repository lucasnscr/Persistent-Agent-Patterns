import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Job:
    name: str
    run: Callable[[], Awaitable[str]]


@dataclass(frozen=True)
class Result:
    name: str
    evidence: str | None = None
    error: str | None = None


def start_swarm(jobs, *, limit=2, timeout=5):
    """Devolve uma tarefa em andamento e permite ao líder atender outras solicitações."""
    if limit < 1 or timeout <= 0:
        raise ValueError("Limite e timeout precisam ser positivos")
    semaphore = asyncio.Semaphore(limit)

    async def run(job):
        async with semaphore:
            try:
                async with asyncio.timeout(timeout):
                    return Result(job.name, evidence=await job.run())
            except TimeoutError:
                return Result(job.name, error="timeout")
            except Exception as exc:
                return Result(job.name, error=f"{type(exc).__name__}: {exc}")

    async def collect():
        return await asyncio.gather(*(run(job) for job in jobs))

    return asyncio.create_task(collect())


def migration_jobs(repository, conversation):
    snapshot = tuple(conversation)

    async def research():
        await asyncio.sleep(0.02)
        return f"{repository}: relatório simulado de compatibilidade Java 25"

    async def review():
        await asyncio.sleep(0.02)
        return f"{repository}: checklist revisado. Aprovação humana ainda necessária."

    async def clone():
        await asyncio.sleep(0.02)
        return f"Alternativa analisada a partir de {len(snapshot)} mensagens"

    return [Job("researcher", research), Job("reviewer", review), Job("clone", clone)]
