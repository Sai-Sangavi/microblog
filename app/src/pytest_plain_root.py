"""Pytest plugin: collect the component root as a plain directory.

app/ is also the legacy Microblog package (it has an __init__.py), and
pytest would otherwise import that package while collecting.
"""
from pathlib import Path

import pytest


def pytest_collect_directory(path, parent):
    if Path(path) == Path(parent.config.rootpath):
        return pytest.Dir.from_parent(parent, path=path)
