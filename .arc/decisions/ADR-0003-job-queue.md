---
id: ADR-0003
category: component
title: Job Queue
status: accepted
superseded_by: null
component_id: comp_job_queue
responsibility: Holds background jobs (e.g. post export) for the worker; runs on Redis
  through RQ queue 'microblog-tasks'.
kind: infrastructure
split_reason: Redis is a backing service the project runs from an image rather than
  builds (REDIS_URL in config.py).
rule: Background work is enqueued on the 'microblog-tasks' RQ queue in Redis, never
  run inside a web request.
evidence:
- type: scan
  ref: app/__init__.py
- type: scan
  ref: config.py
basis: derived
draft_key: components|job queue
---

## Context

Kept separate because Redis is a backing service the project runs from an image rather than builds (REDIS_URL in config.py).

Grounded in the codebase scan (app/__init__.py), the codebase scan (config.py).

## Decision

**Rule.** Background work is enqueued on the 'microblog-tasks' RQ queue in Redis, never run inside a web request.

Holds background jobs (e.g. post export) for the worker; runs on Redis through RQ queue 'microblog-tasks'.

## Alternatives considered

The draft recorded none for this component.

## Consequences

The draft recorded none for this component.

## Revisit when

The reason it is kept separate no longer holds (Redis is a backing service the project runs from an image rather than builds (REDIS_URL in config.py)).

## Evidence

Basis: derived.
- scan: app/__init__.py
- scan: config.py
