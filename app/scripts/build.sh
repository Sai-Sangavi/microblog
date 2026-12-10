#!/bin/sh
# -P keeps app/ off sys.path: the legacy app/email.py would shadow the stdlib.
set -e
PYTHONPATH=src .venv/bin/python -P -m compileall -q src/web_ui
PYTHONPATH=src .venv/bin/python -P -c "from web_ui import create_app; create_app()"
