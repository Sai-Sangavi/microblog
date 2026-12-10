---
id: ADR-0007
category: component
title: SMTP Mail Server
status: accepted
superseded_by: null
component_id: comp_smtp_mail_server
responsibility: Outbound email service for password resets, post exports and error
  alerts, configured through MAIL_* settings.
kind: managed_service
split_reason: A mail provider runs it; the project only connects to it.
rule: All email is sent through the SMTP server configured in MAIL_* settings.
evidence:
- type: scan
  ref: app/email.py
- type: scan
  ref: config.py
basis: derived
draft_key: components|smtp mail server
---

## Context

Kept separate because A mail provider runs it; the project only connects to it.

Grounded in the codebase scan (app/email.py), the codebase scan (config.py).

## Decision

**Rule.** All email is sent through the SMTP server configured in MAIL_* settings.

Outbound email service for password resets, post exports and error alerts, configured through MAIL_* settings.

## Alternatives considered

The draft recorded none for this component.

## Consequences

The draft recorded none for this component.

## Revisit when

The reason it is kept separate no longer holds (A mail provider runs it; the project only connects to it).

## Evidence

Basis: derived.
- scan: app/email.py
- scan: config.py
