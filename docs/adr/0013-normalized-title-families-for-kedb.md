# Normalized title families for KEDB generation

_Supersedes the automatic HDBSCAN-first generation strategy in [ADR-0005](0005-hdbscan-for-kedb-clustering.md). Itself superseded for automatic generation by [ADR-0014](0014-semantic-ticket-title-families.md). Numbered ADR-0013 (originally filed as 0006) to avoid a clash with the conditional-routing ADR-0006._

## Status

Accepted.

## Context

The previous generator applied HDBSCAN to a deterministic sample of ticket
embeddings and used broad keyword buckets when clustering failed or produced too
few groups. A worker run exposed a NumPy truth-value error before HDBSCAN could
fit, and keyword buckets could combine unrelated incidents and attach tickets
that did not belong to one coherent family. The prior 800-ticket embedding
sample also did not cover the full processed-ticket universe.

## Decision

Automatic KEDB generation groups the processed ticket metadata by the shared IE3
title normalizer: lowercase with `str.lower()`, Unicode NFD decomposition,
removal of characters in Unicode category `Mn`, trimming, and collapsing each
sequence of whitespace to one ASCII space. Groups below the configurable
`kedb_cluster_min_size` (default 5) are excluded. The optional
`kedb_generation_sample_size` defaults to 0, meaning all available tickets;
positive values enable deterministic sampling using `random_seed`.

The generator sorts eligible groups by descending ticket count, with normalized
title as a stable tie-breaker, and synthesizes at most `max_articles`. Each
article's `tickets_fuente` contains only ticket IDs from its group, and its
category is the most frequent non-empty category in that group. Ties are broken
lexicographically for deterministic output.

Keyword clustering remains available only through the explicit
`kedb_keyword_fallback_enabled` setting and is disabled by default. The demo
fixture fallback is separately controlled by `kedb_demo_fallback_enabled` and
is also disabled by default. HDBSCAN remains available as a sampled diagnostic
path, with configurable sample and minimum cluster sizes, but is no longer the
automatic article-generation strategy.

## Consequences

- Generation is reproducible and uses ticket families already represented in
  the processed corpus, rather than a keyword seed or an embedding cluster.
- The category and source-ticket membership are deterministic and auditable.
- The title-family strategy is exact-match after the documented IE3
  normalization; it does not claim semantic equivalence between differently
  worded titles.
- HDBSCAN diagnostics report the actual sample size, number of groups, and
  noise proportion when a fit completes. Failed fits report no noise rate.
- The former high-internal-coherence HDBSCAN filter is no longer applicable to
  the title-family generation path.
