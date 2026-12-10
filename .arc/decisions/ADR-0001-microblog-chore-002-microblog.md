---
id: ADR-0001
category: component
title: Microblog Chore 002 Microblog
status: superseded
superseded_by: ADR-0012
component_id: comp_microblog_chore_002_microblog
responsibility: 'The Flask application at the repository root: serves the microblog''s
  HTML pages and its JSON API (/api, token auth), handles own-account sign-in, posts,
  comments, follows, messages and video uploads (stored on local disk), and enqueues
  background jobs. Packaged with the root Dockerfile and run by gunicorn.'
kind: api_service
split_reason: 'Already built: the Flask service at the repo root (manifest plus Dockerfile),
  the only runnable component found.'
talks_to:
- component_id: comp_relational_database
  interaction: shared-storage
  evidence: app/__init__.py
- component_id: comp_job_queue
  interaction: async
  evidence: app/__init__.py
- component_id: comp_search_index
  interaction: sync
  evidence: app/search.py
- component_id: comp_microsoft_translator
  interaction: sync
  evidence: app/translate.py
- component_id: comp_smtp_mail_server
  interaction: sync
  evidence: app/email.py
rule: One Flask service serves both the web pages and the JSON API; it reaches data,
  queue, search and mail only through its configured URLs.
evidence:
- type: scan
  ref: app/__init__.py
- type: scan
  ref: Dockerfile
- type: scan
  ref: app/api/tokens.py
basis: derived
draft_key: components|microblog chore 002 microblog
---

## Context

Kept separate because Already built: the Flask service at the repo root (manifest plus Dockerfile), the only runnable component found.

Grounded in the codebase scan (app/__init__.py), the codebase scan (Dockerfile), the codebase scan (app/api/tokens.py).

## Decision

**Rule.** One Flask service serves both the web pages and the JSON API; it reaches data, queue, search and mail only through its configured URLs.

The Flask application at the repository root: serves the microblog's HTML pages and its JSON API (/api, token auth), handles own-account sign-in, posts, comments, follows, messages and video uploads (stored on local disk), and enqueues background jobs. Packaged with the root Dockerfile and run by gunicorn.

## Talks to

- **Relational Database** (shared-storage) — app/__init__.py
- **Job Queue** (async) — app/__init__.py
- **Search Index** (sync) — app/search.py
- **Microsoft Translator** (sync) — app/translate.py
- **SMTP Mail Server** (sync) — app/email.py

## Alternatives considered

The draft recorded none for this component.

## Consequences

The draft recorded none for this component.

## Revisit when

The reason it is kept separate no longer holds (Already built: the Flask service at the repo root (manifest plus Dockerfile), the only runnable component found).

## Evidence

Basis: derived.
- scan: app/__init__.py
- scan: Dockerfile
- scan: app/api/tokens.py
