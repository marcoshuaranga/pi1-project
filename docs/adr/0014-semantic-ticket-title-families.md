# Semantic ticket-title families for KEDB generation

_Supersedes [ADR-0013](0013-normalized-title-families-for-kedb.md) for the automatic article-generation strategy. ADR-0013
remains in the history._

## Status

Accepted.

## Context

ADR-0013 grouped tickets only when their normalized titles were identical.
That split wording variants for recurring incident types into separate KEDB
articles and required too many articles to reach the IE3 target in the
potential-coverage simulation. The team's historical analysis treated titles
as twins at cosine similarity of at least 0.7.

## Decision

By default, the generator embeds each distinct normalized ticket title with the
configured embedding provider and groups the title vectors using agglomerative
clustering with cosine distance, average linkage, and a distance threshold of
0.3 (equivalent to a cosine similarity threshold of 0.7 at a two-title merge).
Average linkage is selected instead of connected components or single linkage
to avoid chaining through a sequence of individually similar title pairs.

The method is configurable through `kedb_clustering_method` (`semantic` or
`exact`), `kedb_semantic_linkage` (`average` or `complete`), and
`kedb_semantic_distance_threshold`. The exact normalized-title grouping from
ADR-0013 remains available by selecting `exact`.

Title vectors are cached in a local SQLite database under the processed-data
directory, keyed by normalized title and embedding provider/model/dimension.
Changing the configured embedding space therefore causes a cache miss rather
than reusing incompatible vectors.

Each semantic family includes every processed ticket whose normalized title
belongs to the family. Its article source IDs remain limited to those tickets,
and its category is the majority category. Synthesis uses representative
resolved examples from distinct title variants before filling the sample with
additional high-information tickets from the family.

Families remain eligible at the existing minimum ticket count. They are marked
in diagnostics, but not automatically excluded, when the majority category is
below 60% of all family tickets or when the family contains more than 30
distinct normalized titles. Generation order is descending recurrent-ticket
coverage, then family size, then normalized family title for deterministic
ties.

Keyword and demo fallbacks remain independently controlled and disabled by
default; this decision does not authorize or perform expert validation.

## Consequences

- Semantic title variants can contribute to one KEDB article and to its
  potential IE3 coverage.
- Average/complete linkage applies a family-level merge criterion and avoids
  the transitive-chain behavior of connected components or single linkage.
- Results depend on the configured embedding model, linkage, and distance
  threshold; these settings and the cache identity must be included in run
  diagnostics.
- Coherence warnings help an expert inspect broad or category-mixed families
  without silently dropping potential knowledge.
- The exact-title method remains available for reproducibility and comparison.
