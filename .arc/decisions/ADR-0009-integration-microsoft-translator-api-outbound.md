---
id: ADR-0009
category: integration_surface
title: 'Integration: Microsoft Translator API (outbound)'
status: accepted
superseded_by: null
component_id: comp_microblog_chore_002_microblog
rule: The service calls Microsoft Translator outbound only, authenticated by an API
  key kept in the environment.
evidence:
- type: scan
  ref: app/translate.py
basis: derived
draft_key: integration_surface|microsoft translator api|microblog chore 002 microblog
---

## Context

Grounded in the codebase scan (app/translate.py).

## Decision

**Rule.** The service calls Microsoft Translator outbound only, authenticated by an API key kept in the environment.

Microsoft Translator API (outbound)

Applies to Microblog Chore 002 Microblog.

## Revisit when

The external system or the way this system talks to it changes.

## Evidence

Basis: derived.
- scan: app/translate.py
