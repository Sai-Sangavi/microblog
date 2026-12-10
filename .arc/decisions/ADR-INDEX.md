# ADR Index

One line per decision — the rule, not the reasoning. Read the full ADR (`.arc/decisions/ADR-NNNN-*.md`) for context and rationale.

## Accepted — binding rules

| ADR | Category | Status | Rule |
|---|---|---|---|
| ADR-0003 | component | accepted | Background work is enqueued on the 'microblog-tasks' RQ queue in Redis, never run inside a web request. |
| ADR-0004 | component | accepted | Queued jobs are executed only by the RQ worker process, which shares the application's code and database. |
| ADR-0005 | component | accepted | Search is optional: the Flask service must work, without search results, when no search index is configured. |
| ADR-0006 | component | accepted | Post translation calls the hosted Microsoft Translator API with the key from MS_TRANSLATOR_KEY. |
| ADR-0007 | component | accepted | All email is sent through the SMTP server configured in MAIL_* settings. |
| ADR-0008 | deployment_target | accepted | The system runs from the root Dockerfile image on the local system; no cloud hosting is targeted. |
| ADR-0009 | integration_surface | accepted | The service calls Microsoft Translator outbound only, authenticated by an API key kept in the environment. |
| ADR-0010 | integration_surface | accepted | The service sends email outbound through the configured SMTP server; credentials come from MAIL_* environment settings. |
| ADR-0011 | cross_cutting | accepted | Users authenticate with accounts held in the application's own database; no external identity provider is used. |
| ADR-0012 | component | accepted | One Flask service serves both the web pages and the JSON API; it reaches data, queue, search and mail only through its configured URLs. |
| ADR-0013 | component | accepted | Only the Flask service and the Task Worker read or write the PostgreSQL database, and schema changes go through Alembic migrations. |
| ADR-0014 | component | accepted | UI work follows the design guidelines in app/design, and the web UI package is built and tested from app/ with its own manifest. |

## Superseded and retired — not binding

| ADR | Category | Status | Title |
|---|---|---|---|
| ADR-0001 | component | superseded by ADR-0012 | Microblog Chore 002 Microblog |
| ADR-0002 | component | superseded by ADR-0013 | Relational Database |
