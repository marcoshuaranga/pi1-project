"""ARQ task boundary tests for KEDB generation outcomes."""

import pytest

from pi_core.services.kedb_generation import KedbGenerationOutcome, KedbGenerationStatus
from pi_worker import tasks


class FakeArticle:
    def __init__(self, article_id: str):
        self.article_id = article_id

    def model_dump(self, mode: str):
        return {"articulo_id": self.article_id}


class FakeGenerator:
    def __init__(
        self,
        outcome: KedbGenerationOutcome,
    ):
        self.outcome = outcome
        self.generation_diagnostics = {}
        self.usage_stats = {
            "llm_calls": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "token_usage_calls": 0,
            "token_usage_missing_calls": 0,
            "model": None,
        }
        self.embedding_usage_stats = {
            "calls": 0,
            "input_texts": 0,
            "tokens": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "model": None,
        }

    def generate(self, max_articles, keyword):
        return self.outcome


def test_task_marks_generated_result(monkeypatch):
    monkeypatch.setattr(
        "pi_core.agents.kedb_generator.agent.KedbGeneratorAgent",
        lambda: FakeGenerator(
            KedbGenerationOutcome(KedbGenerationStatus.GENERATED, [FakeArticle("generated")])
        ),
    )

    result = tasks._generate_kedb_sync(5, None)

    assert result == {
        "generated": 1,
        "articulos": [{"articulo_id": "generated"}],
        "status": "generated",
        "generation": {},
        "usage": {
            "llm_calls": 0,
            "input_tokens": 0,
            "output_tokens": 0,
            "token_usage_calls": 0,
            "token_usage_missing_calls": 0,
            "model": None,
        },
        "embedding_usage": {
            "calls": 0,
            "input_texts": 0,
            "tokens": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "model": None,
        },
    }


def test_task_marks_legacy_demo_fallback(monkeypatch):
    monkeypatch.setattr(
        "pi_core.agents.kedb_generator.agent.KedbGeneratorAgent",
        lambda: FakeGenerator(
            KedbGenerationOutcome(
                KedbGenerationStatus.FALLBACK,
                [FakeArticle("demo")],
                error=RuntimeError("cluster unavailable"),
            )
        ),
    )

    result = tasks._generate_kedb_sync(5, None)

    assert result["status"] == "fallback"
    assert result["fallback"] == "demo_fixture"
    assert result["articulos"] == [{"articulo_id": "demo"}]


def test_task_raises_when_generation_and_fallback_fail(monkeypatch):
    monkeypatch.setattr(
        "pi_core.agents.kedb_generator.agent.KedbGeneratorAgent",
        lambda: FakeGenerator(
            KedbGenerationOutcome(
                KedbGenerationStatus.FAILED,
                [],
                error=RuntimeError("fixture unavailable"),
                primary_error=RuntimeError("cluster unavailable"),
                fallback_error=RuntimeError("fixture unavailable"),
            )
        ),
    )

    with pytest.raises(
        RuntimeError,
        match="primary=cluster unavailable; fallback=fixture unavailable",
    ):
        tasks._generate_kedb_sync(5, None)


def test_task_reports_fallback_failure_when_primary_is_empty(monkeypatch):
    monkeypatch.setattr(
        "pi_core.agents.kedb_generator.agent.KedbGeneratorAgent",
        lambda: FakeGenerator(
            KedbGenerationOutcome(
                KedbGenerationStatus.FAILED,
                [],
                error=RuntimeError("fixture unavailable"),
            )
        ),
    )

    with pytest.raises(RuntimeError, match="KEDB fallback failed: fixture unavailable"):
        tasks._generate_kedb_sync(5, None)


def test_task_reports_primary_failure_when_fallback_is_empty(monkeypatch):
    monkeypatch.setattr(
        "pi_core.agents.kedb_generator.agent.KedbGeneratorAgent",
        lambda: FakeGenerator(
            KedbGenerationOutcome(
                KedbGenerationStatus.FAILED,
                [],
                error=RuntimeError("cluster unavailable"),
                primary_error=RuntimeError("cluster unavailable"),
            )
        ),
    )

    with pytest.raises(
        RuntimeError,
        match="KEDB generation failed; fallback returned no article: primary=cluster unavailable",
    ):
        tasks._generate_kedb_sync(5, None)


def test_task_reports_dual_failure_when_both_paths_raise_same_exception(monkeypatch):
    shared_error = RuntimeError("shared unavailable")
    monkeypatch.setattr(
        "pi_core.agents.kedb_generator.agent.KedbGeneratorAgent",
        lambda: FakeGenerator(
            KedbGenerationOutcome(
                KedbGenerationStatus.FAILED,
                [],
                error=shared_error,
                primary_error=shared_error,
                fallback_error=shared_error,
            )
        ),
    )

    with pytest.raises(
        RuntimeError,
        match=(
            "KEDB generation and fallback both failed: "
            "primary=shared unavailable; fallback=shared unavailable"
        ),
    ):
        tasks._generate_kedb_sync(5, None)
