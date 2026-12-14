---
id: ADR-0004
category: component
title: Task Worker
status: accepted
superseded_by: null
component_id: comp_task_worker
responsibility: Runs queued background jobs from app/tasks.py (such as exporting a
  user's posts and emailing the result) with `rq worker microblog-tasks`.
kind: worker
split_reason: 'Already built: a separate process started by deployment/supervisor/microblog-tasks.conf,
  running independently of web requests.'
talks_to:
- component_id: comp_job_queue
  interaction: async
  evidence: deployment/supervisor/microblog-tasks.conf
- component_id: comp_relational_database
  interaction: shared-storage
  evidence: app/tasks.py
- component_id: comp_smtp_mail_server
  interaction: sync
  evidence: app/tasks.py
rule: Queued jobs are executed only by the RQ worker process, which shares the application's
  code and database.
evidence:
- type: scan
  ref: app/tasks.py
- type: scan
  ref: deployment/supervisor/microblog-tasks.conf
basis: derived
draft_key: components|task worker
---

## Context

Kept separate because Already built: a separate process started by deployment/supervisor/microblog-tasks.conf, running independently of web requests.

Grounded in the codebase scan (app/tasks.py), the codebase scan (deployment/supervisor/microblog-tasks.conf).

## Decision

**Rule.** Queued jobs are executed only by the RQ worker process, which shares the application's code and database.

Runs queued background jobs from app/tasks.py (such as exporting a user's posts and emailing the result) with `rq worker microblog-tasks`.

## Talks to

- **Job Queue** (async) — deployment/supervisor/microblog-tasks.conf
- **Relational Database** (shared-storage) — app/tasks.py
- **SMTP Mail Server** (sync) — app/tasks.py

## Alternatives considered

The draft recorded none for this component.

## Consequences

The draft recorded none for this component.

## Revisit when

The reason it is kept separate no longer holds (Already built: a separate process started by deployment/supervisor/microblog-tasks.conf, running independently of web requests).

## Evidence

Basis: derived.
- scan: app/tasks.py
- scan: deployment/supervisor/microblog-tasks.conf
