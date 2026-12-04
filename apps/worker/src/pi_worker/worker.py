"""ARQ worker entrypoint: `arq pi_worker.worker.WorkerSettings`."""

from pi_core.queue import get_redis_settings
from pi_worker.tasks import generate_kedb, run_evaluation, run_golden_evaluation


class WorkerSettings:
    """One heavy job at a time to avoid RAM spikes (spaCy / HDBSCAN / embeddings)."""

    functions = [generate_kedb, run_evaluation, run_golden_evaluation]
    redis_settings = get_redis_settings()
    max_jobs = 1
    # Full KEDB run: ~120 embedding calls + ~100-130 LLM syntheses; 1 h was not enough.
    job_timeout = 4 * 3600
    keep_result = 3600
    # A retry would re-synthesize and duplicate drafts already persisted.
    max_tries = 1
