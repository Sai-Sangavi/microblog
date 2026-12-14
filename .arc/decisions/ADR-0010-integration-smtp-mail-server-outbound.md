---
id: ADR-0010
category: integration_surface
title: 'Integration: SMTP Mail Server (outbound)'
status: accepted
superseded_by: null
component_id: comp_microblog_chore_002_microblog
rule: The service sends email outbound through the configured SMTP server; credentials
  come from MAIL_* environment settings.
evidence:
- type: scan
  ref: app/email.py
basis: derived
draft_key: integration_surface|smtp mail server|microblog chore 002 microblog
---

## Context

Grounded in the codebase scan (app/email.py).

## Decision

**Rule.** The service sends email outbound through the configured SMTP server; credentials come from MAIL_* environment settings.

SMTP Mail Server (outbound)

Applies to Microblog Chore 002 Microblog.

## Revisit when

The external system or the way this system talks to it changes.

## Evidence

Basis: derived.
- scan: app/email.py
