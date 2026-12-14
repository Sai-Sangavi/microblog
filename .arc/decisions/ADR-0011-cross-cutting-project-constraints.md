---
id: ADR-0011
category: cross_cutting
title: 'Cross-cutting: Project constraints'
status: accepted
superseded_by: null
component_id: null
rule: Users authenticate with accounts held in the application's own database; no
  external identity provider is used.
decision: '- Authentication: own accounts (Flask-Login sessions on the web, JWT/token
  auth on the API); no external identity provider.

  - Tenancy: single-tenant.

  - Scale and availability: a single service instance; no availability target or compliance/data-residency
  regime stated.

  - No backlog items were supplied; the architecture reflects the code as it is.

  - Video uploads are stored on the local disk (VIDEO_UPLOAD_DIR); object storage
  is not in use.'
evidence:
- type: human
  ref: single service
- type: scan
  ref: app/auth/routes.py
- type: scan
  ref: config.py
basis: stated
draft_key: cross_cutting_concerns|project constraints
---

## Context

Grounded in the person's words ("single service"), the codebase scan (app/auth/routes.py), the codebase scan (config.py).

## Decision

**Rule.** Users authenticate with accounts held in the application's own database; no external identity provider is used.

- Authentication: own accounts (Flask-Login sessions on the web, JWT/token auth on the API); no external identity provider.
- Tenancy: single-tenant.
- Scale and availability: a single service instance; no availability target or compliance/data-residency regime stated.
- No backlog items were supplied; the architecture reflects the code as it is.
- Video uploads are stored on the local disk (VIDEO_UPLOAD_DIR); object storage is not in use.

## Revisit when

What this decision rests on, named under Evidence, changes.

## Evidence

Basis: stated.
- human: single service
- scan: app/auth/routes.py
- scan: config.py
