---
id: ADR-0014
category: component
title: Web UI
status: accepted
superseded_by: null
component_id: comp_web_ui
responsibility: 'A small Flask-based web UI package in app/src/web_ui (own manifest
  app/pyproject.toml, pytest tests): serves an index page and a /health check; the
  design system guidelines and prototype pages live in app/design. The microblog''s
  own pages are still rendered by the Flask service''s templates.'
kind: web_ui
split_reason: 'Already built: the web UI package in app/ with its own manifest and
  entry point (app/src/web_ui/__init__.py), separate from the root Flask service.'
rule: UI work follows the design guidelines in app/design, and the web UI package
  is built and tested from app/ with its own manifest.
evidence:
- type: scan
  ref: app/pyproject.toml
- type: scan
  ref: app/src/web_ui/__init__.py
- type: scan
  ref: app/design/UI-GUIDELINES.md
basis: derived
draft_key: components|web ui
---

## Context

Kept separate because Already built: the web UI package in app/ with its own manifest and entry point (app/src/web_ui/__init__.py), separate from the root Flask service.

Grounded in the codebase scan (app/pyproject.toml), the codebase scan (app/src/web_ui/__init__.py), the codebase scan (app/design/UI-GUIDELINES.md).

## Decision

**Rule.** UI work follows the design guidelines in app/design, and the web UI package is built and tested from app/ with its own manifest.

A small Flask-based web UI package in app/src/web_ui (own manifest app/pyproject.toml, pytest tests): serves an index page and a /health check; the design system guidelines and prototype pages live in app/design. The microblog's own pages are still rendered by the Flask service's templates.

## Alternatives considered

The draft recorded none for this component.

## Consequences

The draft recorded none for this component.

## Revisit when

The reason it is kept separate no longer holds (Already built: the web UI package in app/ with its own manifest and entry point (app/src/web_ui/__init__.py), separate from the root Flask service).

## Evidence

Basis: derived.
- scan: app/pyproject.toml
- scan: app/src/web_ui/__init__.py
- scan: app/design/UI-GUIDELINES.md
