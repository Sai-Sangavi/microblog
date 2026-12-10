---
id: ADR-0005
category: component
title: Search Index
status: accepted
superseded_by: null
component_id: comp_search_index
responsibility: Optional full-text index of posts, run on Elasticsearch; the app skips
  search when ELASTICSEARCH_URL is unset.
kind: infrastructure
split_reason: Elasticsearch is a backing service the project uses but does not build.
rule: 'Search is optional: the Flask service must work, without search results, when
  no search index is configured.'
evidence:
- type: scan
  ref: app/search.py
- type: scan
  ref: config.py
basis: derived
draft_key: components|search index
---

## Context

Kept separate because Elasticsearch is a backing service the project uses but does not build.

Grounded in the codebase scan (app/search.py), the codebase scan (config.py).

## Decision

**Rule.** Search is optional: the Flask service must work, without search results, when no search index is configured.

Optional full-text index of posts, run on Elasticsearch; the app skips search when ELASTICSEARCH_URL is unset.

## Alternatives considered

The draft recorded none for this component.

## Consequences

The draft recorded none for this component.

## Revisit when

The reason it is kept separate no longer holds (Elasticsearch is a backing service the project uses but does not build).

## Evidence

Basis: derived.
- scan: app/search.py
- scan: config.py
