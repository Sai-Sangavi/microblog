---
id: ADR-0008
category: deployment_target
title: 'Deployment target: Containerised: the system ships as a container image built
  from the root'
status: accepted
superseded_by: null
component_id: null
rule: The system runs from the root Dockerfile image on the local system; no cloud
  hosting is targeted.
decision: 'Containerised: the system ships as a container image built from the root
  Dockerfile and runs on the local system only. No cloud provider, environments beyond
  local, or region topology are in scope.'
evidence:
- type: human
  ref: local system
- type: scan
  ref: Dockerfile
basis: stated
draft_key: deployment_target|
---

## Context

Grounded in the person's words ("local system"), the codebase scan (Dockerfile).

## Decision

**Rule.** The system runs from the root Dockerfile image on the local system; no cloud hosting is targeted.

Containerised: the system ships as a container image built from the root Dockerfile and runs on the local system only. No cloud provider, environments beyond local, or region topology are in scope.

## Revisit when

The deployment target or its hosting constraints change.

## Evidence

Basis: stated.
- human: local system
- scan: Dockerfile
