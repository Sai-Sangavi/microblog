---
id: ADR-0013
category: component
title: Relational Database
status: accepted
superseded_by: null
component_id: comp_relational_database
responsibility: Stores users, posts, comments, followers, messages, notifications,
  task records and projects with their environments, variables and overrides; schema
  managed by Alembic migrations in migrations/. Runs on PostgreSQL, chosen through
  DATABASE_URL.
kind: infrastructure
split_reason: A backing store the project runs but does not build; the Flask app connects
  through DATABASE_URL (config.py).
rule: Only the Flask service and the Task Worker read or write the PostgreSQL database,
  and schema changes go through Alembic migrations.
evidence:
- type: human
  ref: PostgreSQL
- type: scan
  ref: migrations/versions
- type: scan
  ref: app/models.py
basis: stated
supersedes:
- ADR-0002
draft_key: components|relational database
---

## Context

Kept separate because A backing store the project runs but does not build; the Flask app connects through DATABASE_URL (config.py).

Grounded in the person's words ("PostgreSQL"), the codebase scan (migrations/versions), the codebase scan (app/models.py).

## Decision

**Rule.** Only the Flask service and the Task Worker read or write the PostgreSQL database, and schema changes go through Alembic migrations.

Stores users, posts, comments, followers, messages, notifications, task records and projects with their environments, variables and overrides; schema managed by Alembic migrations in migrations/. Runs on PostgreSQL, chosen through DATABASE_URL.

## Alternatives considered

The draft recorded none for this component.

## Consequences

The draft recorded none for this component.

## Revisit when

The reason it is kept separate no longer holds (A backing store the project runs but does not build; the Flask app connects through DATABASE_URL (config.py)).

## Evidence

Basis: stated.
- human: PostgreSQL
- scan: migrations/versions
- scan: app/models.py
