---
id: ADR-0006
category: component
title: Microsoft Translator
status: accepted
superseded_by: null
component_id: comp_microsoft_translator
responsibility: Hosted translation API used to translate posts on demand.
kind: managed_service
split_reason: A provider hosts it; the project neither builds nor runs it.
rule: Post translation calls the hosted Microsoft Translator API with the key from
  MS_TRANSLATOR_KEY.
evidence:
- type: scan
  ref: app/translate.py
basis: derived
draft_key: components|microsoft translator
---

## Context

Kept separate because A provider hosts it; the project neither builds nor runs it.

Grounded in the codebase scan (app/translate.py).

## Decision

**Rule.** Post translation calls the hosted Microsoft Translator API with the key from MS_TRANSLATOR_KEY.

Hosted translation API used to translate posts on demand.

## Alternatives considered

The draft recorded none for this component.

## Consequences

The draft recorded none for this component.

## Revisit when

The reason it is kept separate no longer holds (A provider hosts it; the project neither builds nor runs it).

## Evidence

Basis: derived.
- scan: app/translate.py
